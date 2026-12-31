# 03 · Options: Break types on the solution spectrum

> **SYNTHETIC DATA.** Every name and number below is invented for the FDE training exercise
> (Day 4, Try it 1; Day 5, Labs 1–4). Inputs come from [`../01-discovery/README.md`](../01-discovery/README.md) and
> [`../02-value/README.md`](../02-value/README.md). Markers: **S** said, **M** measured, **A** assumed.

Increments covered: **1.8** start: a rung for each break type (draft v0.1, 2026-12-30);
**1.7** token cost model for options A, B and C (draft v0.1, 2026-12-31; [below](#cost-model-v1-increment-17-tokens-only)), and
**1.8** options trade-off matrix and recommendation (draft v0.1, 2026-12-31;
[below](#options-trade-off-matrix-increment-18)). Still to come: the Lab 2 spike log on ten breaks.

## The spectrum and the three facts every placement must respect

| Rung | Name | Example |
|-----:|------|---------|
| 1 | SaaS copilot | Bought and configured assistant |
| 2 | Managed AWS | Bedrock Knowledge Bases, Bedrock Agents |
| 3 | Workflow | Step Functions, Bedrock Flows |
| 4 | Agent framework | LangGraph or Strands on AgentCore |
| 5 | Custom build | Our own services and code |

Rule: move right only when the rung on the left cannot meet the success criteria.

Every placement must fit: (1) **the workload**: ~1,200 breaks a day, ~22 min each, ~35% escalated
(S); (2) **the reach**: read-only trade and SSI lookups, confirmation files, the SOP wiki, and a
Settlement Core with batch files only (S); (3) **the guardrail**: unapproved writes = 0.
Rung 1 is ruled out for every type that drafts or prepares a correction: no SaaS product offers the
custom approval flow, two-approver rule or 18:00 batch file that compliance requires.

---

## Try it 1: place the six break types

### Steps 01–03: share, input and path

| # | Break type | Share (S, deck) | ~Per day | Input | Path |
|---|------------|----------------:|---------:|-------|------|
| 1 | SSI mismatch | 28% | 336 | **Structured**: SSI fields on the confirmation vs the SSI database record | **Fixed**: compare fields → check for a recent SSI change → propose correction or chase → approval |
| 2 | Missing or wrong allocation | 20% | 240 | **Structured** block and allocation records, plus free-text front-office instructions | **Fixed for half** (matches standing allocation instructions); **handoff for half** (front office must rebook) (S, ops lead) |
| 3 | Price or quantity mismatch | 17% | 204 | **Semi-structured**: confirmation PDF (needs extraction) vs the booking (structured); sometimes an email thread | **Mostly fixed**: extract → compare fields with tolerance rules → decide which side is wrong → draft chase. **Search** when the cause is buried in email history |
| 4 | Unmatched confirmation | 15% | 180 | **Structured**: confirmation status and age | **Fixed**: timed reminder chase, escalate if no reply (S, ops lead: "mostly a reminder chase") |
| 5 | Insufficient securities | 11% | 132 | **Structured** positions, but the decision needs market context | **Judgement**: borrow, partial settle or shape; "needs a trader decision" (S, ops lead) |
| 6 | Corporate-action impact | 9% | 108 | **Free text**: event notices, terms, entitlement rules | **Search and judgement**: "every event is different" (S, ops lead) |

### Steps 04 and 05: lowest rung that could work, with a one-line reason

| # | Break type | First thought (where it came from) | **Lowest rung** | One-line reason | Moved lower? |
|---|------------|-------------------------------------|-----------------|-----------------|:------------:|
| 1 | SSI mismatch | Agent (Day 3 lean: option C for the whole slice) | **3 · Workflow**, calling a rung 2 knowledge base for the cited SOP | Comparing two sets of SSI fields is a rule, not language, and the steps can be drawn in advance; the model only drafts the chase | **Yes** (4 → 3) |
| 2 | Missing or wrong allocation | Workflow, agent for the routine half (discovery synthesis) | **3 · Workflow** for the routine half; rebooks stay human | Routine splits match a fixed rule against standing instructions; the other half is a handoff to the front office that no rung removes | **Yes** (4 → 3) |
| 3 | Price or quantity mismatch | Extraction + agent proposal (discovery synthesis; Day 3 lean C) | **3 · Workflow** with an extraction step (Textract or a model) and a model step to draft | Once fields are extracted, the comparison is a rule with tolerances; the path is fixed for most cases, and a fixed path is easier to prove to compliance | **Yes** (4 → 3) |
| 4 | Unmatched confirmation | Rule / workflow, not an agent (discovery synthesis) | **Below the spectrum: a rule** (scheduled reminder with a template); rung 3 only if reminders need tailoring | A timer and a template need no model at all; the confirmation platform may already have a chaser (unknown → platform owner) | **Yes** (3 → rule) |
| 5 | Insufficient securities | Human, with SOP support (discovery synthesis) | **2 · Managed AWS**: knowledge base answers with citations; **no actions** | The decision belongs to a trader; the analyst needs the right SOP fast, not a proposal | No |
| 6 | Corporate-action impact | Human + SOP support; agent later at most (discovery synthesis) | **2 · Managed AWS**: knowledge base answers with citations; **no actions** | Every event is different and an error is costly; at ~108 a day the saving from an agent loop is too small to pay for its testing and security burden | No |

**Done-when check:** every type has a rung and a reason; **four** are placed lower than first thought
(1, 2, 3 and 4). No break type needs rung 4 or 5 on today's evidence. Rung 5 is still needed, but for
an integration, not a break type: no product writes Settlement Core's 18:00 batch file, so the
batch file builder and the approval gate are custom (build the integration and controls, buy the rest).

### Step 06: the placement I am least sure of

**Price or quantity mismatch (#3), at rung 3.**

- *Why it might belong at rung 4:* when the confirmation and the booking disagree and the cause is
  in a free-text email thread ("we amended the order by phone"), the next step is a search, not a
  fixed branch. That is the case the deck says an agent is for.
- *Why I kept it at rung 3:* the ops lead's last case was solved by a fixed path (compare, chase,
  re-confirm), and the RPA failure was about PDF layouts, which extraction fixes, not about judgement.
- *How to settle it:* when tagging the 300 historical tickets, mark each price/qty break as
  "fields decide it" or "needed the email trail". **If more than ~30% need the email trail (A), test
  a rung 4 branch for that subset only**, behind the same approval gate.

---

## What this means for Day 5

| Option (project doc) | Rung | Break types it fits on this evidence |
|----------------------|------|--------------------------------------|
| A. Knowledge-base copilot (assistive, no actions) | 2 | Insufficient securities, corporate actions (20%); SOP support for every type |
| B. Deterministic workflow (Step Functions or Flows with model steps) | 3 | SSI mismatch, routine allocations, price/qty (55% with allocations; **45% = the pilot slice**) |
| C. Agent with approval gate (LangGraph on AgentCore) | 4 | None outright; possibly the email-trail subset of price/qty |
| No model | rule | Unmatched confirmations (15%) |

**Change to the Day 3 lean.** The to-be map in `02-value` assumed option C. This placement says the
pilot slice fits **option B**, with option A as the SOP layer underneath, and option C kept for the
subset that turns out to need a search. Day 5 has to show C is worth its extra cost and control
burden before it can be preferred. Expected knock-ons once confirmed:

- **Token model (1.7):** a workflow makes a fixed, small number of model calls per break; an agent
  loop makes more. Confirmed by the [cost model below](#cost-model-v1-increment-17-tokens-only):
  B is about ₹2 of tokens per in-scope break against the ₹5 placeholder, and C costs about 2.2x B.
- **To-be map:** the steps stay the same, and so do the three human approvals; only "copilot picks tools and
  steps" becomes "fixed steps, model classifies and drafts".
- **Sprint 2:** the project plan builds a LangGraph agent. If B is preferred, the agent work can
  focus on the price/qty email-trail branch.

### Open questions from this exercise

| Question | Answers it | Owner |
|----------|-----------|-------|
| Share of price/qty breaks that need the email trail | Tag 300 historical tickets | Me + ops lead |
| Does the confirmation platform already send reminders? | Placement of #4 | Confirmation platform owner (to find) |
| Can static data take SSI corrections faster than weekly? | Root cause of #1 | Static data team lead |
| Are standing allocation instructions held anywhere structured? | Routine half of #2 | Front office / ops lead |

---

## Cost model v1 (increment 1.7): tokens only

> **Scope: model tokens only**, as agreed for this draft. These are left out and must be added
> before the Day 5 matrix: the knowledge-base vector store floor, Bedrock Flows node-transition
> fees, Bedrock Guardrails text units, Lambda, logging and monitoring. **All prices are
> placeholders** (see the price table). Rerun with `python3 scripts/cost_model.py`; the tables
> below are its output. Markers: **S** said, **M-syn** measured on the synthetic data pack
> (`data/`), **A** assumed.

### How each option is built on Bedrock

| | A. Knowledge-base copilot | B. Deterministic workflow | C. Agent with approval gate |
|---|---|---|---|
| **AWS service** | **Bedrock Knowledge Bases**, `RetrieveAndGenerate` with sessions | **Bedrock Flows**: prompt nodes, condition nodes, Lambda nodes, knowledge-base node | **Bedrock Agents**: action groups (`get_trade`, `get_ssi`, `get_confirmation`, `search_email`), the same knowledge base, return of control for approval |
| **Who picks the steps** | The analyst, by asking | The flow (drawn in advance) | The agent's orchestration loop |
| **Model calls per break** | 3 questions on 80% of breaks, plus follow-up query rewrites | Classify every break; extract only for price/qty; propose and draft only on the draft path; one KB answer for judgement types; none for unmatched (rule) | 3–5 orchestration steps by type, plus final answer, re-plans and a follow-up turn |
| **Models** | Sonnet 5.5 (generation), Titan Text Embeddings V2 (queries) | Haiku 5.5 (classify, extract), Sonnet 5.5 (propose, draft, SOP answer), Titan V2 | Sonnet 5.5 (every step), Titan V2 |
| **Prompt caching** | **None** in the base case: `RetrieveAndGenerate` builds the prompt, so we cannot place a cache point (A) | Cache point after each prompt node's static prefix (A: AI Builder to confirm on Flows prompt nodes) | Cache point after the orchestration template and tool schemas (A: AI Builder to confirm on Bedrock Agents) |
| **Lookups and comparisons** | None (answer-only) | Lambda nodes, **no tokens**: `get_trade`, `get_ssi`, field comparison | Tool results go back into the prompt **on every later step** |

Why the model per step: the Day 4 rule is "start small, move up only when the golden set says so".
Classification into six labels and field extraction are bounded tasks (Haiku). Proposals and
counterparty drafts are judged on tone and accuracy (C9 rubric), so they use Sonnet. Opus appears
only as a sensitivity line.

### Assumptions

**Volume and mix**

| # | Input | Value | Source |
|---|-------|-------|--------|
| V1 | Breaks per day, desk-wide | 1,200 | S, ops dashboard; also the size of the synthetic break set (M-syn) |
| V2 | Working days a month | 22 | Day 4 deck |
| V3 | Break-type mix | 28 / 20 / 17 / 15 / 11 / 9% | S, deck; M-syn: exact in `data/breaks/` |
| V4 | Routine share of allocation breaks (B takes these down the draft path) | 44% | M-syn, `routine` flag; ops lead said "half" (S) |
| V5 | Pilot volume: shift A, SSI + price/qty only | 270 a day | A, half of 540 (02-value ROI I3) |
| V6 | Pilot length | 13 weeks = 65 working days | S, sponsor; 02-value |

**Token sizes** (chars ÷ 4, the deck's rule; the AI Builder replaces these with counts from three real calls)

| # | Input | Tokens | Source |
|---|-------|-------:|--------|
| T1 | One break as the model sees it | 121 | M-syn, `data/breaks/breaks.json` |
| T2 | `get_trade` result | 193 | M-syn, `data/trades/trades.csv` |
| T3 | `get_ssi` result: ~3 active rows per counterparty | 524 | M-syn, `data/ssi/ssi.csv` |
| T4 | Retrieved SOP text: 5 chunks × 300 tokens | 1,500 | A, Bedrock KB defaults (fixed-size chunking, 5 results) |
| T5 | Confirmation PDF as text (2 pages) | 2,500 | A; check on the 60 data-pack PDFs |
| T6 | Counterparty email thread, on 40% of breaks | 700 | A; check on the 120 data-pack emails |
| T7 | Static prefixes: classify 1,800; extract 600; propose 2,000; draft 1,500; KB template 700 | as listed | A: instructions, schema, policy extract, few-shot examples |
| T8 | Bedrock Agents orchestration prefix: template + instructions + 4 tool schemas + KB description | 3,500 | A; read from the agent's trace in the sandbox |
| T9 | Visible output: classify 80; extract 250; propose 350; draft 300; KB answer 300–350; agent step 150; agent final 650 | as listed | A; Day 4 deck for answer and draft |
| T10 | **Reasoning (thinking) tokens, billed as output**: classify 100; extract 100; propose 400; draft 200; KB answer 150–300; agent step 250; agent final 400 | as listed | A: adaptive thinking is on by default on the 5.5 models; effort `low` for classify, `medium` for the rest |

**Caching and behaviour**

| # | Input | Value | Source |
|---|-------|-------|--------|
| C1 | Cache TTL | 5 minutes | A: about one break a minute per step keeps the 5-minute cache warm, so the 1-hour TTL (2× write) buys nothing |
| C2 | Calls that hit a warm cache | 95% (5% pay the 1.25× write) | A: cold starts after gaps such as shift change and lunch |
| C3 | Analyst questions in A | 3 per break, on 80% of breaks | Day 4 deck |
| C4 | Follow-up questions in B and C | 1 per break, on 30% of breaks | A: B keeps option A as the SOP layer; C answers in the same agent session (full history resent) |
| C5 | Agent tool path | SSI: trade, SSI, KB, email (40%). Price/qty: trade, confirmation, KB, email (60%). Allocation: trade, SSI (50%), KB. Unmatched: trade, KB. Insufficient: trade, KB, KB (50%). Corporate action: trade, KB, KB | A, from the placement table above; email share for price/qty is the open "email trail" question |
| C6 | Agent re-plan or retry step | 10% of breaks | A: bad tool input or empty result |
| C7 | Agent loop cap | 8 steps | A: guardrail on spend (Day 4); not reached in the base case |
| C8 | Exchange rate | ₹85.40 per USD | Same rate as the synthetic data pack |

**Prices: placeholders.** These are Anthropic's first-party list prices (claude-api reference, cached
2026-11-03). **Bedrock prices Claude separately**: the Solution Architect replaces this table from
the AWS Pricing Calculator for the approved region.

| Model (Bedrock) | Input $/1M | Output and reasoning $/1M | Cache write (5 min) $/1M | Cache read $/1M |
|---|---:|---:|---:|---:|
| Claude Haiku 5.5 | 0.10 | 0.50 | 0.125 | 0.01 (A: 0.1× input) |
| Claude Sonnet 5.5 | 2.00 | 10.00 | 2.50 | 0.10 |
| Claude Opus 5.5 (sensitivity only) | 4.00 | 20.00 | 5.00 | 0.20 |
| Titan Text Embeddings V2 | 0.02 | n/a | n/a | n/a |

Batch inference (about 50% off) does not apply to live handling, because an analyst is waiting on
every call. It only applies to evals and nightly re-scoring, which are not in this run cost.

### Steps and tokens for one break (pilot slice)

Tokens are per break: they already include the calls-per-break multiplier. Option A is the same for
every break type.

#### Option A: any break

| Step | Model | Calls | Input | Cache write | Cache read | Output | Reasoning | $ per break |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| query embedding | titan-embed-v2 | 2.40 | 144 | 0 | 0 | 0 | 0 | $0.00000 |
| follow-up query rewrite (session) | sonnet-5.5 | 1.60 | 1,440 | 0 | 0 | 96 | 0 | $0.00384 |
| KB answer (RetrieveAndGenerate) | sonnet-5.5 | 2.40 | 7,634 | 0 | 0 | 720 | 360 | $0.02607 |
| **Total** | | | | | | | | **$0.0299** |

#### Option B: one SSI mismatch break

| Step | Model | Calls | Input | Cache write | Cache read | Output | Reasoning | $ per break |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| classify + missing fields (prompt node) | haiku-5.5 | 1.00 | 314 | 90 | 1,710 | 80 | 100 | $0.00015 |
| `get_trade`, `get_ssi`, compare (Lambda nodes) | none | 1.00 | 0 | 0 | 0 | 0 | 0 | $0 |
| query embedding (KB node) | titan-embed-v2 | 1.00 | 60 | 0 | 0 | 0 | 0 | $0.00000 |
| propose resolution + explain (prompt node) | sonnet-5.5 | 1.00 | 2,768 | 100 | 1,900 | 350 | 400 | $0.01348 |
| draft counterparty message (prompt node) | sonnet-5.5 | 0.90 | 811 | 68 | 1,282 | 270 | 180 | $0.00642 |
| analyst follow-up question (KB) + embedding | sonnet-5.5 | 0.30 | 732 | 0 | 0 | 90 | 45 | $0.00278 |
| **Total** | | | | | | | | **$0.0228** |

A price/qty break adds **extract confirmation fields** (Haiku 5.5: 2,500 input, 30 cache write,
570 cache read, 250 output, 100 reasoning; $0.00043), for a total of **$0.0233**.

#### Option C: one SSI mismatch break

| Step | Model | Calls | Input | Cache write | Cache read | Output | Reasoning | $ per break |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| step 1: decide + call `get_trade` | sonnet-5.5 | 1.00 | 181 | 175 | 3,325 | 150 | 250 | $0.00513 |
| step 2: decide + call `get_ssi` | sonnet-5.5 | 1.00 | 524 | 175 | 3,325 | 150 | 250 | $0.00582 |
| step 3: decide + call `kb_search` (+ embedding) | sonnet-5.5 | 1.00 | 1,258 | 175 | 3,325 | 150 | 250 | $0.00717 |
| step 4: decide + call `search_email` | sonnet-5.5 | 0.40 | 1,139 | 70 | 1,330 | 60 | 100 | $0.00419 |
| final: proposal + draft | sonnet-5.5 | 1.00 | 3,188 | 175 | 3,325 | 650 | 400 | $0.01765 |
| re-plan / retry step | sonnet-5.5 | 0.10 | 313 | 18 | 332 | 15 | 25 | $0.00110 |
| analyst follow-up turn (same session) | sonnet-5.5 | 0.30 | 1,151 | 53 | 998 | 90 | 60 | $0.00403 |
| **Total** | | | | | | | | **$0.0451** |

#### Option C: one price or quantity break

| Step | Model | Calls | Input | Cache write | Cache read | Output | Reasoning | $ per break |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| step 1: decide + call `get_trade` | sonnet-5.5 | 1.00 | 181 | 175 | 3,325 | 150 | 250 | $0.00513 |
| step 2: decide + call `get_confirmation` | sonnet-5.5 | 1.00 | 524 | 175 | 3,325 | 150 | 250 | $0.00582 |
| step 3: decide + call `kb_search` (+ embedding) | sonnet-5.5 | 1.00 | 3,234 | 175 | 3,325 | 150 | 250 | $0.01112 |
| step 4: decide + call `search_email` | sonnet-5.5 | 0.60 | 2,894 | 105 | 1,995 | 90 | 150 | $0.00865 |
| final: proposal + draft | sonnet-5.5 | 1.00 | 5,334 | 175 | 3,325 | 650 | 400 | $0.02194 |
| re-plan / retry step | sonnet-5.5 | 0.10 | 527 | 18 | 332 | 15 | 25 | $0.00153 |
| analyst follow-up turn (same session) | sonnet-5.5 | 0.30 | 1,795 | 53 | 998 | 90 | 60 | $0.00532 |
| **Total** | | | | | | | | **$0.0595** |

The agent's input grows with every step: each tool result stays in the prompt for all later steps.
That growth, not the number of calls alone, is why C costs more. The 2,500-token confirmation is
re-read on every step after it arrives.

### Cost per break by type (USD, tokens only)

| Break type | Share | A | B | C | What B does |
|---|---:|---:|---:|---:|---|
| SSI mismatch | 28% | $0.0299 | $0.0228 | $0.0451 | classify → lookups → propose → draft |
| Allocation | 20% | $0.0299 | $0.0182 | $0.0354 | 44% draft path, 56% SOP answer (rebook is human) |
| Price or quantity | 17% | $0.0299 | $0.0233 | $0.0595 | classify → extract → compare → propose → draft |
| Unmatched confirmation | 15% | $0.0299 | $0.0029 | $0.0309 | classify, then a rule and template (no model) |
| Insufficient securities | 11% | $0.0299 | $0.0145 | $0.0378 | classify → SOP answer; the trader decides |
| Corporate action | 9% | $0.0299 | $0.0145 | $0.0446 | classify → SOP answer |

### Monthly tokens, desk-wide (1,200 a day × 22 days = 26,400 breaks)

| Option | Model | Input | Cache write | Cache read | Output | Reasoning |
|---|---|---:|---:|---:|---:|---:|
| A | Sonnet 5.5 | 239.6M | 0 | 0 | 21.5M | 9.5M |
| A | Titan V2 | 3.8M | | | | |
| B | Haiku 5.5 | 19.5M | 2.5M | 47.7M | 3.2M | 3.1M |
| B | Sonnet 5.5 | 90.4M | 2.4M | 45.2M | 14.1M | 11.9M |
| B | Titan V2 | 1.8M | | | | |
| C | Sonnet 5.5 | 201.6M | 19.9M | 378.2M | 31.5M | 32.0M |
| C | Titan V2 | 1.8M | | | | |

These are the quantities to enter in the Pricing Calculator, one estimate per option. Reasoning
tokens go in as output.

### Compare

| | A. KB copilot | B. Flows workflow | C. Bedrock Agent |
|---|---:|---:|---:|
| $ per break (desk mix) | $0.0299 | **$0.0173** | $0.0426 |
| ₹ per break (desk mix) | ₹2.55 | **₹1.48** | ₹3.64 |
| $ per month, desk-wide | $790 | **$457** | $1,125 |
| $ per year, desk-wide | $9,476 | **$5,483** | $13,505 |
| ₹ per break, pilot slice (SSI + price/qty) | ₹2.55 | **₹1.96** | ₹4.32 |
| $ per month, pilot (shift A, 270 a day) | $178 | **$137** | $300 |
| ₹ per pilot quarter (65 days) | ₹44,831 | **₹34,455** | ₹75,741 |
| Drafts messages and prepares corrections? | No | Yes, with approval | Yes, with approval |

### Sensitivity ($ per month, desk-wide; one change at a time)

| Change | A | B | C |
|---|---:|---:|---:|
| Base case | $790 | $457 | $1,125 |
| No prompt caching (service ignores cache points) | $790 | $546 | **$1,834** |
| Caching works in `RetrieveAndGenerate` too | $711 | $457 | $1,125 |
| Retrieved text doubles (10 chunks) | $980 | $548 | $1,281 |
| Reasoning tokens double (higher effort) | $885 | $577 | $1,445 |
| Opus 5.5 instead of Sonnet 5.5 | $1,579 | $908 | $2,251 |
| Classify on Sonnet 5.5 (B only) | $790 | $527 | $1,125 |
| Agent takes 2 extra steps per break (C only) | $790 | $457 | $1,792 |
| Bedrock in-region price premium +10% (A) | $869 | $503 | $1,238 |
| Volume +15% (one year of growth) | $908 | $525 | $1,294 |

### Reading

- **B is cheapest and does the most.** It is 42% cheaper than A and 59% cheaper than C desk-wide.
  This matches the Day 4 demo's ordering. The reasons: lookups and comparisons are Lambda nodes
  that use no tokens, unmatched confirmations need no model after classification, and
  classification runs on Haiku for about $0.00015 per break.
- **C is 2.2–2.5× B, and it is the option most exposed to its assumptions.** The tokens re-read
  per step and the loop length drive it. If Bedrock Agents does not honour our cache point, C rises
  63% (to $1,834). Two extra steps per break raise it 59%. So the agent needs a step cap (C7) and a
  per-break token log from day one (Day 4 "guardrails on spend").
- **A's cost is the analysts' questions, not the breaks.** Three questions per break, with no
  caching inside `RetrieveAndGenerate`, cost more than B's whole fixed path. If analysts ask fewer
  questions, A falls proportionally. But A drafts nothing, so it moves C1 the least.
- **Reasoning tokens are a real line:** they are 31% (A), 46% (B) and 50% (C) of output-token spend.
  Keep effort `low` on classify and test `low` against `medium` on propose and draft against the
  golden set before raising it.
- **Tokens are small next to analyst time.** B's ₹1.96 per in-scope break equals about six seconds
  of analyst time at ₹20 a minute. The value case rests on minutes saved (C1), not on token spend.
  The order of A, B and C here matters less than the fixed floors still missing.
- **Update to ROI v1 (02-value, I9):** the ₹5 run-cost placeholder (₹3 model + ₹2 platform) becomes
  **about ₹2 of tokens for B** on the pilot slice. The ₹2 platform share stays a placeholder until
  the vector store and Flows fees are costed.

### Not in this model yet (add before Day 5)

| Item | Why it matters | Owner |
|------|----------------|-------|
| Vector store floor for the knowledge base (OpenSearch Serverless or an alternative) | Likely larger than the token cost for A and B at pilot volume | Solution Architect, Pricing Calculator |
| Bedrock Flows node-transition fees | B runs 6–9 nodes per break | Solution Architect |
| Bedrock Guardrails text units on every input and output | Needed for G4, prompt injection and PII redaction; charged per text unit, not per token | Trust and Eval |
| Evals: 40-case golden set per CI run, LLM judge for the C9 rubric | A run cost, but not per break. A candidate for batch, although Bedrock batch jobs have a minimum record count | Trust and Eval |
| KB ingestion embeddings for the 40 SOPs | One-off and tiny (well under $1) | AI Builder |

### Least certain inputs

1. **Whether Bedrock Flows prompt nodes and Bedrock Agents honour our cache points**, and the
   minimum cacheable prefix on Bedrock (C2). This swings C by 63%. *Check:* the AI Builder reads
   `cacheReadInputTokens` from three sandbox calls per option.
2. **The size of the agent's orchestration prefix and how many steps it really takes** (T8, C5).
   *Check:* run the agent on the 10 golden-set breaks and read the trace.
3. **Bedrock prices in the approved region, and whether the 5.5 models are offered in-region or
   only through a cross-region inference profile.** A cross-region profile also raises a G4
   data-residency question for InfoSec (Arjun Mehta), not just a price question.

---

## Options trade-off matrix (increment 1.8)

> Day 5 method: lock the weights from the client's priorities, score 15 cells on a 1–5 scale with
> anchors and evidence, check the hard gates, then test whether the leader survives other weights.
> The options are scored **as designed in the cost model above** (A = Bedrock Knowledge Base,
> answer-only; B = Bedrock Flows; C = Bedrock Agent with an approval gate), not as labels.
> Markers: **S** said, **M-syn** measured on synthetic data, **A** assumed, **G** guess (no
> evidence yet; the check is named).

### Weights: four stakeholder views, and the locked set

Each stakeholder's weights are derived from what they said in discovery (01-discovery). Only the
locked set is used for the decision; the other four are the sensitivity test.

| Weight set | Fit | Cost | Feasibility | Adoption | Security | Why, in their words |
|------------|----:|-----:|------------:|---------:|---------:|---------------------|
| **Sponsor**: Rohan Kapoor, Head of Settlement Ops | 35 | 20 | 15 | 10 | 20 | "Fewer fails, lower cost per break, analysts freed for the hard cases" puts fit first and cost second. "No new risk… it's dead" keeps security high. He assumed adoption would follow (S) |
| **Ops lead**: Meera Iyer | 30 | 5 | 15 | **35** | 15 | "Analysts must stay in control", "drafts we can trust", and the switched-off RPA bot make adoption her first test. Cost is "not my budget" (A) |
| **Compliance**: Farah Siddiqui | 15 | 5 | 15 | 15 | **50** | "Zero unapproved messages or writes", "a complete audit trail", "a proposal is fine, an action is not" (S) |
| **InfoSec**: Arjun Mehta (*not yet interviewed*) | 10 | 10 | 20 | 10 | **50** | Inferred from the ops lead's account: "where data goes, whether the model can send anything, how access is logged" (A). Feasibility is weighted up for the approved-platform question. Confirm in the InfoSec review |
| **Locked set** (sponsor signs; agreed 2026-12-31, before scoring) | **30** | **15** | **20** | **15** | **20** | Fit is the purpose of the pilot. Security stays at 20 because the hard gates G1–G5 carry the rest of compliance's weight as pass/fail. Cost is 15 because the pilot budget is approved (S) and run cost is small next to analyst time (cost model). Feasibility is 20 because of a one-quarter pilot with a no-API core |

### Scale anchors (Day 5)

| Criterion | 1 means | 5 means |
|-----------|---------|---------|
| Fit | Barely moves C1, C3, C9, C10 | Meets or beats every target |
| Cost | Highest build + run of the three | Lowest of the three |
| Feasibility | Needs skills or services we lack | We can build it comfortably in the pilot window |
| Adoption | Analysts would resist it | Analysts would pull it in |
| Security | Large open risks | Risks small and controlled |

### Scores, with the evidence for each cell

| Criterion | A. Knowledge Base | B. Flows workflow | C. Bedrock Agent |
|-----------|-------------------|-------------------|------------------|
| **Fit** | **2**. It only shortens SOP hunting (step 2, ~3 of ~12 hands-on min; 02-value, A). No lookups, drafts or discrepancy flag, so C1 goes 22 → ~19 min, **short of the ≤16 floor**. C9 and C10 are not addressed | **4**. Covers SSI + price/qty (45%) with lookups, a discrepancy flag and a draft. The ROI gives 11.6 min per assisted break (A). Routine share in the slice is 66% SSI and 92% price/qty (M-syn). Not 5: email-trail cases are handled less well (G: tag tickets) | **4**. Same coverage as B, plus the email-trail subset of price/qty. Not 5: it adds nothing on routine SSI, and a free tool path risks more C13 wrong proposals (G: golden set) |
| **Cost** | **5**. Lowest build: one managed service, no integration or batch file. Tokens are $790/month desk-wide, more than B. The vector store floor is the same for all three | **4**. $457/month in tokens (lowest), but more build: flow, Lambda lookups, extraction, batch file builder | **2**. $1,125/month in tokens (2.5× B), rising to $1,834 if caching fails. Highest build and eval effort: loop testing, tool contracts, traces |
| **Feasibility** | **5**. Bedrock KB over SOPs in S3 is a guided-demo pattern. It is buildable in Sprint 2 | **4**. Flows, Lambda and the KB node are standard. Risks: confirmation PDF extraction (the RPA failed on layouts, S), and the custom 18:00 batch file is needed by B and C alike. Not 5 until we confirm Flows is in the approved region (G) | **3**. Action groups, return-of-control approval and the KB are feasible. But proving behaviour on a non-deterministic path with a 40-case set is hard, and the two-approver gate must sit outside the agent (G: sandbox check) |
| **Adoption** | **3**. Helps new joiners (3-month ramp, S) and fixes "three versions of the SOP" if the wiki owner names the current one. Still four screens and no drafts: "less chasing" is not delivered (S). The sponsor's ambition is unmet | **4**. One screen, facts with sources, a draft, and the analyst approves everything. That matches all five of the ops lead's success words (S). Predictable behaviour suits a team burned by RPA. Not 5: draft quality is untested (G: C9 sample of 20) | **3**. Same screen as B, but harder to predict and explain. "If a tool sends something wrong, it's my name on the incident" (S). The sponsor likes it (S); analysts are wary (S) |
| **Security** | **5**. No tools, no writes, no counterparty email in the loop. Data is internal SOPs. Residual risk: analysts paste SSI details into questions (mitigate with Guardrails PII masking) | **4**. Reads confidential SSI and untrusted email, but on a fixed path. The model cannot choose tools or writes, email text reaches only the draft node, the gate is deterministic, and each node is logged. Not 5: injection into drafts must be tested (19 adversarial breaks, M-syn) | **2**. Reads untrusted email *and* chooses tools, so injection can steer tool calls ("excessive agency" in the brief's risk list). SSI accumulates in the context and traces over several steps. Manageable with a gate and narrow tools, but the open risks are the largest |

**On "all fours" for B:** each 4 names the one thing that stops it being a 5. Those are the checks
in the risks below, not a default score.

### Hard gates first (pass/fail, before totals)

| Gate | A | B | C |
|------|---|---|---|
| G1: unapproved messages or writes = 0 | Pass (takes no actions) | Pass (gate is deterministic, outside the model) | Pass only if the gate sits outside the agent and actions use return of control (design condition) |
| G4: data stays in the approved region | Depends on in-region models (open, cost model) | Same | Same |
| C1 floor: ≤16 hands-on min per in-scope break | **Fail** (~19 min, A) | Pass (11.6 min, A) | Pass (similar to B, A) |

A fails the fit floor on today's estimate. A higher total cannot make it the pilot option on its
own, but it stays the **SOP layer inside B** (the KB node), so its work is not wasted.

### Weighted totals: locked set

| Option | Fit 30 | Cost 15 | Feas 20 | Adopt 15 | Sec 20 | **Total** |
|--------|-------:|--------:|--------:|---------:|-------:|----------:|
| A. Knowledge Base | 2 | 5 | 5 | 3 | 5 | **3.80** |
| B. Flows workflow | 4 | 4 | 4 | 4 | 4 | **4.00** |
| C. Bedrock Agent | 4 | 2 | 3 | 3 | 2 | **2.95** |

### Does the ranking survive other weights?

| Weights (fit, cost, feas, adopt, sec) | A | B | C | Leader | Margin |
|---------------------------------------|---:|---:|---:|--------|-------:|
| **Locked: 30, 15, 20, 15, 20** | 3.80 | **4.00** | 2.95 | **B** | 0.20 |
| Sponsor: 35, 20, 15, 10, 20 | 3.75 | **4.00** | 2.95 | **B** | 0.25 |
| Ops lead: 30, 5, 15, 35, 15 | 3.40 | **4.00** | 3.10 | **B** | 0.60 |
| Compliance: 15, 5, 15, 15, 50 | **4.25** | 4.00 | 2.60 | **A** | 0.25 |
| InfoSec (inferred): 10, 10, 20, 10, 50 | **4.50** | 4.00 | 2.50 | **A** | 0.50 |
| Day 5 fit-heavy: 40, 10, 20, 15, 15 | 3.50 | **4.00** | 3.15 | **B** | 0.50 |
| Day 5 cost-heavy: 10, 40, 20, 15, 15 | **4.40** | 4.00 | 2.55 | **A** | 0.40 |

**Reading.** The leader changes with reasonable weights, so we say so.
- **B** leads under the locked set, the sponsor's and the ops lead's weights.
- **A** leads when security or cost carries 40–50% of the weight, as for compliance and InfoSec.
- **C** never leads on today's scores. It is at or below B on every criterion, so no weight set
  can put it first. It needs a change of *evidence*, not of weights.

**Break-even rule (A against B):** A beats B when cost + feasibility + security > 2 × fit +
adoption. With the locked set that is 55 against 75, so B leads by a clear margin. This is why
compliance's and InfoSec's view must be answered **through the gates** (G1–G5 pass/fail, the audit
trail, the kill switch) rather than by trading away fit.

### If a fact changes (locked weights)

| Evidence change | A | B | C | Leader | What we would do |
|-----------------|---:|---:|---:|--------|------------------|
| E1: >30% of price/qty breaks need the email trail (B fit 3, C fit 5) | 3.80 | 3.70 | 3.25 | A, by 0.10: a tie | Not switch to A (it fails the C1 floor). Add a C-style agent branch for that subset only, behind B's gate (the hybrid in "What this means for Day 5") |
| E2: E1, and C passes the injection and tool-scope tests (C sec 4, feas 4) | 3.80 | 3.70 | **3.85** | C | Re-open C for the price/qty slice |
| E3: drafts score < 3.5 on the C9 rubric (B fit 3, adopt 3) | **3.80** | 3.55 | 2.95 | A | Ship A as the pilot and fix drafting before adding B |
| E4: Bedrock Flows is not available in the approved region (B feas 2) | **3.80** | 3.60 | 2.95 | A | Build the same fixed path in Step Functions (same rung 3) and rescore |
| E5: Flows and Agents ignore cache points (C cost 1) | 3.80 | **4.00** | 2.80 | B | No change |

---

## Recommendation (Day 5 format)

**PREFERRED: Option B, a deterministic workflow on Bedrock Flows, with option A's Knowledge Base
as its SOP node. Weighted total 4.00 against 3.80 (A) and 2.95 (C) on the locked weights.** It is
the only option that passes all three hard gates, and it leads under the sponsor's and the ops
lead's own weights.

**BECAUSE**
1. **It moves the metrics the pilot is judged on.** It is the only option that passes the C1 floor
   *and* addresses drafts (C9) and the SSI-versus-confirmation flag (C11, C12). Evidence: 11.6 against
   22 min (ROI v1, A); 66% of SSI and 92% of price/qty breaks in the slice follow a fixed path
   (M-syn).
2. **It is the cheapest to run and cheaper to prove than C.** ₹1.96 of tokens per in-scope break and
   $137/month for the shift A pilot, against ₹4.32 and $300 for C (cost model). Every step is fixed
   and testable on the 40-case golden set.
3. **It answers compliance's and InfoSec's concerns by design, not by promise.** The model never
   chooses a tool or a write. Email text reaches only the draft node. The approval gate (one
   approver, two for payment changes) and the 18:00 batch release sit outside the model, and every
   node is logged.

### Recommendations by criterion

| Criterion | What we recommend for B | Evidence or check | Owner |
|-----------|-------------------------|-------------------|-------|
| **Fit** | Pilot SSI mismatch + price/qty for shift A only. Measure C1 weekly with the time-in-motion sample. Tag the 300 historical tickets for "needed the email trail" before deciding on a C branch | C1 ≤ 11 target; E1 threshold 30% | Ops lead, AI Builder |
| **Cost** | Haiku 5.5 for classify and extract, Sonnet 5.5 for propose and draft. Cache points on every prompt node. Log tokens per node per break. Budget alarm at 2× the modelled $137/month for the pilot. Cost the vector store floor and Flows node fees next | Cost model; sensitivity worst case $546/month desk-wide | Solution Architect, Platform |
| **Feasibility** | Confirm that Flows, the 5.5 models and the KB are available **in the approved region** in week 1. If not, switch to Step Functions (E4). Build the batch-file builder and the approval gate as the custom (rung 5) parts, shared by any option | Sandbox console check; 18:00 batch S3 drop | Platform and DevOps |
| **Adoption** | Co-design the one-screen view with shift A. Show the source for each fact. Analysts approve and edit every draft. Score 20 drafts on the C9 rubric with the ops lead before go-live. Position it as "less chasing", not headcount | C9 ≥ 4.0; E3 threshold 3.5 | Client Lead, Ops lead |
| **Security** | Bedrock Guardrails on every input and output (prompt attack and PII filters). Treat email as data: it goes only to the draft node, never into a routing decision. Mask SSI account numbers in logs and traces (3.7). Kill switch. Run the 19 adversarial and 36 PII breaks in every eval. InfoSec review with Arjun Mehta before the pilot | G1 = 0, G4; M-syn adversarial set | Trust and Eval |

**RISKS (open, and how to check)**
- **Draft quality is untested.** If C9 < 3.5, A leads (E3). *Check:* Sprint 2 demo, 20 drafts scored
  by the ops lead.
- **The email-trail share is unknown.** If it is over 30%, B ties with A and C becomes worth a
  branch (E1, E2). *Check:* tag the 300 tickets.
- **Service availability and prices in the approved region** (E4; cost model "least certain"
  item 3). *Check:* week 1 console check.
- **There is no spike yet** (Lab 2). The fit scores rest on the design and the ROI assumptions, not
  on a tested number. *Check:* run the classify node on 10 synthetic breaks covering all six types,
  and log the prompt, the answers and the tokens.

**CHOOSE DIFFERENTLY IF**
- **A priority changes → choose A.** If the sponsor adopts compliance's or InfoSec's weighting
  (security ≥ 40, or cost + feasibility + security > 2 × fit + adoption), A leads. Ship it first as
  a no-action SOP assistant and add B's drafting once the gates are proven.
- **A fact changes → add C as a branch.** If more than 30% of price/qty breaks need the email trail
  *and* the agent passes the injection and tool-scope tests, C leads on that slice (3.85). Use it
  behind B's gate for that subset only.
- **A constraint changes → rescore.**
  - If Flows is not offered in the approved region, the same design moves to Step Functions.
  - If Settlement Core ever exposes an API, the batch-file builder can go, but the human approval
    stays.

**PITCH (five beats, one minute)**
1. *Answer:* pilot option B, a fixed-step workflow on Bedrock Flows, on SSI and price/qty breaks
   for shift A.
2. *Why:* it is the only option that cuts analyst minutes below the floor, drafts the chase, and
   never acts without a person.
3. *Evidence:* 22 → 11.6 min per break, ₹2 of tokens per break, $137 a month for the pilot, and it
   leads under the sponsor's and the ops lead's weights.
4. *Risks:* draft quality, the email-trail share and in-region availability. Each has a check in
   the first two weeks.
5. *What changes it:* if security outweighs fit, start with A; if the email trail dominates price/qty
   breaks, add an agent branch for that slice only.
