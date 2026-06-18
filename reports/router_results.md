# Learned Router Results

Router latency is simulated as selected-parser median latency plus feature extraction and prediction latency.

## Router Results

| Router | Label policy | Split | F1 | Precision | Recall | Median ms | Parser ms | Feature ms | Label accuracy | Pages |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hgb | best_f1 | dev | 0.8406 | 0.8764 | 0.8504 | 22.74 | 16.80 | 4.87 | 100.00% | 1497 |
| hgb_tuned | best_f1 | dev | 0.8203 | 0.8652 | 0.8327 | 23.27 | 17.35 | 4.87 | 87.37% | 1497 |
| logreg | best_f1 | dev | 0.7616 | 0.8319 | 0.7836 | 26.19 | 20.10 | 4.87 | 54.84% | 1497 |
| oracle | best_f1 | dev | 0.8406 | 0.8764 | 0.8504 | 22.73 | 16.80 | 4.87 | 100.00% | 1497 |
| hgb | fastest_acceptable | dev | 0.8379 | 0.8753 | 0.8457 | 20.70 | 14.82 | 4.87 | 100.00% | 1497 |
| hgb_tuned | fastest_acceptable | dev | 0.8361 | 0.8731 | 0.8441 | 20.70 | 14.82 | 4.87 | 99.00% | 1497 |
| logreg | fastest_acceptable | dev | 0.7502 | 0.8343 | 0.7665 | 23.30 | 17.44 | 4.87 | 50.37% | 1497 |
| oracle | fastest_acceptable | dev | 0.8379 | 0.8753 | 0.8457 | 20.69 | 14.82 | 4.87 | 100.00% | 1497 |
| hgb | best_f1 | test | 0.8244 | 0.8867 | 0.8288 | 17.72 | 14.30 | 3.07 | 62.62% | 511 |
| hgb_tuned | best_f1 | test | 0.8172 | 0.8832 | 0.8231 | 18.27 | 14.98 | 3.07 | 59.69% | 511 |
| logreg | best_f1 | test | 0.8005 | 0.8718 | 0.8120 | 20.78 | 17.39 | 3.07 | 51.66% | 511 |
| oracle | best_f1 | test | 0.8855 | 0.9142 | 0.8879 | 17.50 | 14.24 | 3.07 | 100.00% | 511 |
| hgb | fastest_acceptable | test | 0.8002 | 0.8730 | 0.8055 | 16.17 | 12.92 | 3.07 | 60.86% | 511 |
| hgb_tuned | fastest_acceptable | test | 0.8013 | 0.8749 | 0.8032 | 15.97 | 12.63 | 3.07 | 62.43% | 511 |
| logreg | fastest_acceptable | test | 0.7832 | 0.8660 | 0.7906 | 17.83 | 14.32 | 3.07 | 48.34% | 511 |
| oracle | fastest_acceptable | test | 0.8827 | 0.9157 | 0.8817 | 16.41 | 12.93 | 3.07 | 100.00% | 511 |

## Routing Distribution

| Router | Label policy | Split | Parser | Pages | Percent |
|---|---|---|---|---:|---:|
| hgb | best_f1 | dev | justext | 308 | 20.6% |
| hgb | best_f1 | dev | readability | 378 | 25.3% |
| hgb | best_f1 | dev | trafilatura_fast | 811 | 54.2% |
| hgb_tuned | best_f1 | dev | justext | 228 | 15.2% |
| hgb_tuned | best_f1 | dev | readability | 300 | 20.0% |
| hgb_tuned | best_f1 | dev | trafilatura_fast | 969 | 64.7% |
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
| logreg | fastest_acceptable | test | justext | 61 | 11.9% |
| logreg | fastest_acceptable | test | readability | 173 | 33.9% |
| logreg | fastest_acceptable | test | trafilatura_fast | 277 | 54.2% |
| oracle | fastest_acceptable | test | justext | 148 | 29.0% |
| oracle | fastest_acceptable | test | readability | 184 | 36.0% |
| oracle | fastest_acceptable | test | trafilatura_fast | 179 | 35.0% |
