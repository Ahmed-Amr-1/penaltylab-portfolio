# Sources and audit trail

## Football observations

1. López Landeros, P. [World Cup Penalty Shootouts](https://www.kaggle.com/datasets/pablollanderos33/world-cup-penalty-shootouts). Manually coded men's World Cup shootouts, 1982–2018, including the nine-zone diagram and the goalkeeper perspective.
2. Bizarro, L. [World Cup Penalty Shootouts (1982–2022)](https://www.kaggle.com/datasets/luigibizarro/world-cup-penalty-shootouts-1982-2022). The unmodified input WorldCupShootouts.csv comes from the author's [public repository at the recorded revision](https://github.com/LuigiBizarro/world-cup-penalty-shootouts-82-22/blob/5b9f348735bdd59512efdefc45a179e746f03c2f/world-cup-penalty-shootouts-1982-2022/WorldCupShootouts.csv). This update extends the historical series through Qatar. The Kaggle entry lists no clear reuse license. Credit the dataset in your academic work and check its terms before broader redistribution.
3. Fjelstul, J. C. [The Fjelstul World Cup Database](https://github.com/jfjelstul/worldcup), [penalty kicks](https://github.com/jfjelstul/worldcup/blob/master/data-csv/penalty_kicks.csv). The audit selects men's tournaments between 1982 and 2022 inclusive. It maps team codes and compares ordered lists of conversions within each team and match.
4. United Press International. (1990, July 4). [West Germany advances to World Cup final](https://www.upi.com/Archives/1990/07/04/West-Germany-advances-to-World-Cup-final/1822647064000/). [The FA](https://www.thefa.com/news/2015/jul/03/england-west-germany-italia-90-world-cup) also confirms the 4–3 result.

## Data preparation

- Unit of observation is one shootout kick. Keep 320 attempts from 35 matches. Exclude 34 unused rows with no zone and no result. No imputation. Two lowercase keeper entries become L.
- The key is Game_id plus Penalty_Number. Left zones are 1, 4 and 7. Center zones are 2, 5 and 8. Right zones are 3, 6 and 9. The numbers increase across each row from top to bottom. Both directions use the kicker's view. The code uses the L, C and R values present in the CSV. A non-goal with OnTarget = 1 counts as a save. A non-goal with OnTarget = 0 counts as off target.
- Game 8, fifth kick overall, third England attempt, has Goal = 0 in the input. Fjelstul match M-1990-50 identifies David Platt's kick as a goal, which UPI corroborates. The analysis changes that flag in memory without changing the raw file. The 70 team sequences all agree after correction. The check only verifies conversions. It does not independently verify placement, keeper direction or on-target coding.
- The resulting count is 222 goals, including Platt's. The original coding gives 221. Pearson p changes from 0.3545 to 0.3716. Both exceed 0.05.
- Outcome audit results appear in results/outcome_audit.csv. The 3 × 2 table uses the observed direction, even on misses. The nine-zone table is descriptive. Foot and Elimination are outside the primary question.

## Statistics and software

- Penn State. [STAT 414, Lesson 6, Bayes' Theorem](https://online.stat.psu.edu/stat414/Lesson06) and [Lesson 10, The Binomial Distribution](https://online.stat.psu.edu/stat414/Lesson10).
- Penn State. [STAT 500, Lesson 8, Chi-Square Test for Independence](https://online.stat.psu.edu/stat500/Lesson08).
- NIST/SEMATECH. [e-Handbook, Wilson score intervals, §7.2.4.1](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm).
- Scikit-learn contributors. [Brier score loss](https://scikit-learn.org/stable/modules/model_evaluation.html#brier-score-loss). We compute squared errors directly in Python.
- Python Software Foundation. [Python random module](https://docs.python.org/3/library/random.html). The offline core uses Python 3.8.6 standard library. The optional notebook uses [Matplotlib](https://matplotlib.org/) for two figures. HTML, CSS and JavaScript run the offline demonstration.
- Seeds 105, 106, 107 and 108 correspond to L, C, R and pooled simulations. Each draws 10,000 single attempts followed by 10,000 sets of five. The separate within-shootout randomization check uses seed 105 and a plus-one p-value. Exact shuffled values can vary across Python versions.
- The Brier comparison predicts each kick with all kicks from its match held out. It uses the recorded direction. This describes possible predictive information given direction. It does not estimate a player's intent, future keeper movement or a winning team.
