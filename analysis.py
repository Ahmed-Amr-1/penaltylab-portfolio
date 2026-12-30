"""MATH 105 • Rebuild the penalty study and its offline dashboard.
Python 3.8+ standard library. See README.md for data provenance.
"""
import csv
import json
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "WorldCupShootouts.csv"
OUT = ROOT / "results"
DIRS = "LCR"
RUNS = 10000
SEED = 105


def read_kicks(correct=True):
    """One row per kick actually taken. Keep all misses, including off target."""
    kicks, seen = [], set()
    with RAW.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if not row["Goal"] and not row["Zone"]:
                continue  # unplayed slot at the end of a decided shootout
            game, order = int(row["Game_id"]), int(row["Penalty_Number"])
            zone, keeper = int(row["Zone"]), row["Keeper"].strip().upper()
            goal, target = int(row["Goal"]), int(row["OnTarget"])
            if (game, order) in seen or zone not in range(1, 10):
                raise ValueError("Duplicate kick or invalid zone in %s" % row)
            if keeper not in list(DIRS) or not 0 <= goal <= target <= 1:
                raise ValueError("Invalid keeper or outcome in %s" % row)
            seen.add((game, order))
            # England's third kick in the 1990 semi-final. See data/SOURCES.md.
            if correct and (game, order, row["Team"]) == (8, 5, "ENG"):
                goal = 1
            kicks.append(dict(game=game, order=order, team=row["Team"], zone=zone,
                              direction=DIRS[(zone-1) % 3], keeper=keeper,
                              on_target=target, goal=goal))
    return kicks


def record(kicks):
    """Goal rate and 95% Wilson interval for a non-empty group of kicks."""
    n = len(kicks)
    goals = sum(k["goal"] for k in kicks)
    saves = sum(k["on_target"] - k["goal"] for k in kicks)
    p = goals / n
    z = 1.959963984540054
    center = (p + z*z/(2*n)) / (1 + z*z/n)
    radius = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return dict(n=n, goals=goals, saves=saves, off=n-goals-saves, rate=p,
                lo=max(0, center-radius), hi=min(1, center+radius))


def by_direction(kicks):
    return {d: record([k for k in kicks if k["direction"] == d]) for d in DIRS}


def pearson(groups):
    """3 x 2 test. For exactly df=2, chi-square survival equals exp(-x/2)."""
    n = sum(g["n"] for g in groups.values())
    p = sum(g["goals"] for g in groups.values()) / n
    expected, observed = [], []
    for d in DIRS:
        g = groups[d]
        expected.append([g["n"]*p, g["n"]*(1-p)])
        observed.append([g["goals"], g["n"]-g["goals"]])
    chi = sum((o-e)**2/e for obs, exp in zip(observed, expected)
              for o, e in zip(obs, exp))
    return dict(observed=observed, expected=expected, chi=chi, df=2,
                p=math.exp(-chi/2), v=math.sqrt(chi/n))


def within_game_check(kicks, test):
    """Shuffle outcomes within each shootout, preserving game and direction totals.
    This sensitivity analysis assumes exchangeable outcomes within a shootout.
    """
    rng = random.Random(SEED)
    blocks = defaultdict(list)
    for k in kicks:
        blocks[k["game"]].append(k)
    games = [([DIRS.index(row["direction"]) for row in block],
              [row["goal"] for row in block]) for block in blocks.values()]
    larger = 0
    for _ in range(RUNS):
        goals = [0, 0, 0]
        for directions, outcomes in games:
            rng.shuffle(outcomes)
            for j, y in zip(directions, outcomes):
                goals[j] += y
        # The failure residual is the negative of the goal residual.
        stat = sum((g-a)**2 * (1/a + 1/b) for g, (a, b) in zip(goals, test["expected"]))
        larger += stat >= test["chi"] - 1e-10
    return (1 + larger) / (1 + RUNS)


def cross_validate(kicks):
    """Predict each held-out match from all OTHER matches only. Lower Brier is better."""
    baseline = direction = 0
    for game in sorted({k["game"] for k in kicks}):
        train = [k for k in kicks if k["game"] != game]
        p = record(train)["rate"]
        groups = by_direction(train)
        for k in kicks:
            if k["game"] == game:
                baseline += (k["goal"] - p)**2
                direction += (k["goal"] - groups[k["direction"]]["rate"])**2
    return dict(baseline=baseline/len(kicks), direction=direction/len(kicks))


