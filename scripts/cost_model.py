#!/usr/bin/env python3
"""Token cost model (increment 1.7) for options A, B and C of the Settlement Desk Copilot.

Tokens only: no vector store floor, Flows node-transition fees, Guardrails, Lambda or logging.
Every number is an assumption (A) or measured from the synthetic data pack (M-syn), and the
README at docs/03-options/README.md lists the source for each one.

    python3 scripts/cost_model.py            # prints the markdown tables used in the README
"""

from __future__ import annotations

import csv
import json
import statistics
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FX = 85.40  # INR per USD, same rate as the synthetic data pack
DAYS = 22  # working days a month (Day 4 deck)

# --- Prices, USD per 1M tokens. PLACEHOLDERS: Anthropic first-party list prices (claude-api
# reference, cached 2026-11-03). Bedrock prices Claude separately: confirm in the AWS Pricing
# Calculator for the approved region before relying on them.
PRICES = {
    #               input  output  cache_write(5m, 1.25x)  cache_read
    "haiku-5.5": (0.10, 0.50, 0.125, 0.01),
    "sonnet-5.5": (2.00, 10.00, 2.50, 0.10),
    "opus-5.5": (4.00, 20.00, 5.00, 0.20),
    "titan-embed-v2": (0.02, 0.0, 0.0, 0.0),
}


# --- Measured from the synthetic pack (chars / 4, the deck's rule of thumb) -------------------
def measure() -> dict:
    breaks = json.loads((REPO / "data/breaks/breaks.json").read_text("utf-8"))
    with (REPO / "data/trades/trades.csv").open() as f:
        trades = list(csv.DictReader(f))
    with (REPO / "data/ssi/ssi.csv").open() as f:
        ssi = [r for r in csv.DictReader(f) if r["status"] == "active"]
    keep = [
        "id",
        "trade_id",
        "counterparty",
        "break_type",
        "opened_at",
        "settlement_date",
        "value_inr",
        "description",
        "mismatch_field",
        "booked_value",
        "counterparty_value",
        "details",
    ]

    def tok(o):
        return len(json.dumps(o)) / 4

    n = len(breaks)
    types = Counter(b["break_type"] for b in breaks)
    alloc = [b for b in breaks if b["break_type"] == "allocation"]
    per_cp = Counter(r["counterparty_id"] for r in ssi)
    return {
        "break": round(statistics.mean(tok({k: b[k] for k in keep}) for b in breaks)),
        "trade": round(statistics.mean(tok(t) for t in trades)),
        "ssi": round(statistics.mean(tok(r) for r in ssi) * statistics.mean(per_cp.values())),
        "share": {k: v / n for k, v in types.items()},
        "alloc_routine": sum(b["routine"] for b in alloc) / len(alloc),
        "n_breaks": n,
    }


M = measure()

# --- Assumptions shared by all options (A) ---------------------------------------------------
SOP_CHUNK, TOP_K = 300, 5  # Bedrock KB default fixed-size chunking (300 tokens), 5 results
RETRIEVED = SOP_CHUNK * TOP_K
CONFIRMATION = 2500  # one confirmation PDF as text (2 pages)
EMAIL, EMAIL_SHARE = 700, 0.4  # counterparty email thread, share of breaks that have one
COMPARE = 150  # deterministic field-comparison result
QUERY = 60  # analyst question / embedding query
WARM = 0.95  # share of cached-prefix calls that hit a warm cache (~1 break a minute per step)


@dataclass
class Call:
    """One model call. `prefix` is the static, cacheable start of the prompt."""

    name: str
    model: str
    prefix: int  # static tokens (instructions, schema, examples, tool definitions)
    dynamic: int  # per-break tokens (break, lookups, retrieved text, history)
    out: int  # visible output tokens
    reasoning: int  # thinking tokens, billed as output
    cached: bool  # does the service let us put a cache point after the prefix?
    calls: float = 1.0  # calls per break when this step runs

    def tokens(self) -> dict:
        c = self.calls
        if self.cached:
            return {
                "in": c * self.dynamic,
                "cw": c * self.prefix * (1 - WARM),
                "cr": c * self.prefix * WARM,
                "out": c * self.out,
                "rs": c * self.reasoning,
            }
        return {
            "in": c * (self.prefix + self.dynamic),
            "cw": 0.0,
            "cr": 0.0,
            "out": c * self.out,
            "rs": c * self.reasoning,
        }

    def usd(self) -> float:
        p_in, p_out, p_cw, p_cr = PRICES[self.model]
        t = self.tokens()
        return (
            t["in"] * p_in + t["cw"] * p_cw + t["cr"] * p_cr + (t["out"] + t["rs"]) * p_out
        ) / 1e6


