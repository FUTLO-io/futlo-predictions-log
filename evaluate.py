#!/usr/bin/env python3
"""Score FUTLO 1X2 forecasts from a public CSV export. Standard library only."""

import argparse
import csv
import math
import sys

EPS = 1e-15
OUTCOMES = ("H", "D", "A")
PCOL = {"H": "p_home", "D": "p_draw", "A": "p_away"}
OCOL = {"H": "odds_home", "D": "odds_draw", "A": "odds_away"}


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def model_probs(row):
    return {k: float(row[PCOL[k]]) for k in OUTCOMES}


def book_probs(row):
    """De-vigged implied probabilities from closing 1X2 odds, or None if missing."""
    try:
        inv = {k: 1.0 / float(row[OCOL[k]]) for k in OUTCOMES}
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    total = sum(inv.values())
    if total <= 0:
        return None
    return {k: inv[k] / total for k in OUTCOMES}


def score(rows, probs_fn):
    n = hits = brier = logloss = 0
    used = []
    for row in rows:
        p = probs_fn(row)
        if p is None:
            continue
        y = row["result"]
        pick = max(OUTCOMES, key=lambda k: p[k])
        hits += int(pick == y)
        brier += sum((p[k] - (1.0 if k == y else 0.0)) ** 2 for k in OUTCOMES)
        logloss += -math.log(min(1.0, max(EPS, p[y])))
        used.append(row)
        n += 1
    if n == 0:
        return None
    return n, hits / n, brier / n, logloss / n


def calibration(rows):
    """Pool all three outcome probabilities into 0.1-wide bins."""
    bins = [[] for _ in range(10)]
    for row in rows:
        p = model_probs(row)
        for k in OUTCOMES:
            idx = min(9, int(p[k] * 10))
            bins[idx].append((p[k], 1.0 if row["result"] == k else 0.0))
    return bins


def fmt(x):
    return "   n/a" if x is None else f"{x:8.4f}"


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="+", help="prediction CSV file(s)")
    args = parser.parse_args(argv)

    rows = []
    for path in args.csv:
        part = load_csv(path)
        if not part:
            sys.exit(f"no rows in {path}")
        rows.extend(part)

    model = score(rows, model_probs)
    # Constant 1/3 probabilities: Brier and log-loss are exact; argmax is undefined,
    # so accuracy is the expected value of a random 1/3 guess (1/3).
    uniform = score(rows, lambda _r: {k: 1.0 / 3.0 for k in OUTCOMES})
    uniform = (uniform[0], 1.0 / 3.0, uniform[2], uniform[3])
    with_odds = [r for r in rows if book_probs(r) is not None]
    book = score(with_odds, book_probs)
    model_on_odds = score(with_odds, model_probs) if with_odds else None

    print(f"Files:    {', '.join(args.csv)}")
    print(f"Matches:  {model[0]}")
    print()
    print("                         Model   Uniform  Bookmaker*")
    print(f"Accuracy               {fmt(model[1])}{fmt(uniform[1])}{fmt(book[1] if book else None)}")
    print(f"Brier score            {fmt(model[2])}{fmt(uniform[2])}{fmt(book[2] if book else None)}")
    print(f"Log-loss               {fmt(model[3])}{fmt(uniform[3])}{fmt(book[3] if book else None)}")
    print()
    print("Brier    = (1/N) Σ_i Σ_k (p_ik − y_ik)^2          [lower is better]")
    print("Log-loss = −(1/N) Σ_i log(clip(p_i,actual, 1e-15)) [lower is better]")
    print("Uniform baseline (p = 1/3): Brier 0.6667, log-loss 1.0986.")
    if book:
        print(
            f"* Bookmaker: de-vigged Bet365 closing 1X2 odds on {book[0]} matches. "
            f"Model on the same subset: accuracy {model_on_odds[1]:.4f}, "
            f"Brier {model_on_odds[2]:.4f}, log-loss {model_on_odds[3]:.4f}."
        )
    else:
        print("* No closing odds in these files; bookmaker baseline skipped.")
    print()
    print("Calibration (all 1X2 outcome probabilities, 0.1-wide bins)")
    print("  bin            mean p   observed      n")
    for i, bucket in enumerate(calibration(rows)):
        lo, hi = i / 10, (i + 1) / 10
        if not bucket:
            print(f"  {lo:.1f}–{hi:.1f}            —         —      0")
            continue
        mean_p = sum(p for p, _y in bucket) / len(bucket)
        freq = sum(y for _p, y in bucket) / len(bucket)
        print(f"  {lo:.1f}–{hi:.1f}       {mean_p:8.4f}  {freq:8.4f}  {len(bucket):5d}")


if __name__ == "__main__":
    main(sys.argv[1:])
