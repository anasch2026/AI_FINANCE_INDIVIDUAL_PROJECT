"""Replay every executed card in-sample (2005–2022) and report post-hoc descriptive statistics.

This is an exploratory, post-hoc analysis added after all verdicts were recorded. It changes no
card, verdict, threshold or registry line, writes nothing into alpha-lab/, and never hands a
strategy a session after 2022-12-31: the market is loaded with the lab's own `end` cut, exactly
as `python -m lab.compare` loads it, so the 2023–2025 holdout is not reopened.

For each card it
1. rebuilds the base variant's in-sample run with the lab's own functions (battery.targets,
   battery.strategy_runs, battery.benchmarks, stats.hedged), and checks that the monthly
   benchmark-hedged returns equal the line the registry recorded for that run, to its six
   recorded decimals. The script stops at the first mismatch;
2. reports maximum drawdown and annual turnover, which the archived reports do not publish;
3. computes the lab's own paired comparison against the plain rule TM-017-01
   (lab.compare.difference: alpha difference with the standard error of monthly differences, and
   appraisal-ratio difference with a paired month bootstrap) over the sessions both rules share.

Every capstone card must reproduce its registry line, or the script stops. The reference rule
TM-017-01 ran on 2026-09-24 under an earlier lab version, and lab.compare refuses it because the Git
commit of that run (9a00fbb) is missing. Its replay is reported with its gap and is not required to
match: the paired comparison is therefore against the rule re-run under the current lab, with the
same engine, costs and benchmark as the cards. It stays descriptive: TM-017-01 was judged under
threshold version 1 and the cards were not designed as paired tests.

Needs the experiment environment (alpha-lab/requirements.txt, Python 3.14). From the repository
root:  python -B capstone/replay_in_sample.py
Outputs: capstone/replay-in-sample.csv and capstone/paired-comparison.csv
"""
from pathlib import Path
import csv
import json
import os
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "alpha-lab"
sys.path.insert(0, str(LAB))

import numpy as np                                     # noqa: E402
import pandas as pd                                    # noqa: E402
from lab import battery, compare, costs, data, report, stats   # noqa: E402

OUT = ROOT / "capstone"
REFERENCE = "TM-017-01-time-series-momentum"
CARDS = ["TM-017-01-time-series-momentum", "TM-017-06-elastic-net-trend", "TM-017-07-random-forest-trend",
         "TM-017-08-boosted-trend", "MR-001-01-monthly-liquidity-reversal",
         "MR-001-02-stress-conditioned-reversal", "TM-017-10-volatility-weighted-trend"]
TOLERANCE = 6e-7          # the registry rounds monthly returns to six decimals: half a unit plus float noise


def registry_months(card_id: str) -> dict:
    lines = [json.loads(l) for l in (LAB / "registry" / "trials.jsonl").read_text().splitlines() if l.strip()]
    found = [l for l in lines if l["card"] == card_id and str(l["variant"]) == "0"]
    if len(found) != 1:
        raise RuntimeError(f"{card_id}: expected one recorded base-variant line, found {len(found)}")
    return found[0]["monthly"]


def max_drawdown(returns: pd.Series) -> float:
    wealth = (1 + returns).cumprod()
    return float((wealth / wealth.cummax() - 1).min())


def annual_turnover(result, period) -> float:
    """Value bought plus value sold over the portfolio's value at the previous close, summed over
    the period and divided by its length in years (2.0 = the portfolio traded twice a year)."""
    value = (1 + result.returns).cumprod()
    before = value.shift(1).fillna(1.0)
    trades = result.trades
    traded = trades.assign(gross=trades["value"].abs()).groupby("date")["gross"].sum()
    traded = traded.reindex(result.returns.index, fill_value=0.0)
    scale = 1_000_000.0                                    # engine.INITIAL: trade values are in dollars
    daily = traded / (before * scale)
    window = daily.loc[period]
    return float(window.sum() / (len(window) / stats.PERIODS))


def load_card(card_id: str):
    folder = LAB / "strategies" / card_id
    _, card = report.read_card(folder)
    return card, report.strategy_of(folder / "strategy.py")