def embed(calls: float) -> Call:
    return Call("query embedding", "titan-embed-v2", 0, QUERY, 0, 0, False, calls)


# --- Option A: Bedrock Knowledge Base (RetrieveAndGenerate), answer-only --------------------
# Same for every break type: analysts ask 3 questions on 80% of breaks (Day 4 deck).
# RetrieveAndGenerate builds the prompt itself, so no cache point can be set (A).
def option_a(break_type: str, s=None) -> list[Call]:
    s = s or {}
    q, share = 3, 0.8
    history = 800  # average session history over questions 1-3: (0 + 800 + 1,600) / 3
    gen = Call(
        "KB answer (RetrieveAndGenerate)",
        s.get("model", "sonnet-5.5"),
        700,
        QUERY + M["break"] + s.get("retrieved", RETRIEVED) + history,
        300,
        150 * s.get("rs_x", 1),
        s.get("cache_a", False),
        q * share,
    )
    rewrite = Call(
        "follow-up query rewrite (session)",
        s.get("model", "sonnet-5.5"),
        600,
        300,
        60,
        0,
        False,
        (q - 1) * share,
    )
    return [embed(q * share), rewrite, gen]


# --- Option B: Bedrock Flows (fixed path, model only classifies, extracts and drafts) --------
def option_b(break_type: str, s=None) -> list[Call]:
    s = s or {}
    rs, cache, big = s.get("rs_x", 1), s.get("cache", True), s.get("model", "sonnet-5.5")
    retrieved = s.get("retrieved", RETRIEVED)
    calls = [
        Call(
            "classify + missing fields (prompt node)",
            s.get("classify", "haiku-5.5"),
            1800,
            M["break"] + M["trade"],
            80,
            100 * rs,
            cache,
        )
    ]
    routine_alloc = M["alloc_routine"] if break_type == "allocation" else 0
    draft_path = {"ssi_mismatch": 1, "price_quantity": 1, "allocation": routine_alloc}.get(
        break_type, 0
    )
    kb_only = {
        "insufficient_securities": 1,
        "corporate_action": 1,
        "allocation": 1 - routine_alloc,
    }.get(break_type, 0)
    if break_type == "price_quantity":
        calls.append(
            Call(
                "extract confirmation fields (prompt node)",
                "haiku-5.5",
                600,
                CONFIRMATION,
                250,
                100 * rs,
                cache,
            )
        )
    if draft_path:
        email = EMAIL * EMAIL_SHARE
        calls += [
            embed(draft_path),
            Call(
                "propose resolution + explain (prompt node)",
                big,
                2000,
                M["break"] + M["trade"] + M["ssi"] + COMPARE + retrieved + email,
                350,
                400 * rs,
                cache,
                draft_path,
            ),
            Call(
                "draft counterparty message (prompt node)",
                big,
                1500,
                350 + M["break"] + 150 + email,
                300,
                200 * rs,
                cache,
                draft_path * 0.9,
            ),
        ]
    if kb_only:
        calls += [
            embed(kb_only),
            Call(
                "SOP answer (KB node, RetrieveAndGenerate)",
                big,
                700,
                M["break"] + M["trade"] + retrieved,
                350,
                300 * rs,
                False,
                kb_only,
            ),
        ]
    # unmatched confirmations: rule + template after classify, no further model call.
    # Analysts still use the option-A layer for one follow-up question on 30% of breaks.
    calls += [
        embed(0.3),
        Call(
            "analyst follow-up question (KB)",
            big,
            700,
            QUERY + M["break"] + retrieved,
            300,
            150 * rs,
            False,
            0.3,
        ),
    ]
    return calls


