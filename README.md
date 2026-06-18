# Web Parser Learned Router

This project tests whether a learned router can improve the quality/speed trade-off for web content extraction.

The earlier parser benchmarks showed a familiar trade-off: `trafilatura` produced the strongest extraction quality, while lighter parsers such as `jusText`, `readability`, and `trafilatura_fast` were faster but less reliable. This experiment asks whether a router can choose the right parser per page instead of using one parser everywhere.

The experiment uses the same **WCXB** benchmark as the earlier web parser runs:

```text
murrough-foley/web-content-extraction-benchmark
```

The pipeline is:

```text
prior parser outputs -> page/parser score table -> oracle labels -> HTML features -> learned routers -> real routed confirmation
```

## What The Experiment Does

### 1. Reuses Prior Parser Runs

This project does not rerun the full parser benchmark to create its training data. It reuses stored outputs from the earlier experiments:

| source | reused parsers |
| --- | --- |
| `../web_parser` | `readability`, `justext` |
| `../web_parser_plus` | `trafilatura_fast` |

Those outputs are converted into one candidate score row per page/parser:

```text
data/outputs/candidate_scores.parquet
```

Each row includes the parser's page-level F1, precision, recall, latency, compression ratio, and error/empty-output flags.

### 2. Builds Oracle Router Labels

The experiment creates two label policies:

- `best_f1`: choose the parser with the highest page-level F1.
- `fastest_acceptable`: choose the fastest parser whose page-level F1 is within `0.03` of the best parser on that page.

The oracle routers are not deployable because they use ground-truth outcomes. They are included to show the upper bound: if a router always knew the right parser, how much quality and latency could be gained?

### 3. Extracts Cheap Page Features

The learned routers only see raw HTML and URL-derived features available before extraction. They do not use WCXB `page_type`, ground truth, parser outputs, or oracle labels at runtime.

The default feature set is `cheap`. It uses regex/string counts instead of a full HTML parse, including:

- HTML size and visible-text shape.
- Tag, link, image, table, list, and form counts.
- URL/domain shape.
- Basic page-chrome signals.
- Text density and repetition-style signals.

A slower `full` feature set is available for comparison. It uses the BeautifulSoup-based feature extractor.

### 4. Evaluates Router Families

The offline router evaluation compares:

| router | role |
| --- | --- |
| `oracle` | non-deployable upper bound |
| `logreg` | fast linear learned router |
| `hgb` | default HistGradientBoosting baseline |
| `hgb_tuned` | regularized HGB selected on a dev-validation slice |
| `lgbm_tuned` | LightGBM selected on a dev-validation slice |

The learned routers train on the dev split and evaluate on the held-out test split.

### Router Types

The learned routers cover a small range of model complexity:

| router | what it does | why include it |
| --- | --- | --- |
| `logreg` | Multinomial logistic regression over the cheap feature vector. It learns a linear boundary between parser choices. | A fast, simple baseline. If routing only needs broad signals, this should be hard to beat on overhead. |
| `hgb` | Scikit-learn `HistGradientBoostingClassifier` with default settings. It learns non-linear feature interactions through boosted decision trees. | An untuned non-linear baseline. It answers whether boosted trees help before adding tuning complexity. |
| `hgb_tuned` | The same HGB model family, but with regularized hyperparameters selected on a held-out slice of the dev split. | Tests whether the default HGB result was overfitting and whether a more conservative tree model generalizes better. |
| `lgbm_tuned` | LightGBM gradient-boosted trees, also selected on a held-out dev-validation slice. | A common fast gradient-boosting implementation for tabular data, included to check whether a different tree booster improves the router. |

The default HGB model remained in the experiment because it was the first non-linear learned-router baseline and ended up producing the strongest held-out F1. The tuned variants test whether that result improves with explicit regularization and model selection.

### 5. Confirms The Finalist As A Real Parser

Offline routing is useful, but it can undercount runtime overhead because parser outputs and latencies are already available.

The final check therefore runs the HGB finalist end to end:

