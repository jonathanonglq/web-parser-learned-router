# Learned Router Results

Router latency is simulated as selected-parser median latency plus feature extraction and prediction latency.

## Router Results

| Router | Label policy | Split | F1 | Precision | Recall | Median ms | Parser ms | Feature ms | Label accuracy | Pages |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hgb | best_f1 | dev | 0.8406 | 0.8764 | 0.8504 | 23.70 | 16.80 | 5.52 | 100.00% | 1497 |
| hgb_tuned | best_f1 | dev | 0.8203 | 0.8652 | 0.8327 | 24.16 | 17.35 | 5.52 | 87.37% | 1497 |
| lgbm_tuned | best_f1 | dev | 0.7834 | 0.8466 | 0.8023 | 26.35 | 19.22 | 5.52 | 66.53% | 1497 |
| logreg | best_f1 | dev | 0.7616 | 0.8319 | 0.7836 | 27.19 | 20.10 | 5.52 | 54.84% | 1497 |
| oracle | best_f1 | dev | 0.8406 | 0.8764 | 0.8504 | 23.69 | 16.80 | 5.52 | 100.00% | 1497 |
| hgb | fastest_acceptable | dev | 0.8379 | 0.8753 | 0.8457 | 21.92 | 14.82 | 5.52 | 100.00% | 1497 |
| hgb_tuned | fastest_acceptable | dev | 0.8361 | 0.8731 | 0.8441 | 21.94 | 14.82 | 5.52 | 99.00% | 1497 |
| lgbm_tuned | fastest_acceptable | dev | 0.7941 | 0.8558 | 0.8066 | 22.39 | 15.45 | 5.52 | 74.95% | 1497 |
| logreg | fastest_acceptable | dev | 0.7502 | 0.8343 | 0.7665 | 24.28 | 17.44 | 5.52 | 50.37% | 1497 |
| oracle | fastest_acceptable | dev | 0.8379 | 0.8753 | 0.8457 | 21.92 | 14.82 | 5.52 | 100.00% | 1497 |
| hgb | best_f1 | test | 0.8244 | 0.8867 | 0.8288 | 18.44 | 14.30 | 3.46 | 62.62% | 511 |
| hgb_tuned | best_f1 | test | 0.8172 | 0.8832 | 0.8231 | 18.64 | 14.98 | 3.46 | 59.69% | 511 |
| lgbm_tuned | best_f1 | test | 0.8144 | 0.8737 | 0.8272 | 20.88 | 16.86 | 3.46 | 55.58% | 511 |
| logreg | best_f1 | test | 0.8005 | 0.8718 | 0.8120 | 21.49 | 17.39 | 3.46 | 51.66% | 511 |
| oracle | best_f1 | test | 0.8855 | 0.9142 | 0.8879 | 18.19 | 14.24 | 3.46 | 100.00% | 511 |
| hgb | fastest_acceptable | test | 0.8002 | 0.8730 | 0.8055 | 16.85 | 12.92 | 3.46 | 60.86% | 511 |
| hgb_tuned | fastest_acceptable | test | 0.8013 | 0.8749 | 0.8032 | 16.79 | 12.63 | 3.46 | 62.43% | 511 |
| lgbm_tuned | fastest_acceptable | test | 0.8018 | 0.8736 | 0.8046 | 17.63 | 13.56 | 3.46 | 57.53% | 511 |
| logreg | fastest_acceptable | test | 0.7832 | 0.8660 | 0.7906 | 18.59 | 14.32 | 3.46 | 48.34% | 511 |
| oracle | fastest_acceptable | test | 0.8827 | 0.9157 | 0.8817 | 16.96 | 12.93 | 3.46 | 100.00% | 511 |

## Routing Distribution

