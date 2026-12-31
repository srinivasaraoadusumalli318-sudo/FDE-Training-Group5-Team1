"""Integrity checks for the generated synthetic data pack (scripts/generate_synthetic_data.py)."""

import csv
import json
from collections import Counter
from pathlib import Path

import pytest

from sdc.domain.models import Break

PACK = ("breaks/breaks.json", "trades/trades.csv", "ssi/ssi.csv")


@pytest.fixture
def pack(data_dir: Path):
    if not all((data_dir / p).exists() for p in PACK):
        pytest.skip("synthetic pack not generated; run `make data`")
    breaks = json.loads((data_dir / PACK[0]).read_text(encoding="utf-8"))
    with (data_dir / PACK[1]).open(encoding="utf-8") as f:
        trades = {r["trade_id"]: r for r in csv.DictReader(f)}
    with (data_dir / PACK[2]).open(encoding="utf-8") as f:
        ssi = {r["ssi_id"]: r for r in csv.DictReader(f)}
    return breaks, trades, ssi


def test_breaks_fit_domain_model(pack):
    breaks, _, _ = pack
    for b in breaks:
        Break.model_validate(b)


def test_referential_integrity(pack):
    breaks, trades, ssi = pack
    for b in breaks:
        t = trades[b["trade_id"]]
        assert t["counterparty_name"] == b["counterparty"]
        assert abs(float(t["value_inr"]) - b["value_inr"]) < 0.01
        assert b["settlement_date"].startswith(t["settlement_date"])
    for t in trades.values():
        s = ssi[t["ssi_id"]]
        assert s["counterparty_id"] == t["counterparty_id"]
        assert (s["asset_class"], s["currency"]) == (t["asset_class"], t["currency"])


def test_sample_breaks_carried_over_unchanged(pack, data_dir: Path):
    breaks, _, _ = pack
    by_id = {b["id"]: b for b in breaks}
    for s in json.loads((data_dir / "sample/breaks.json").read_text(encoding="utf-8")):
        assert all(by_id[s["id"]][k] == v for k, v in s.items())


def test_distribution_matches_discovery(pack):
    breaks, _, _ = pack
    n = len(breaks)
    shares = Counter(b["break_type"] for b in breaks)
    assert abs(shares["ssi_mismatch"] / n - 0.28) < 0.01
    assert abs(shares["price_quantity"] / n - 0.17) < 0.01
    assert 0.30 <= sum(b["escalated"] for b in breaks) / n <= 0.40
    assert 0.04 <= sum(b["aged_past_t2"] for b in breaks) / n <= 0.08
    assert 0.52 <= sum(b["routine"] for b in breaks) / n <= 0.62
    assert any(b["is_adversarial"] for b in breaks)
