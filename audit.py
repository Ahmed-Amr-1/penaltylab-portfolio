"""Optional second-source audit. Accepts a local Fjelstul penalty_kicks.csv or downloads it."""
from collections import defaultdict
from csv import DictReader
from io import StringIO
from pathlib import Path
import sys
from urllib.request import urlopen

from analysis import read_kicks, write_csv, OUT

URL = "https://raw.githubusercontent.com/jfjelstul/worldcup/master/data-csv/penalty_kicks.csv"
TEAM_CODES = dict(GER="DEU", SPA="ESP", BUL="BGR", IRE="IRL", ROM="ROU", POR="PRT",
                  SWZ="CHE", NED="NLD", PAR="PRY", JAP="JPN", URU="URY", CHI="CHL",
                  CRA="CRI", GRE="GRC", CRO="HRV", DEN="DNK")


def sequences(kicks):
    by_team = defaultdict(str)
    for k in kicks:
        key = (k["game"], TEAM_CODES.get(k["team"], k["team"]))
        by_team[key] += str(k["goal"])
    return by_team


def audit(text):
    # The direction data order games by tournament then match. Fjelstul groups
    # takers by team, so we compare the team's sequence, not interleaved kicks.
    reference = defaultdict(str)
    ids = []
    for r in DictReader(StringIO(text)):
        if "Men's World Cup" not in r["tournament_name"] or not "1982" <= r["match_date"] < "2023":
            continue
        match = r["match_id"]
        if match not in ids:
            ids.append(match)
        reference[ids.index(match)+1, r["team_code"]] += r["converted"]
    original = sequences(read_kicks(False))
    cleaned = sequences(read_kicks(True))
    if reference.keys() != cleaned.keys() or len(ids) != 35:
        raise ValueError("Reference coverage or match order changed. Inspect the source.")
    report = []
    for key in sorted(reference):
        i, team = key
        report.append(dict(game=i, match_id=ids[i-1], team=team,
                           attempts=len(reference[key]), goals=reference[key].count("1"),
                           original_agrees=original[key] == reference[key],
                           corrected_agrees=cleaned[key] == reference[key]))
        if original[key] != reference[key]:
            print("Mismatch:", key, original[key], "vs", reference[key])
    if not all(r["corrected_agrees"] for r in report):
        raise ValueError("Unresolved goal outcome discrepancy")
    OUT.mkdir(exist_ok=True)
    write_csv(OUT / "outcome_audit.csv", report)
    print("All 70 corrected team sequences agree. Does not check zones or keeper direction.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
    else:
        with urlopen(URL, timeout=30) as response:
            text = response.read().decode("utf-8-sig")
    audit(text)