| Router | Label policy | Split | Parser | Pages | Percent |
|---|---|---|---|---:|---:|
| hgb | best_f1 | dev | justext | 308 | 20.6% |
| hgb | best_f1 | dev | readability | 378 | 25.3% |
| hgb | best_f1 | dev | trafilatura_fast | 811 | 54.2% |
| hgb_tuned | best_f1 | dev | justext | 228 | 15.2% |
| hgb_tuned | best_f1 | dev | readability | 300 | 20.0% |
| hgb_tuned | best_f1 | dev | trafilatura_fast | 969 | 64.7% |
| lgbm_tuned | best_f1 | dev | justext | 94 | 6.3% |
| lgbm_tuned | best_f1 | dev | readability | 118 | 7.9% |
| lgbm_tuned | best_f1 | dev | trafilatura_fast | 1285 | 85.8% |
| logreg | best_f1 | dev | justext | 46 | 3.1% |
| logreg | best_f1 | dev | readability | 96 | 6.4% |
| logreg | best_f1 | dev | trafilatura_fast | 1355 | 90.5% |
| oracle | best_f1 | dev | justext | 308 | 20.6% |
| oracle | best_f1 | dev | readability | 378 | 25.3% |
| oracle | best_f1 | dev | trafilatura_fast | 811 | 54.2% |
| hgb | fastest_acceptable | dev | justext | 442 | 29.5% |
| hgb | fastest_acceptable | dev | readability | 436 | 29.1% |
| hgb | fastest_acceptable | dev | trafilatura_fast | 619 | 41.3% |
| hgb_tuned | fastest_acceptable | dev | justext | 437 | 29.2% |
| hgb_tuned | fastest_acceptable | dev | readability | 433 | 28.9% |
| hgb_tuned | fastest_acceptable | dev | trafilatura_fast | 627 | 41.9% |
| lgbm_tuned | fastest_acceptable | dev | justext | 374 | 25.0% |
| lgbm_tuned | fastest_acceptable | dev | readability | 406 | 27.1% |
| lgbm_tuned | fastest_acceptable | dev | trafilatura_fast | 717 | 47.9% |
| logreg | fastest_acceptable | dev | justext | 191 | 12.8% |
| logreg | fastest_acceptable | dev | readability | 391 | 26.1% |
| logreg | fastest_acceptable | dev | trafilatura_fast | 915 | 61.1% |
| oracle | fastest_acceptable | dev | justext | 442 | 29.5% |
| oracle | fastest_acceptable | dev | readability | 436 | 29.1% |
| oracle | fastest_acceptable | dev | trafilatura_fast | 619 | 41.3% |
| hgb | best_f1 | test | justext | 60 | 11.7% |
| hgb | best_f1 | test | readability | 118 | 23.1% |
| hgb | best_f1 | test | trafilatura_fast | 333 | 65.2% |
| hgb_tuned | best_f1 | test | justext | 51 | 10.0% |
| hgb_tuned | best_f1 | test | readability | 82 | 16.0% |
| hgb_tuned | best_f1 | test | trafilatura_fast | 378 | 74.0% |
| lgbm_tuned | best_f1 | test | justext | 29 | 5.7% |
| lgbm_tuned | best_f1 | test | readability | 24 | 4.7% |
| lgbm_tuned | best_f1 | test | trafilatura_fast | 458 | 89.6% |
| logreg | best_f1 | test | justext | 11 | 2.2% |
| logreg | best_f1 | test | readability | 49 | 9.6% |
| logreg | best_f1 | test | trafilatura_fast | 451 | 88.3% |
| oracle | best_f1 | test | justext | 98 | 19.2% |
| oracle | best_f1 | test | readability | 155 | 30.3% |
| oracle | best_f1 | test | trafilatura_fast | 258 | 50.5% |
| hgb | fastest_acceptable | test | justext | 150 | 29.4% |
| hgb | fastest_acceptable | test | readability | 170 | 33.3% |
| hgb | fastest_acceptable | test | trafilatura_fast | 191 | 37.4% |
| hgb_tuned | fastest_acceptable | test | justext | 149 | 29.2% |
| hgb_tuned | fastest_acceptable | test | readability | 168 | 32.9% |
| hgb_tuned | fastest_acceptable | test | trafilatura_fast | 194 | 38.0% |
| lgbm_tuned | fastest_acceptable | test | justext | 129 | 25.2% |
| lgbm_tuned | fastest_acceptable | test | readability | 178 | 34.8% |
| lgbm_tuned | fastest_acceptable | test | trafilatura_fast | 204 | 39.9% |
| logreg | fastest_acceptable | test | justext | 61 | 11.9% |
| logreg | fastest_acceptable | test | readability | 173 | 33.9% |
| logreg | fastest_acceptable | test | trafilatura_fast | 277 | 54.2% |
| oracle | fastest_acceptable | test | justext | 148 | 29.0% |
| oracle | fastest_acceptable | test | readability | 184 | 36.0% |
| oracle | fastest_acceptable | test | trafilatura_fast | 179 | 35.0% |
