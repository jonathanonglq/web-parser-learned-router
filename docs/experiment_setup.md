# Experiment Setup

The experiment separates parser extraction from router evaluation.

1. Reuse prior parser outputs from `web_parser` and `web_parser_plus`.
2. Convert those outputs into one candidate score row per page/parser.
3. Build two oracle label policies: `best_f1` and `fastest_acceptable`.
4. Extract cheap HTML features from the raw page. The default `cheap` feature set uses regex/string counts; `full` keeps the BeautifulSoup-based version for comparison.
5. Train Logistic Regression and default HistGradientBoosting routers on dev.
6. Tune a regularized HistGradientBoosting router on a held-out dev-validation slice.
7. Evaluate oracle and learned routers on test.
8. Confirm the HGB finalist as a real routed parser on the held-out test split.

Prior parser results are used as inputs and targets for offline routing, not repeated as new experiment variants.

## Final Interpretation

The offline router evaluation uses the full 2,008-page corpus split into 1,497 dev pages and 511 test pages. It is useful for comparing routing policies and estimating the upper bound, especially with the oracle routers.

The decisive deployment check is `reports/confirmation_real_routed/`. It trains HGB once on dev, excludes training time, then runs 10 timed passes over the 511-page held-out test split:

| parser | test F1 | median ms | p95 ms |
| --- | ---: | ---: | ---: |
| `hgb_best_f1_real_routed` | 0.8244 | 32.80 | 97.37 |
| `trafilatura` | 0.8164 | 32.11 | 112.59 |
| `trafilatura_fast` | 0.7986 | 23.39 | 90.05 |

This closes the experiment as a mixed result: the learned router found a slightly higher-F1 parser mix, but real runtime overhead removed the speed advantage seen in offline simulation.

The main lesson is that a separate learned routing pass is too expensive for this latency target. A follow-up should collapse feature extraction and extraction into the same cheap DOM pass, instead of computing features and then invoking another parser.
