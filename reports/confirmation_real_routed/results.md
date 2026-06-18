# Real Routed Confirmation Results

HGB is trained once on dev before timed runs. Training time is excluded.

## Results

| Parser | Split | F1 | F1 std | Median ms | P95 ms | Parser ms | Feature ms | Prediction ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| hgb_best_f1_real_routed | test | 0.8244 | 0.0000 | 32.80 | 97.37 | 18.95 | 4.11 | 6.5155 |
| trafilatura | test | 0.8164 | 0.0000 | 32.11 | 112.59 | 32.11 | 0.00 | 0.0000 |
| trafilatura_fast | test | 0.7986 | 0.0000 | 23.39 | 90.05 | 23.39 | 0.00 | 0.0000 |

## Target Comparison

| Parser | Split | F1 delta | Median ms delta | Beats both |
|---|---|---:|---:|---|
| hgb_best_f1_real_routed | test | +0.0079 | +8.52 | no |
| trafilatura | test | +0.0000 | +7.82 | no |
| trafilatura_fast | test | -0.0178 | -0.90 | no |

## HGB Routing Distribution

| Split | Selected parser | Pages | Percent |
|---|---|---:|---:|
| test | justext | 60 | 11.7% |
| test | readability | 118 | 23.1% |
| test | trafilatura_fast | 333 | 65.2% |