# --- Option C: Bedrock Agent (orchestration loop, model picks tools) ------------------------
# Tool results the agent pulls per break type, in order (A, from the 03-options placement).
TOOL_PATH = {
    "ssi_mismatch": [
        ("get_trade", M["trade"], 1),
        ("get_ssi", M["ssi"], 1),
        ("kb_search", RETRIEVED, 1),
        ("search_email", EMAIL, EMAIL_SHARE),
    ],
    "price_quantity": [
        ("get_trade", M["trade"], 1),
        ("get_confirmation", CONFIRMATION, 1),
        ("kb_search", RETRIEVED, 1),
        ("search_email", EMAIL, 0.6),
    ],
    "allocation": [
        ("get_trade", M["trade"], 1),
        ("get_ssi", M["ssi"], 0.5),
        ("kb_search", RETRIEVED, 1),
    ],
    "unmatched_confirmation": [("get_trade", M["trade"], 1), ("kb_search", RETRIEVED, 1)],
    "insufficient_securities": [
        ("get_trade", M["trade"], 1),
        ("kb_search", RETRIEVED, 1),
        ("kb_search", RETRIEVED, 0.5),
    ],
    "corporate_action": [
        ("get_trade", M["trade"], 1),
        ("kb_search", RETRIEVED, 1),
        ("kb_search", RETRIEVED, 1),
    ],
}
AGENT_PREFIX = 3500  # Bedrock Agents orchestration template + our instructions + tool schemas
STEP_OUT, STEP_RS = 150, 250  # per step: thought + tool call; reasoning
FINAL_OUT = 650  # proposal (350) + draft message (300)


def option_c(break_type: str, s=None) -> list[Call]:
    s = s or {}
    rs, cache, model = s.get("rs_x", 1), s.get("cache", True), s.get("model", "sonnet-5.5")
    k_x = s.get("retrieved", RETRIEVED) / RETRIEVED
    path = TOOL_PATH[break_type] + [("extra step", 300, s.get("extra_steps", 0))]
    calls, scratch = [], 0.0
    for i, (tool, size, p) in enumerate(path):
        size = size * k_x if tool == "kb_search" else size
        calls.append(
            Call(
                f"step {i + 1}: decide + call {tool}",
                model,
                AGENT_PREFIX,
                QUERY + M["break"] + scratch,
                STEP_OUT,
                STEP_RS * rs,
                cache,
                p,
            )
        )
        if tool == "kb_search":
            calls.append(embed(p))
        scratch += p * (size + STEP_OUT)
    calls.append(
        Call(
            "final: proposal + draft",
            model,
            AGENT_PREFIX,
            QUERY + M["break"] + scratch,
            FINAL_OUT,
            400 * rs,
            cache,
        )
    )
    replan = 0.10  # 10% of breaks need one re-plan step (bad tool input, empty result)
    calls.append(
        Call(
            "re-plan / retry step",
            model,
            AGENT_PREFIX,
            M["break"] + scratch,
            STEP_OUT,
            STEP_RS * rs,
            cache,
            replan,
        )
    )
    calls.append(
        Call(
            "analyst follow-up turn (same session)",
            model,
            AGENT_PREFIX,
            QUERY + M["break"] + scratch + FINAL_OUT,
            300,
            200 * rs,
            cache,
            0.3,
        )
    )
    return calls


OPTIONS = {"A": option_a, "B": option_b, "C": option_c}


def per_type(opt: str, s=None) -> dict[str, float]:
    return {t: sum(c.usd() for c in OPTIONS[opt](t, s)) for t in M["share"]}


def blended(opt: str, s=None, types=None) -> float:
    types = types or list(M["share"])
    w = sum(M["share"][t] for t in types)
    return sum(M["share"][t] * per_type(opt, s)[t] for t in types) / w


def monthly_tokens(opt: str, per_day: float = 1200, s=None) -> dict:
    tot = Counter()
    for t, share in M["share"].items():
        for c in OPTIONS[opt](t, s):
            for k, v in c.tokens().items():
                tot[(c.model, k)] += v * share * per_day * DAYS
    return tot


def fmt_m(x):
    return f"{x / 1e6:,.1f}M"


