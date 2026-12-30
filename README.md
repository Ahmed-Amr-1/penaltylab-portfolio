# PenaltyLab

Ahmed Amr · MATH 105 team project · Python, statistics, and an interactive browser demo

PenaltyLab studies whether penalty outcomes differed by shot direction in men's World Cup shootouts from 1982 to 2022. It compares Wilson intervals and a chi-square test with a within-match permutation check. The browser demo also compares a binomial model with 10,000 simulated sets of five kicks.

## My part in the presentation

I explained how we evaluated the two predictors by holding out one complete shootout at a time, then comparing their probability forecasts with the Brier score. This kept kicks from the same match together during evaluation.

## See the study

Open [PenaltyLab.html](PenaltyLab.html) locally in a browser. It runs offline using published summary statistics. The analysis covered 320 kicks with 222 goals. The Pearson test returned p = 0.372. The sample provides limited evidence of a difference in conversion rates by direction.

## Reproduce the analysis

1. Download the original `WorldCupShootouts.csv` from the revision linked in [Data sources](data/SOURCES.md).
2. Place it at `data/WorldCupShootouts.csv`.
3. Run the analysis and historical-data checks with Python 3.8 or later.

```text
python analysis.py
python -m unittest -v test_analysis
```

The public portfolio includes the team's analysis code and aggregate dashboard. The optional notebook has its saved outputs cleared. The versioned snapshot contains no raw CSV or per-kick outputs.
