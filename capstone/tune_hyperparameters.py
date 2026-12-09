"""Nested time-series hyperparameter tuning of the tree ensembles, forecast evaluation only.

Post-hoc and exploratory, authorised by Anas on 2026-12-09 after all verdicts were recorded. It
creates no position, portfolio return, card, registry line or verdict, and reads no observation after
2022-12-31: the market comes from diagnostics.load_inside(), which truncates every raw frame before
the market is assembled, as the published forecast diagnostic does.

Protocol, fixed before any tuned result was seen:
- the original strategy sources of TM-017-07 (Random Forest) and TM-017-08 (Gradient Boosting)
  are compiled unchanged; only the estimator their make() returns is replaced;
- inside every monthly refit, GridSearchCV chooses the hyperparameters on that 60-month training
  window alone, with a three-fold TimeSeriesSplit and mean squared error, then refits on the whole
  window and forecasts the following month. No future label enters a choice (nested walk-forward);
- the grids are GRIDS below; everything else (features, pooling, scaling, window, memory) is the
  card's own;
- forecasts are scored on the same fund-months and with the same functions as manuscript Table 4.
  Before tuning, the script re-runs the fixed published settings and stops unless it reproduces
  Table 4's published R² for each model, so the comparison uses one pipeline.

Run from the repository root with the experiment environment (alpha-lab/requirements.txt):
    python -B capstone/tune_hyperparameters.py
Outputs: capstone/diagnostics/tuned-forecast-metrics.csv and tuned-hyperparameters.csv
"""
from pathlib import Path
import collections
import csv
import sys
import types
import warnings

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "capstone" / "diagnostics"))
import diagnostics as d                                       # noqa: E402  (also puts alpha-lab on the path)
import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor   # noqa: E402
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit               # noqa: E402

OUT = ROOT / "capstone" / "diagnostics"
JOBS = [("Random Forest", "TM-017-07-random-forest-trend", "random-forest"),
        ("Gradient Boosting", "TM-017-08-boosted-trend", "gradient-boosting")]
GRIDS = {
    "random-forest": (RandomForestRegressor(n_estimators=200, random_state=0, n_jobs=1),
                      {"max_depth": [2, 3, 5], "min_samples_leaf": [10, 20, 50], "max_features": [0.33, 0.5, 1.0]}),
    "gradient-boosting": (GradientBoostingRegressor(subsample=0.7, min_samples_leaf=20, random_state=0),
                          {"max_depth": [1, 2, 3], "learning_rate": [0.01, 0.03, 0.1], "n_estimators": [50, 150, 300]}),
}


def strategy_module(card: str, tag: str):
    path = ROOT / "alpha-lab" / "strategies" / card / "strategy.py"
    module = types.ModuleType("tuning_" + tag.replace("-", "_"))
    module.__file__ = str(path)
    exec(compile(path.read_text(), str(path), "exec"), module.__dict__)
    return module


def scored(name: str, module, market, forecasts: pd.DataFrame, common: set) -> pd.DataFrame:
    """The forecasts against the following month's excess returns, on Table 4's fund-months."""
    closes, bill = market.signal_prices.to_numpy(), market.rf.to_numpy()
    rows = module.decision_rows(market.prices.index)
    following = dict(zip(rows[:-1], rows[1:]))
    out = []
    for date in forecasts.index:
        p = market.prices.index.get_loc(date)
        if p not in following:
            continue
        q = following[p]
        assert market.prices.index[q] <= d.END
        X, y = module.features_at(closes, p), module.outcome(closes, bill, p, q)
        keep = np.isfinite(X).all(axis=1) & np.isfinite(y)
        for fund, forecast, actual, k in zip(d.FUNDS, forecasts.loc[date], y, keep):
            if k:
                assert (date, fund) in common
                out.append(dict(model=name, date=date, fund=fund, forecast=forecast, actual=actual))
    return pd.DataFrame(out)


def run(name: str, card: str, tag: str, market, common: set, tuned: bool):
    module = strategy_module(card, tag)
    chosen = []
    if tuned:
        base, grid = GRIDS[tag]
        module.make = lambda which: GridSearchCV(base, grid, cv=TimeSeriesSplit(3),
                                                 scoring="neg_mean_squared_error", n_jobs=-1, refit=True)
        original = module.fitted

        def observe(*args, _original=original, **kwargs):
            result = _original(*args, **kwargs)
            chosen.append(result[0].best_params_)
            return result
        module.fitted = observe
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        forecasts = module.forecasts(market, model=tag, window=60, memory=2400).dropna(how="all")
    assert len(forecasts) == 143 and forecasts.index.max() <= d.END
    frame = scored(name, module, market, forecasts, common)
    metrics = d.metrics(frame, "overall", "all")
    return metrics, chosen, forecasts.index


def main():
    market = d.load_inside()
    assert market.prices.index.max() <= d.END
    legacy = pd.read_csv(OUT / "forecast-observations.csv", parse_dates=["date"])
    common = set(legacy[legacy.model == "Elastic Net"].set_index(["date", "fund"]).index)
    published = {r["model"]: r for r in csv.DictReader((OUT / "forecast-metrics.csv").open())
                 if r["scope"] == "overall"}
    rows, params = [], []
    for name, card, tag in JOBS:
        fixed, _, _ = run(name, card, tag, market, common, tuned=False)
        if f"{fixed['r2_zero_pct']:.2f}" != published[name]["r2_zero_pct"]:
            raise RuntimeError(f"{name}: fixed settings give R² {fixed['r2_zero_pct']:.2f}, "
                               f"not the published {published[name]['r2_zero_pct']}; stopping")
        print(f"{name}: fixed settings reproduce the published R² {published[name]['r2_zero_pct']}%", flush=True)
        tuned, chosen, dates = run(name, card, tag, market, common, tuned=True)
        for setting, m in (("fixed (published)", fixed), ("tuned (nested time-series CV)", tuned)):
            rows.append(dict(model=name, setting=setting, observations=m["observations"],
                             r2_zero_pct=f"{m['r2_zero_pct']:.2f}", rank_ic=f"{m['rank_ic']:.2f}",
                             rank_ic_t_hac3=f"{m['rank_ic_t_hac3']:.2f}", valid_ic_months=m["valid_ic_months"],
                             sign_hit_pct=f"{m['sign_hit_pct']:.2f}"))
        counts = collections.Counter(tuple(sorted(c.items())) for c in chosen)
        top, n = counts.most_common(1)[0]
        print(f"{name}: tuned R² {tuned['r2_zero_pct']:.2f}% (fixed {fixed['r2_zero_pct']:.2f}%); "
              f"most chosen {dict(top)} in {n} of {len(chosen)} refits", flush=True)
        for date, c in zip(dates, chosen):
            params.append(dict(model=name, date=f"{date:%Y-%m-%d}", **{k: c[k] for k in sorted(c)}))
    with (OUT / "tuned-forecast-metrics.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    keys = sorted({k for p in params for k in p})
    with (OUT / "tuned-hyperparameters.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["model", "date"] + [k for k in keys if k not in ("model", "date")],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(params)
    print("Wrote tuned-forecast-metrics.csv and tuned-hyperparameters.csv; no position, return or registry line.")


if __name__ == "__main__":
    main()
