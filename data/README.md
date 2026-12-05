# Data

Finished-match 1X2 forecasts published by FUTLO, with the probabilities that were stored **before kickoff**.

Files are named `predictions_YYYY-MM.csv` and `predictions_YYYY-MM.json` (identical rows). Month is the kickoff month in Europe/Kiev.

## Columns

| Column | Description |
| --- | --- |
| `match_id` | Public match identifier used on [futlo.io](https://futlo.io) |
| `date_utc` | Kickoff time, UTC, ISO 8601 (`YYYY-MM-DDTHH:MM:SSZ`) |
| `league` | Competition name |
| `country` | Country of the competition (`International` for UEFA club competitions) |
| `home_team` | Home team name |
| `away_team` | Away team name |
| `p_home` | Model probability of a home win, 4 decimal places |
| `p_draw` | Model probability of a draw, 4 decimal places |
| `p_away` | Model probability of an away win, 4 decimal places |
| `predicted_at_utc` | Timestamp of the last pre-kickoff model write, UTC |
| `home_goals` | Full-time home goals |
| `away_goals` | Full-time away goals |
| `result` | Full-time 1X2 result: `H`, `D`, or `A` |
| `model_version` | Model version label at the time of the forecast |
| `odds_home` | Bet365 closing home-win decimal odds, if a closing snapshot exists |
| `odds_draw` | Bet365 closing draw decimal odds, if a closing snapshot exists |
| `odds_away` | Bet365 closing away-win decimal odds, if a closing snapshot exists |
| `source` | Odds source (`Bet365`) when closing odds are present; otherwise empty |

`p_home`, `p_draw`, and `p_away` sum to 1. They are the probabilities shown on the site (renormalized to four decimals).

Odds columns are filled only when a **closing** Bet365 1X2 snapshot was captured before kickoff (typically within one hour of kickoff). Earlier snapshots are not treated as closing prices and are left blank.

## Current files

The first public window is kickoffs from 5 November to 4 December 2026, Europe/Kiev. Live pre-match history is sparse before 26 November 2026 (two earlier matches on 8 and 21 November are included). See the repository README for counts, exclusions, and how to score the files.