def replay(card_id: str, strict: bool = True) -> tuple[dict, object, object]:
    card, strategy = load_card(card_id)
    market = battery.restrict(data.load(end=battery.IN_SAMPLE[1]), card.universe).window(*card.in_sample)
    if market.prices.index.max() > pd.Timestamp(battery.IN_SAMPLE[1]):
        raise RuntimeError("a session after the in-sample end reached the strategy")
    positions = battery.targets(strategy, market, dict(card.variants[0]))
    result, doubled = battery.strategy_runs(market, positions, costs.CRYPTO)
    bench, _ = battery.benchmarks(market, positions, costs.CRYPTO)
    held = battery.first_held(positions)
    period = slice(held, pd.Timestamp(card.in_sample[1]))
    x, b = battery.excess(result, market.rf, period), battery.excess(bench, market.rf, period)
    hedged_monthly = battery.monthly(stats.hedged(x, b))
    recorded = registry_months(card_id)
    replayed = {when.strftime("%Y-%m"): float(v) for when, v in hedged_monthly.dropna().items()}
    if list(replayed) != list(recorded):
        raise RuntimeError(f"{card_id}: replayed months differ from the registry's")
    gap = max(abs(replayed[m] - recorded[m]) for m in recorded)
    if strict and gap > TOLERANCE:
        raise RuntimeError(f"{card_id}: replay differs from the registry by {gap:.2e}; stopping")
    row = dict(
        card=card_id, first_session=f"{held:%Y-%m-%d}", last_session=f"{x.index.max():%Y-%m-%d}",
        months_compared=len(recorded), max_abs_monthly_gap=f"{gap:.1e}",
        reproduces_registry="yes" if gap <= TOLERANCE else "no",
        net_sharpe=f"{stats.sharpe(x):.2f}", benchmark_sharpe=f"{stats.sharpe(b):.2f}",
        alpha_pct_pa=f"{stats.alpha(x, b) * 100:.2f}",
        max_drawdown_pct=f"{max_drawdown(result.returns.loc[period]) * 100:.2f}",
        benchmark_max_drawdown_pct=f"{max_drawdown(bench.returns.loc[period]) * 100:.2f}",
        turnover_pct_pa=f"{annual_turnover(result, period) * 100:.0f}",
        avg_invested_pct=f"{result.weights.loc[period].sum(axis=1).mean() * 100:.0f}")
    return row, card, strategy


def main() -> None:
    rows, loaded = [], {}
    for card_id in CARDS:
        row, card, strategy = replay(card_id, strict=card_id != REFERENCE)
        rows.append(row)
        loaded[card_id] = (card, strategy)
        print(f"{card_id}: {row['months_compared']} recorded months, max gap {row['max_abs_monthly_gap']}, "
              f"reproduces registry: {row['reproduces_registry']}", flush=True)
    with (OUT / "replay-in-sample.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    reference_card, reference_strategy = loaded[REFERENCE]
    pairs = []
    for card_id in CARDS:
        if card_id == REFERENCE:
            continue
        card, strategy = loaded[card_id]
        if tuple(card.universe) != tuple(reference_card.universe):
            raise RuntimeError(f"{card_id}: not the reference's universe")
        market = battery.restrict(data.load(end=battery.IN_SAMPLE[1]), card.universe).window(*card.in_sample)
        own = battery.first_held(battery.targets(strategy, market, dict(card.variants[0])))
        ref = battery.first_held(battery.targets(reference_strategy, market, dict(reference_card.variants[0])))
        start = max(own, ref)                              # the sessions both rules hold into
        r = compare.difference(market, strategy, dict(card.variants[0]), reference_strategy,
                               dict(reference_card.variants[0]), card.in_sample[1], start)
        pairs.append(dict(
            card=card_id, reference=REFERENCE, start=f"{r['from']:%Y-%m-%d}", end=f"{r['to']:%Y-%m-%d}",
            years=f"{r['years']:.1f}", alpha_pct_pa=f"{r['alpha'] * 100:.2f}",
            reference_alpha_pct_pa=f"{r['reference alpha'] * 100:.2f}",
            alpha_difference_pct_pa=f"{r['difference'] * 100:.2f}",
            standard_error_pct_pa=f"{r['standard error'] * 100:.2f}", t=f"{r['t']:.2f}",
            appraisal_ratio_difference=f"{r['ratio difference']:.2f}",
            appraisal_ratio_difference_se=f"{r["ratio difference's standard error"]:.2f}",
            correlation_of_bets=f"{r['correlation of the bets']:.2f}"))
        print(f"{card_id} vs rule: alpha difference {pairs[-1]['alpha_difference_pct_pa']}%/yr, "
              f"t {pairs[-1]['t']}", flush=True)
    with (OUT / "paired-comparison.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(pairs[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(pairs)
    print("Wrote capstone/replay-in-sample.csv and capstone/paired-comparison.csv; registry and cards untouched.")


if __name__ == "__main__":
    main()
