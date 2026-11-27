# Advertising and conversion in Criteo’s public experiment data

**Decision question.** Does the observed conversion difference justify increasing the advertising budget? The initial SQL analysis used 100,000 users. This case checks the estimate against the full public release and examines what it can support.

| Population | Assigned group | Users | Conversions | Conversion rate |
|---|---|---:|---:|---:|
| Full release | Control | 2,096,937 | 4,063 | 0.1938% |
| Full release | Treatment | 11,882,655 | 36,711 | 0.3089% |
| 100k sample | Control | 14,994 | 34 | 0.2268% |
| 100k sample | Treatment | 85,006 | 225 | 0.2647% |

![Conversion difference and uncertainty by population](conversion-gap.png)

## Findings

- **Full release.** The treatment group recorded 11.52 more conversions per 10,000 assigned users. The absolute difference was +0.1152 percentage points (95% interval +0.1084 to +0.1219). Relative to the control rate, this was +59.4%.
- **100k sample.** The treatment group recorded 3.79 more conversions per 10,000 assigned users. The absolute difference was +0.0379 percentage points (95% interval -0.0576 to +0.1122). Relative to the control rate, this was +16.7%.

The sample interval spans zero. The full release gives a more precise positive difference. The sample is drawn from the same release, so these are nested analyses.

## Budget decision

Keep the budget decision open. Criteo pooled several randomized tests and used nonuniform privacy sampling before publication. The observed gap therefore describes the released records. Recovering the original campaign effect requires the original experiment counts or suitable selection weights. A profitability decision also needs advertising spend and contribution margin per incremental conversion.

## Measurement

One record represents one user. Treatment means assignment to advertising eligibility. All assigned users enter the denominator, including eligible users who received no impression. The outcome is the binary conversion flag. SQL calculates conversions divided by assigned users. Python subtracts the control rate from the treatment rate and divides that difference by the control rate to calculate the relative difference.

The 95% intervals use the Newcombe method with independent Wilson score intervals for the two proportions. They describe precision under an independent-user binomial model. They do not account for campaign clustering or privacy selection.

## Reproduce

Use Python 3.11+ in the repository directory. The first run needs only the four published group totals in this repository. It regenerates the results table and figure.

```sh
python -m pip install -r requirements.txt
python analyze.py
```

To rebuild the counts from individual rows, download the compressed v2.1 file and run the command below. The script reads the CSV in chunks, validates both indicators and the row count, draws 100,000 row positions without replacement using seed 42, and executes conversion.sql on those sampled users in SQLite.

[Download the pinned Criteo v2.1 CSV](https://huggingface.co/datasets/criteo/criteo-uplift/resolve/2424920019e49d52d72c13ac1143ec5d53af276b/criteo-research-uplift-v2.1.csv.gz?download=true)

```sh
python analyze.py --source criteo-research-uplift-v2.1.csv.gz
```

## Source and credits

Eustache Diemert, Artem Betlei, Christophe Renaudin and Massih-Reza Amini. *A Large Scale Benchmark for Uplift Modeling*. AdKDD, 2018. The data and the derived tables and chart are shared under CC BY-NC-SA 4.0. This independent portfolio analysis was developed with AI assistance.

[Criteo dataset documentation](https://ailab.criteo.com/criteo-uplift-prediction-dataset/) · [License](https://creativecommons.org/licenses/by-nc-sa/4.0/)