def main():
    out = []
    p = out.append
    p(
        f"Measured: break {M['break']}, trade {M['trade']}, SSI lookup {M['ssi']} tokens; "
        f"routine allocation share {M['alloc_routine']:.0%}"
    )
    # Step tables for an SSI break (pilot slice) per option
    for opt in "ABC":
        for bt in ("ssi_mismatch", "price_quantity"):
            p(f"\n#### Option {opt}: one {bt} break\n")
            p(
                "| Step | Model | Calls | Input | Cache write | Cache read | Output | Reasoning "
                "| $ per break |"
            )
            p("|---|---|---:|---:|---:|---:|---:|---:|---:|")
            for c in OPTIONS[opt](bt):
                t = c.tokens()
                p(
                    f"| {c.name} | {c.model} | {c.calls:.2f} | {t['in']:,.0f} | {t['cw']:,.0f} | "
                    f"{t['cr']:,.0f} | {t['out']:,.0f} | {t['rs']:,.0f} | ${c.usd():.5f} |"
                )
            p(f"| **Total** | | | | | | | | **${sum(c.usd() for c in OPTIONS[opt](bt)):.4f}** |")
    p("\n#### Cost per break by type (USD)\n")
    p("| Break type | Share | A | B | C |")
    p("|---|---:|---:|---:|---:|")
    pt = {o: per_type(o) for o in "ABC"}
    for t, sh in M["share"].items():
        p(f"| {t} | {sh:.0%} | ${pt['A'][t]:.4f} | ${pt['B'][t]:.4f} | ${pt['C'][t]:.4f} |")
    p("\n#### Monthly tokens, desk-wide (1,200 breaks a day x 22 days)\n")
    p("| Option | Model | Input | Cache write | Cache read | Output | Reasoning |")
    p("|---|---|---:|---:|---:|---:|---:|")
    for o in "ABC":
        mt = monthly_tokens(o)
        for model in sorted({m for m, _ in mt}):
            p(
                f"| {o} | {model} | "
                + " | ".join(fmt_m(mt[(model, k)]) for k in ("in", "cw", "cr", "out", "rs"))
                + " |"
            )
    p("\n#### Compare\n")
    desk, pilot_day = (
        1200 * DAYS,
        1200 * (M["share"]["ssi_mismatch"] + M["share"]["price_quantity"]) * 0.5,
    )
    slice_ = ["ssi_mismatch", "price_quantity"]
    p("| | A | B | C |")
    p("|---|---:|---:|---:|")
    rows = {
        "$ per break (desk mix)": lambda o: f"${blended(o):.4f}",
        "₹ per break (desk mix)": lambda o: f"₹{blended(o) * FX:.2f}",
        "$ per month, desk-wide": lambda o: f"${blended(o) * desk:,.0f}",
        "$ per year, desk-wide": lambda o: f"${blended(o) * desk * 12:,.0f}",
        "₹ per break, pilot slice (SSI + price/qty)": lambda o: (
            f"₹{blended(o, None, slice_) * FX:.2f}"
        ),
        f"$ per month, pilot (shift A, {pilot_day:.0f}/day)": lambda o: (
            f"${blended(o, None, slice_) * pilot_day * DAYS:,.0f}"
        ),
        "₹ per pilot quarter (13 weeks, 65 days)": lambda o: (
            f"₹{blended(o, None, slice_) * pilot_day * 65 * FX:,.0f}"
        ),
    }
    for k, f in rows.items():
        p(f"| {k} | " + " | ".join(f(o) for o in "ABC") + " |")
    p("\n#### Sensitivity ($ per month, desk-wide; one change at a time)\n")
    sens = [
        ("Base case", {}),
        ("No prompt caching (service ignores cache points)", {"cache": False}),
        ("Caching works in RetrieveAndGenerate too", {"cache_a": True}),
        ("Retrieved text doubles (10 chunks)", {"retrieved": RETRIEVED * 2}),
        ("Reasoning tokens double (higher effort)", {"rs_x": 2}),
        ("Opus 5.5 instead of Sonnet 5.5", {"model": "opus-5.5"}),
        ("Classify on Sonnet 5.5 (B only)", {"classify": "sonnet-5.5"}),
        ("Agent takes 2 extra steps per break (C only)", {"extra_steps": 2}),
    ]
    p("| Change | A | B | C |")
    p("|---|---:|---:|---:|")
    for name, s in sens:
        p(f"| {name} | " + " | ".join(f"${blended(o, s) * desk:,.0f}" for o in "ABC") + " |")
    for name, mult in [
        ("Bedrock in-region premium +10% (A)", 1.10),
        ("Volume +15% (one year of growth)", 1.15),
    ]:
        p(f"| {name} | " + " | ".join(f"${blended(o) * desk * mult:,.0f}" for o in "ABC") + " |")
    print("\n".join(out))


if __name__ == "__main__":
    main()