```text
feature extraction -> HGB prediction -> selected parser execution
```

HGB is trained once on the dev split before timing starts. Training time is excluded from the parser latency measurement.

## Results

The offline router evaluation used the full 2,008-page corpus:

```text
dev pages: 1497
test pages: 511
total pages: 2008
```

On the held-out test split, the best offline learned router was HGB with the `best_f1` label policy:

| router | label policy | test F1 | median ms |
| --- | --- | ---: | ---: |
| Oracle | `best_f1` | 0.8855 | 17.50 |
| Oracle | `fastest_acceptable` | 0.8827 | 16.41 |
| HGB | `best_f1` | 0.8244 | 17.72 |
| HGB tuned | `fastest_acceptable` | 0.8013 | 15.97 |
| Logistic regression | `best_f1` | 0.8005 | 20.78 |
| LightGBM tuned | `best_f1` | 0.8144 | 20.88 |

The oracle results show that parser choice matters: there is a large theoretical upside if the router can choose well. The learned routers captured part of that signal, with HGB performing best among the tested models.

### Real Routed Confirmation

The decisive benchmark was the 10-run real routed confirmation on the 511-page test split:

| parser | test F1 | median ms | p95 ms | empty output rate |
| --- | ---: | ---: | ---: | ---: |
| `hgb_best_f1_real_routed` | 0.8244 | 32.80 | 97.37 | 0.98% |
| `trafilatura` | 0.8164 | 32.11 | 112.59 | 0.59% |
| `trafilatura_fast` | 0.7986 | 23.39 | 90.05 | 0.59% |

The HGB router improved over `trafilatura` by `+0.0079` F1, but it was not faster on median latency. It was much stronger than `trafilatura_fast` on F1, but also much slower.

The F1 gap between HGB and `trafilatura` is small. This experiment did not run a paired significance test or bootstrap confidence intervals, so the result should be read as a slight observed improvement rather than a statistically established quality win.

The final HGB routing mix on the test split was:

| selected parser | pages | percent |
| --- | ---: | ---: |
| `justext` | 60 | 11.7% |
| `readability` | 118 | 23.1% |
| `trafilatura_fast` | 333 | 65.2% |

Feature extraction and model prediction were enough to erase the speed advantage estimated by offline routing.

## Learning Points

- Learned routing can improve extraction quality slightly. The HGB finalist beat the `trafilatura` baseline on held-out F1.

- The quality gap was small. Without a paired significance test, the safer interpretation is that learned routing was competitive with `trafilatura`, not clearly superior.

- Offline router simulations are optimistic. They are useful for model selection and upper bounds, but the real parser must include feature extraction, prediction, and orchestration overhead.

- The oracle gap is meaningful. There is still evidence that page-level parser choice can help, but the router needs to be almost free or share work with the extractor.

- LightGBM did not improve the result in this setup. The tuned LightGBM router did not beat HGB on the held-out test split.

- The next speed experiment should avoid a separate learned routing pass. A better direction is a cheap-gated extractor where the fast DOM pass both extracts easy pages and produces confidence signals.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Or use the Makefile:

```bash
make setup
```

## Run The Experiment

Build the candidate score table from prior parser outputs:

```bash
make build
```

Run the offline router evaluation:

```bash
make run
```

The default run is equivalent to:

```bash
python scripts/02_run_routers.py --feature-set cheap
```

Run with the slower BeautifulSoup-based feature set:

```bash
make run FEATURE_SET=full
```

Run the real routed confirmation benchmark:

```bash
python scripts/03_confirm_real_routed.py --num-runs 10
```

Generated reports:

- [Offline router results](reports/router_results.md)
- [Offline router predictions](reports/router_predictions.csv)
- [Routing distribution](reports/routing_distribution.csv)
- [Feature importance](reports/feature_importance.csv)
- [HGB tuning summary](reports/hgb_tuning.csv)
- [LightGBM results](reports/lightgbm/router_results.md)
- [Real routed confirmation](reports/confirmation_real_routed/results.md)
