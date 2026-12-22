# Reading the output

What each number means, and how to explain it without overclaiming. All fields live
in `data/predictions.csv`; `simulate` only prints s0, q10–q90, q50 and four
probabilities.

## Columns

| Column | Meaning |
|---|---|
| `asof` | Last bar used (`s0` date), not the run date |
| `horizon_days` | Horizon in **trading** days (`SF_HORIZON_DAYS`, 5 = one week) |
| `s0` | Last close — the reference for every return below |
| `sigma_daily` | EWMA daily vol (λ=0.94) for `gbm_t_ewma`; ×√252 to annualize |
| `mu_daily` | Arithmetic daily drift = `sentiment × MAX_SENTIMENT_DRIFT`, capped at ±0.0005 |
| `q05…q95` | Quantiles of the **terminal** price at the horizon |
| `prob_up` | P(terminal > s0) |
| `prob_gain_5pct` / `prob_drop_5pct` | P(terminal return > +5% / < −5%) |
| `prob_touch_drop_10pct` | P(the path dips below 0.90×s0 **at any point**), not a terminal condition |
| `expected_return` | Mean terminal return; noisy under t-5 tails, not a signal |
| `var95_return` | 5th percentile of terminal return — a loss threshold, not a forecast loss |
| `method` | `gbm_t_ewma` = EWMA vol + Student-t(5) shocks; `_ctrl` suffix = sentiment forced to 0 |

## Reading it

- The printed "Rango 80%" is `q10`–`q90`. Quote quantiles as a dispersion band
  ("8 de cada 10 simulaciones acaban entre X e Y"), never as a channel the price
  is expected to follow.
- `P(sube)` near 50% with symmetric ±5% probabilities is the model working as
  intended: the sentiment drift is capped so small that it cannot tilt the sign.
- `var95_return` coincides with `q05` by construction. Do not present it as an
  expected loss, and do not confuse it with `prob_touch_drop_10pct`, which is
  path-dependent and therefore typically much smaller.
- `expected_return` can differ from `horizon × mu_daily` by more than the drift
  itself: with 10k paths and t-5 tails the MC error on the mean is order
  0.04%/√n. If the user reads it as a sign of direction, correct that.
- Volatility regime check when a range looks too tight or too wide: compare
  `sigma_daily`×√252 against 20d and 252d realized vol computed from
  `data/history/<TICKER>.csv`. A calm 20d regime legitimately narrows the band.
- Event risk: with horizon 5 the window usually stops before the next earnings
  date. The model has no jump term, so say plainly that earnings are outside the
  range instead of implying the range prices them.
- The `_ctrl` row (sentiment = 0) exists for `score`/`backtest` to decide whether
  the news scoring adds anything; mention it when explaining the audit trail.

## Tone

Explain what the distribution says and where it is blind. Never a price target,
never advice, and do not soften the caveats — the user reads the numbers closely
and asks follow-ups about the method.