def simulate(p, seed=SEED):
    """Fixed sets of five attempts. Also simulate RUNS independent individual kicks."""
    rng = random.Random(seed)
    goals = sum(rng.random() < p for _ in range(RUNS))
    counts = [0]*6
    for _ in range(RUNS):
        score = sum(rng.random() < p for _ in range(5))
        counts[score] += 1
    pmf = [math.comb(5, x) * p**x * (1-p)**(5-x) for x in range(6)]
    return dict(goals=goals, counts=counts, pmf=pmf, four_plus=sum(pmf[4:]),
                expected=5*p, seed=seed)


def analyze(kicks):
    overall = record(kicks)
    groups = by_direction(kicks)
    test = pearson(groups)
    test["permutation_p"] = within_game_check(kicks, test)
    test["uncorrected_p"] = pearson(by_direction(read_kicks(correct=False)))["p"]
    match = {label: record([k for k in kicks if (k["keeper"] == k["direction"]) == same])
             for label, same in [("same", True), ("different", False)]}
    # Bayes' rule: probability that the directions matched, given a non-goal.
    same = match["same"]
    bayes = (1-same["rate"]) * (same["n"]/overall["n"]) / (1-overall["rate"])
    combos = {d+h: record([k for k in kicks if k["direction"] == d and k["keeper"] == h])
              for d in DIRS for h in DIRS}
    zones = [record([k for k in kicks if k["zone"] == z]) for z in range(1, 10)]
    simulations = {d: simulate(groups[d]["rate"], SEED+i) for i, d in enumerate(DIRS)}
    simulations["all"] = simulate(overall["rate"], SEED+3)
    return dict(overall=overall, groups=groups, test=test, match=match, bayes=bayes,
                combos=combos, zones=zones, simulation=simulations, runs=RUNS,
                games=len({k["game"] for k in kicks}), brier=cross_validate(kicks))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as dest:
        writer = csv.DictWriter(dest, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    kicks = read_kicks()
    data = analyze(kicks)
    OUT.mkdir(exist_ok=True)
    write_csv(OUT / "clean_kicks.csv", kicks)
    write_csv(OUT / "direction_summary.csv",
              [dict(direction=d, **v) for d, v in data["groups"].items()])
    write_csv(OUT / "five_kicks.csv",
              [dict(direction=d, goals=x, binomial=s["pmf"][x], simulation=s["counts"][x]/RUNS)
               for d, s in data["simulation"].items() for x in range(6)])
    (OUT / "statistics.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    print("GROUP 14 | MEN'S WORLD CUP SHOOTOUTS 1982-2022")
    print("Direction      Goals / kicks       Rate       Wilson 95% CI")
    for label in ["Left", "Center", "Right", "All"]:
        g = data["groups"].get(label[0], data["overall"])
        print(f"{label:<12} {g['goals']:>6} / {g['n']:<7}   {g['rate']:>6.1%}       "
              f"{g['lo']:.1%} - {g['hi']:.1%}")
    t = data["test"]
    print(f"Chi-square(2) = {t['chi']:.4f}, p = {t['p']:.4f}, V = {t['v']:.4f}")
    print(f"Within-match permutation p = {t['permutation_p']:.4f}")
    print(f"P(same direction given failure) = {data['bayes']:.1%}")
    s = data["simulation"]["all"]
    print(f"Individual goals: {s['goals']} in {RUNS} simulated kicks")
    print(f"At least 4 of 5: exact {s['four_plus']:.2%}, simulated {sum(s['counts'][4:])/RUNS:.2%}")
    print("Brier scores:", {k: round(v, 4) for k, v in data["brier"].items()})
    template = (ROOT / "dashboard.template.html").read_text(encoding="utf-8")
    html = template.replace("__STUDY_DATA__", json.dumps(data).replace("<", "\\u003c"))
    (ROOT / "PenaltyLab.html").write_text(html, encoding="utf-8")
    print("Open PenaltyLab.html in your browser.")


if __name__ == "__main__":
    main()
