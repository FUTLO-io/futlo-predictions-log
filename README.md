# FUTLO predictions log

Public, verifiable track record of FUTLO’s pre-match football forecasts.

[FUTLO](https://futlo.io) publishes 1X2 probabilities and other match analytics for football fans. This repository is the open log of those forecasts: finished matches, the probabilities stored before kickoff, the final score, and a short script so anyone can reproduce the scores below.

## Why this exists

In sports modelling, an open forecast history is the straightforward way to earn trust. The files here can be downloaded and checked locally. Every row includes a `predicted_at_utc` timestamp that is strictly earlier than kickoff. Rows written after kickoff are not published.

## Methodology

The forecasts come from a hybrid statistical model, described here only at a high level:

- Elo-type team ratings
- An attack/defence goal-rate model that produces 1X2 probabilities
- Pre-match adjustments for player availability and related squad information

Exact weights, features, and formula parameters are not disclosed. The probabilities in this log are the ones displayed on [futlo.io](https://futlo.io). They are fixed at the last model write before kickoff; `predicted_at_utc` records that write.

## How to read the scores

Lower is better for Brier score and log-loss. Accuracy is the share of matches where the highest of `p_home`, `p_draw`, `p_away` matches the full-time result (`H` / `D` / `A`). Ties in the argmax are broken in the order home, draw, away.

**Brier score** (multiclass 1X2) is the mean squared error over the three outcomes:

    Brier = (1/N) Σ_i Σ_k (p_ik − y_ik)²

where k is home, draw, or away, and y_ik is 1 if match i ended in outcome k, otherwise 0. A constant 1/3 forecast scores 2/3 ≈ 0.6667.

**Log-loss** (cross-entropy) is

    Log-loss = −(1/N) Σ_i log(clip(p_i, actual, 1e-15))

A constant 1/3 forecast scores ln 3 ≈ 1.0986.

**Calibration** asks whether a predicted probability of, say, 40% comes true about 40% of the time. The script pools all three outcome probabilities into bins of width 0.1 and compares the mean prediction in each bin with the observed frequency.

The optional **bookmaker baseline** uses de-vigged implied probabilities from Bet365 *closing* 1X2 odds: take \(1/\mathrm{odds}\) for home, draw, and away, then divide by their sum so the three values add to 1. This baseline is computed only on matches that have a closing snapshot.

## Verify locally

Python 3 is enough; `evaluate.py` uses only the standard library.

```bash
python evaluate.py data/predictions_2026-11.csv data/predictions_2026-12.csv
```

You can pass one file or several. The command above scores the first public window (see below).

## Results

First public window: finished matches with a kickoff from **5 November to 4 December 2026, Europe/Kiev**, and a pre-match forecast stored before kickoff. **271** matches (232 in November, 39 on 1–4 December). 26 competitions.

Live pre-match history is regular only from **26 November 2026**. Two earlier matches (8 and 21 November) are included; there is no complete November archive before that date.

| Metric | Model | Uniform (1/3) | Bookmaker (de-vigged closing)* |
| --- | ---: | ---: | ---: |
| Accuracy | 0.5277 | 0.3333 | 0.5806 |
| Brier score | 0.5958 | 0.6667 | 0.5491 |
| Log-loss | 0.9988 | 1.0986 | 0.9263 |

\*Bet365 closing 1X2 odds are available for **62** of the 271 matches. On that subset the model scores accuracy **0.5484**, Brier **0.5534**, and log-loss **0.9344**. The bookmaker line is slightly better on this small sample. The model beats the uniform baseline on the full 271-match set.

Calibration of the model (all 1X2 outcome probabilities, 271 matches):

| Bin | Mean predicted | Observed frequency | n |
| --- | ---: | ---: | ---: |
| 0.0–0.1 | 0.0685 | 0.0938 | 32 |
| 0.1–0.2 | 0.1579 | 0.1684 | 95 |
| 0.2–0.3 | 0.2490 | 0.2500 | 340 |
| 0.3–0.4 | 0.3453 | 0.3269 | 104 |
| 0.4–0.5 | 0.4512 | 0.4679 | 109 |
| 0.5–0.6 | 0.5480 | 0.5588 | 68 |
| 0.6–0.7 | 0.6411 | 0.6333 | 30 |
| 0.7–0.8 | 0.7443 | 0.6316 | 19 |
| 0.8–0.9 | 0.8341 | 0.8000 | 15 |
| 0.9–1.0 | 0.9099 | 1.0000 | 1 |

Mid-range bins are close to the diagonal. The 0.7–0.8 bin is a little optimistic (mean predicted 0.74, observed 0.63) on only 19 observations. This is an early window, not a long-run proof of an edge over the closing line.

Output of `python evaluate.py data/predictions_2026-11.csv data/predictions_2026-12.csv`:

```
Matches:  271

                         Model   Uniform  Bookmaker*
Accuracy                 0.5277  0.3333  0.5806
Brier score              0.5958  0.6667  0.5491
Log-loss                 0.9988  1.0986  0.9263
```

## Data dictionary

See [data/README.md](data/README.md) for column definitions. In short: one row per finished match, site-facing 1X2 probabilities (`p_home`, `p_draw`, `p_away`, summing to 1), `predicted_at_utc`, full-time score and result, `model_version`, and Bet365 closing odds when a clean closing snapshot exists.

## Coverage notes

In the requested window, 766 finished matches had a recorded score. 22 had no forecast row. **473** forecasts were written only after kickoff and are **excluded** from this log. The remaining **271** have `predicted_at_utc` strictly before kickoff.

The timestamp is the last pre-kickoff write of the forecast (the stored probabilities are not updated after kickoff in this set). There is no separate first-created timestamp in the export.

Closing odds are included only for true closing snapshots, not for earlier mid-cycle prices, so most November rows have empty odds columns. All 39 December rows in this window have Bet365 closing odds.

Almost every row uses model version `futlo_elolambda_ad_local_v3`. Two early rows carry a legacy version label.

## Update cadence

The log is updated **monthly**. New finished matches with a valid pre-kickoff timestamp are added as `data/predictions_YYYY-MM.csv` and the matching JSON file.

## License

- Code (`evaluate.py` and this documentation’s accompanying scripts): [MIT](LICENSE-MIT)
- Data in `data/`: [CC BY 4.0](LICENSE-CC-BY-4.0)

## Disclaimer

This repository is for transparency and research. It is not betting advice, and it is not an offer to bet. Football outcomes are uncertain. If you choose to bet, you must be of legal age (18+ where applicable) and only risk what you can afford to lose. Past scores do not guarantee future results.
