# Two-minute defence script

Four slides, about thirty seconds each: 249 spoken words, roughly 1.8 minutes at 140 words per minute. Backup slides for questions: presentation-backup.pptx.

## Slide 1 — Do machine-learning trend signals survive strict validation?

A trend rule on seven ETFs beats equal-weight holding, Sharpe 0.50 against 0.41, but it beats only 81.70 percent of shifted-timing placebos, so its edge may be luck. I asked whether machine learning can make that monthly entry decision reliably better after costs. The short answer is no.

(48 words)

## Slide 2 — ML replaces only the entry decision

I kept the funds, the monthly schedule and the one-seventh allocation, and replaced only the decision to hold. Elastic Net, Random Forest and Gradient Boosting forecast next-month excess returns from eight lagged price features on a rolling sixty-month window. Every strategy then faces seven gates: hygiene, economic edge, significance, multiple testing, stability, robustness and a sealed 2023 to 2025 holdout.

(60 words)

## Slide 3 — No ML strategy survives; the tree models lose to the rule

All three ML strategies fail. Their Sharpe ratios are 0.30, 0.08 and 0.09, with negative alphas. Costs are not the reason: the gross Sharpe ratios are already too low. Against the rule on the same 2011 to 2022 window, the two tree models lose about 2.7 points of alpha a year, with t near minus 2.2. Forecasts are worse than predicting zero for every return model. Elastic Net mostly collapses to one average forecast.

(74 words)

## Slide 4 — Best follow-up still fails: do not deploy

My best follow-up weights trend positions by inverse volatility. Its Sharpe is 0.61 and its alpha 2.16 percent, but it beats only 89.80 percent of placebos and its deflated Sharpe is 0.27, far below 0.90, so it is not a near-pass. This follow-up is exploratory: earlier holdouts were already seen. The lesson: a good backtest is not a validated strategy. I would not deploy any of them.

(67 words)
