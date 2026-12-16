<!-- query-dense: triplets-v0 partners=2/loudest box=128x63 span>=16 quota=20/s intervals=/4 bands=8 ratio=6bit query-quota=none -->
<!-- query-dense+quota-40: triplets-v0 partners=2/loudest box=128x63 span>=16 quota=40/s intervals=/4 bands=8 ratio=6bit query-quota=none -->
<!-- upper-zone+query-dense+quota-40: triplets-v0 partners=2/loudest box=128x63 span>=16 quota=40/s intervals=/4 bands=8 ratio=6bit query-quota=none partners-upper-zone>=3oct -->
<!-- upper-reserve-8+query-dense+quota-40: triplets-v0 partners=2/loudest box=128x63 span>=16 quota=40/s intervals=/4 bands=8 ratio=6bit query-quota=none upper-reserve=8/s>=3oct -->
<!-- upper-zone+upper-reserve-8+query-dense+quota-40: triplets-v0 partners=2/loudest box=128x63 span>=16 quota=40/s intervals=/4 bands=8 ratio=6bit query-quota=none partners-upper-zone>=3oct upper-reserve=8/s>=3oct -->

## 1. Candidates before the quota, per second of query (all octaves; upper = anchors at bin 216 or above)

| profile | group | candidates | anchor gone | partner gone | choice changed | field changed | quota rejected | kept and alike | bound / kept | upper: candidates | upper: kept and alike | upper: bound / kept | anchors crossing 216 | reserve in place |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| query-dense | whole-bin | 50.21 | 7.04 | 4.07 | 8.69 | 7.54 | 12.28 | 10.59 | 2.160 | 24.12 | 3.32 | 2.275 | 0.50 | 0.00 |
| query-dense | half-bin | 50.26 | 7.15 | 4.20 | 9.89 | 11.84 | 9.54 | 7.65 | 2.247 | 24.15 | 2.57 | 2.352 | 0.50 | 0.00 |
| query-dense | key-lock | 50.20 | 8.83 | 5.51 | 9.17 | 5.60 | 11.66 | 9.43 | 2.237 | 24.12 | 3.72 | 2.311 | 0.01 | 0.00 |
| query-dense | high-pass-1khz | 49.71 | 25.27 | 5.81 | 11.84 | 3.02 | 2.04 | 1.74 | 2.168 | 23.87 | 1.54 | 2.178 | 0.33 | 0.00 |
| query-dense | broadcast | 49.70 | 21.35 | 11.88 | 9.72 | 3.33 | 1.71 | 1.72 | 1.994 | 23.87 | 0.55 | 2.416 | 0.35 | 0.00 |
| query-dense | blend-0db | 49.70 | 32.22 | 6.45 | 5.84 | 1.97 | 1.10 | 2.12 | 1.522 | 23.87 | 0.88 | 1.486 | 0.23 | 0.00 |
| query-dense | bass-boost-12db | 49.71 | 7.11 | 4.32 | 10.61 | 9.26 | 10.39 | 8.01 | 2.296 | 23.87 | 3.00 | 2.279 | 0.47 | 0.00 |
| query-dense | clipping-12db | 49.71 | 23.96 | 10.14 | 6.42 | 3.76 | 2.71 | 2.71 | 2.000 | 23.87 | 1.07 | 1.983 | 0.31 | 0.00 |
| query-dense | bass-kill-26db | 49.71 | 8.74 | 5.43 | 18.09 | 6.88 | 5.98 | 4.60 | 2.299 | 23.87 | 2.87 | 2.265 | 0.47 | 0.00 |
| query-dense | low-pass-2khz | 49.71 | 9.63 | 4.94 | 11.20 | 7.91 | 8.33 | 7.69 | 2.084 | 23.87 | 1.50 | 1.946 | 0.47 | 0.00 |
| query-dense+quota-40 | whole-bin | 50.21 | 7.04 | 4.07 | 8.69 | 7.54 | 3.78 | 19.09 | 1.198 | 24.12 | 6.56 | 1.151 | 0.50 | 0.00 |
| query-dense+quota-40 | half-bin | 50.26 | 7.15 | 4.20 | 9.89 | 11.84 | 2.95 | 14.24 | 1.207 | 24.15 | 5.23 | 1.154 | 0.50 | 0.00 |
| query-dense+quota-40 | key-lock | 50.20 | 8.83 | 5.51 | 9.17 | 5.60 | 3.55 | 17.54 | 1.202 | 24.12 | 7.36 | 1.166 | 0.01 | 0.00 |
| query-dense+quota-40 | high-pass-1khz | 49.71 | 25.27 | 5.81 | 11.84 | 3.02 | 0.51 | 3.27 | 1.155 | 23.87 | 2.90 | 1.155 | 0.33 | 0.00 |
| query-dense+quota-40 | broadcast | 49.70 | 21.35 | 11.88 | 9.72 | 3.33 | 0.42 | 3.02 | 1.138 | 23.87 | 1.15 | 1.152 | 0.35 | 0.00 |
| query-dense+quota-40 | blend-0db | 49.70 | 32.22 | 6.45 | 5.84 | 1.97 | 0.21 | 3.01 | 1.069 | 23.87 | 1.24 | 1.057 | 0.23 | 0.00 |
| query-dense+quota-40 | bass-boost-12db | 49.71 | 7.11 | 4.32 | 10.61 | 9.26 | 3.22 | 15.18 | 1.212 | 23.87 | 5.96 | 1.148 | 0.47 | 0.00 |
| query-dense+quota-40 | clipping-12db | 49.71 | 23.96 | 10.14 | 6.42 | 3.76 | 0.56 | 4.86 | 1.115 | 23.87 | 1.94 | 1.093 | 0.31 | 0.00 |
| query-dense+quota-40 | bass-kill-26db | 49.71 | 8.74 | 5.43 | 18.09 | 6.88 | 1.62 | 8.95 | 1.181 | 23.87 | 5.66 | 1.148 | 0.47 | 0.00 |
| query-dense+quota-40 | low-pass-2khz | 49.71 | 9.63 | 4.94 | 11.20 | 7.91 | 2.70 | 13.32 | 1.202 | 23.87 | 2.62 | 1.113 | 0.47 | 0.00 |
| upper-zone+query-dense+quota-40 | whole-bin | 50.27 | 7.04 | 4.16 | 9.24 | 7.41 | 3.71 | 18.71 | 1.198 | 24.18 | 6.16 | 1.164 | 0.50 | 0.00 |
| upper-zone+query-dense+quota-40 | half-bin | 50.32 | 7.15 | 4.33 | 10.41 | 11.61 | 2.90 | 13.92 | 1.208 | 24.21 | 4.90 | 1.168 | 0.50 | 0.00 |
| upper-zone+query-dense+quota-40 | key-lock | 50.26 | 8.83 | 5.61 | 9.25 | 5.65 | 3.56 | 17.37 | 1.205 | 24.18 | 7.13 | 1.182 | 0.01 | 0.00 |
| upper-zone+query-dense+quota-40 | high-pass-1khz | 49.77 | 25.28 | 5.78 | 11.25 | 3.39 | 0.54 | 3.52 | 1.154 | 23.93 | 3.15 | 1.153 | 0.33 | 0.00 |
| upper-zone+query-dense+quota-40 | broadcast | 49.76 | 21.37 | 12.05 | 9.64 | 3.34 | 0.41 | 2.96 | 1.137 | 23.93 | 1.09 | 1.163 | 0.35 | 0.00 |
| upper-zone+query-dense+quota-40 | blend-0db | 49.76 | 32.25 | 6.56 | 5.84 | 1.95 | 0.20 | 2.96 | 1.069 | 23.93 | 1.19 | 1.059 | 0.24 | 0.00 |
| upper-zone+query-dense+quota-40 | bass-boost-12db | 49.77 | 7.11 | 4.44 | 11.17 | 9.11 | 3.16 | 14.77 | 1.214 | 23.93 | 5.54 | 1.162 | 0.48 | 0.00 |
| upper-zone+query-dense+quota-40 | clipping-12db | 49.77 | 23.99 | 10.31 | 6.46 | 3.71 | 0.55 | 4.73 | 1.117 | 23.93 | 1.80 | 1.106 | 0.31 | 0.00 |
| upper-zone+query-dense+quota-40 | bass-kill-26db | 49.77 | 8.74 | 5.54 | 18.33 | 6.73 | 1.67 | 8.75 | 1.191 | 23.93 | 5.46 | 1.167 | 0.47 | 0.00 |
| upper-zone+query-dense+quota-40 | low-pass-2khz | 49.77 | 9.64 | 5.12 | 11.64 | 7.80 | 2.64 | 12.92 | 1.205 | 23.93 | 2.17 | 1.145 | 0.48 | 0.00 |
| upper-reserve-8+query-dense+quota-40 | whole-bin | 50.21 | 7.04 | 4.07 | 8.69 | 7.54 | 3.82 | 19.05 | 1.201 | 24.12 | 6.56 | 1.150 | 0.50 | 0.24 |
| upper-reserve-8+query-dense+quota-40 | half-bin | 50.26 | 7.15 | 4.20 | 9.89 | 11.84 | 2.97 | 14.22 | 1.209 | 24.15 | 5.24 | 1.151 | 0.50 | 0.24 |
| upper-reserve-8+query-dense+quota-40 | key-lock | 50.20 | 8.83 | 5.51 | 9.17 | 5.60 | 3.58 | 17.51 | 1.204 | 24.12 | 7.37 | 1.165 | 0.01 | 0.24 |
| upper-reserve-8+query-dense+quota-40 | high-pass-1khz | 49.71 | 25.27 | 5.81 | 11.84 | 3.02 | 0.47 | 3.31 | 1.142 | 23.87 | 2.93 | 1.140 | 0.33 | 0.24 |
| upper-reserve-8+query-dense+quota-40 | broadcast | 49.70 | 21.35 | 11.88 | 9.72 | 3.33 | 0.41 | 3.02 | 1.136 | 23.87 | 1.16 | 1.143 | 0.35 | 0.24 |
| upper-reserve-8+query-dense+quota-40 | blend-0db | 49.70 | 32.22 | 6.45 | 5.84 | 1.97 | 0.21 | 3.01 | 1.069 | 23.87 | 1.25 | 1.054 | 0.23 | 0.24 |
| upper-reserve-8+query-dense+quota-40 | bass-boost-12db | 49.71 | 7.11 | 4.32 | 10.61 | 9.26 | 3.25 | 15.15 | 1.215 | 23.87 | 5.97 | 1.147 | 0.47 | 0.24 |
| upper-reserve-8+query-dense+quota-40 | clipping-12db | 49.71 | 23.96 | 10.14 | 6.42 | 3.76 | 0.56 | 4.86 | 1.116 | 23.87 | 1.94 | 1.091 | 0.31 | 0.24 |
| upper-reserve-8+query-dense+quota-40 | bass-kill-26db | 49.71 | 8.74 | 5.43 | 18.09 | 6.88 | 1.61 | 8.96 | 1.180 | 23.87 | 5.69 | 1.143 | 0.47 | 0.24 |
| upper-reserve-8+query-dense+quota-40 | low-pass-2khz | 49.71 | 9.63 | 4.94 | 11.20 | 7.91 | 2.75 | 13.27 | 1.207 | 23.87 | 2.60 | 1.119 | 0.47 | 0.24 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | whole-bin | 50.27 | 7.04 | 4.16 | 9.24 | 7.41 | 3.71 | 18.71 | 1.198 | 24.18 | 6.16 | 1.164 | 0.50 | 0.00 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | half-bin | 50.32 | 7.15 | 4.33 | 10.41 | 11.61 | 2.90 | 13.92 | 1.208 | 24.21 | 4.90 | 1.168 | 0.50 | 0.00 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | key-lock | 50.26 | 8.83 | 5.61 | 9.25 | 5.65 | 3.56 | 17.37 | 1.205 | 24.18 | 7.13 | 1.182 | 0.01 | 0.00 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | high-pass-1khz | 49.77 | 25.28 | 5.78 | 11.25 | 3.39 | 0.54 | 3.52 | 1.154 | 23.93 | 3.15 | 1.153 | 0.33 | 0.00 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | broadcast | 49.76 | 21.37 | 12.05 | 9.64 | 3.34 | 0.41 | 2.96 | 1.137 | 23.93 | 1.09 | 1.163 | 0.35 | 0.00 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | blend-0db | 49.76 | 32.25 | 6.56 | 5.84 | 1.95 | 0.20 | 2.96 | 1.069 | 23.93 | 1.19 | 1.059 | 0.24 | 0.00 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | bass-boost-12db | 49.77 | 7.11 | 4.44 | 11.17 | 9.11 | 3.16 | 14.77 | 1.214 | 23.93 | 5.54 | 1.162 | 0.48 | 0.00 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | clipping-12db | 49.77 | 23.99 | 10.31 | 6.46 | 3.71 | 0.55 | 4.73 | 1.117 | 23.93 | 1.80 | 1.106 | 0.31 | 0.00 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | bass-kill-26db | 49.77 | 8.74 | 5.54 | 18.33 | 6.73 | 1.67 | 8.75 | 1.191 | 23.93 | 5.46 | 1.167 | 0.47 | 0.00 |
| upper-zone+upper-reserve-8+query-dense+quota-40 | low-pass-2khz | 49.77 | 9.64 | 5.12 | 11.64 | 7.80 | 2.64 | 12.92 | 1.205 | 23.93 | 2.17 | 1.145 | 0.48 | 0.00 |

## 2. True hits per second of query against the base

| profile | whole-bin | half-bin | key-lock | high-pass-1khz | broadcast | blend-0db | bass-boost-12db | clipping-12db | bass-kill-26db | low-pass-2khz | postings/s | lookup reads | query hashes/s (whole-bin) | reads per query second | S1 | S2 | S3 | S4 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| query-dense | 10.86 (-44.6%) | 7.89 (-45.9%) | 9.68 (-46.0%) | 1.80 (-47.2%) | 2.06 (-41.5%) | 2.37 (-29.4%) | 8.24 (-47.1%) | 3.15 (-43.0%) | 4.73 (-48.7%) | 7.89 (-42.1%) | - | - | 50.3 | - | fail | fail | fail | - |
| query-dense+quota-40 | 19.60 | 14.58 | 17.92 | 3.40 | 3.52 | 3.36 | 15.57 | 5.52 | 9.21 | 13.62 | 39.24 (+0.0%) | 88.4 | 50.3 | 4447 (1.00x) | - | - | - | - |
| upper-zone+query-dense+quota-40 | 19.21 (-2.0%) | 14.27 (-2.1%) | 17.75 (-0.9%) | 3.66 (+7.6%) | 3.46 (-1.6%) | 3.31 (-1.6%) | 15.16 (-2.6%) | 5.37 (-2.6%) | 9.01 (-2.2%) | 13.21 (-3.0%) | 39.24 (+0.0%) | 92.6 | 50.4 | 4661 (1.05x) | fail | pass | pass | pass |
| upper-reserve-8+query-dense+quota-40 | 19.56 (-0.2%) | 14.56 (-0.1%) | 17.89 (-0.2%) | 3.44 (+1.1%) | 3.52 (+0.2%) | 3.36 (-0.0%) | 15.54 (-0.2%) | 5.52 (-0.0%) | 9.21 (+0.1%) | 13.56 (-0.4%) | 39.24 (+0.0%) | 88.8 | 50.3 | 4469 (1.00x) | fail | pass | pass | pass |
| upper-zone+upper-reserve-8+query-dense+quota-40 | 19.21 (-2.0%) | 14.27 (-2.1%) | 17.75 (-0.9%) | 3.66 (+7.6%) | 3.46 (-1.6%) | 3.31 (-1.6%) | 15.16 (-2.6%) | 5.37 (-2.6%) | 9.01 (-2.2%) | 13.21 (-3.0%) | 39.24 (+0.0%) | 92.6 | 50.4 | 4663 (1.05x) | fail | pass | pass | pass |

True hits per second against an index of every candidate (the bound, same query hashes, same test):
- query-dense: whole-bin 10.86 of 23.52 (2.166x), half-bin 7.89 of 17.58 (2.229x), key-lock 9.68 of 21.53 (2.225x), high-pass-1khz 1.80 of 3.95 (2.197x), broadcast 2.06 of 4.03 (1.959x), blend-0db 2.37 of 3.59 (1.515x), bass-boost-12db 8.24 of 18.89 (2.292x), clipping-12db 3.15 of 6.17 (1.962x), bass-kill-26db 4.73 of 10.89 (2.303x), low-pass-2khz 7.89 of 16.37 (2.076x)
- query-dense+quota-40: whole-bin 19.60 of 23.52 (1.200x), half-bin 14.58 of 17.58 (1.206x), key-lock 17.92 of 21.53 (1.202x), high-pass-1khz 3.40 of 3.95 (1.160x), broadcast 3.52 of 4.03 (1.145x), blend-0db 3.36 of 3.59 (1.069x), bass-boost-12db 15.57 of 18.89 (1.213x), clipping-12db 5.52 of 6.17 (1.119x), bass-kill-26db 9.21 of 10.89 (1.183x), low-pass-2khz 13.62 of 16.37 (1.202x)
- upper-zone+query-dense+quota-40: whole-bin 19.21 of 23.07 (1.201x), half-bin 14.27 of 17.22 (1.207x), key-lock 17.75 of 21.37 (1.204x), high-pass-1khz 3.66 of 4.25 (1.159x), broadcast 3.46 of 3.96 (1.144x), blend-0db 3.31 of 3.54 (1.069x), bass-boost-12db 15.16 of 18.42 (1.215x), clipping-12db 5.37 of 6.02 (1.120x), bass-kill-26db 9.01 of 10.75 (1.193x), low-pass-2khz 13.21 of 15.92 (1.205x)
- upper-reserve-8+query-dense+quota-40: whole-bin 19.56 of 23.52 (1.203x), half-bin 14.56 of 17.58 (1.207x), key-lock 17.89 of 21.53 (1.204x), high-pass-1khz 3.44 of 3.95 (1.147x), broadcast 3.52 of 4.03 (1.144x), blend-0db 3.36 of 3.59 (1.070x), bass-boost-12db 15.54 of 18.89 (1.216x), clipping-12db 5.52 of 6.17 (1.119x), bass-kill-26db 9.21 of 10.89 (1.181x), low-pass-2khz 13.56 of 16.37 (1.207x)
- upper-zone+upper-reserve-8+query-dense+quota-40: whole-bin 19.21 of 23.07 (1.201x), half-bin 14.27 of 17.22 (1.207x), key-lock 17.75 of 21.37 (1.204x), high-pass-1khz 3.66 of 4.25 (1.159x), broadcast 3.46 of 3.96 (1.144x), blend-0db 3.31 of 3.54 (1.069x), bass-boost-12db 15.16 of 18.42 (1.215x), clipping-12db 5.37 of 6.02 (1.120x), bass-kill-26db 9.01 of 10.75 (1.193x), low-pass-2khz 13.21 of 15.92 (1.205x)

S0: under the high-pass the base's true hits in an index of every candidate are 1.160 times its true hits; the reserve-only arm stays.
upper-zone+query-dense+quota-40: S1 False, S2 True, S3 True, S4 True
upper-reserve-8+query-dense+quota-40: S1 False, S2 True, S3 True, S4 True
upper-zone+upper-reserve-8+query-dense+quota-40: S1 False, S2 True, S3 True, S4 True
S5: no arm passes

## 3. True hits per 10 s window of query time, zeros counted (windows 1 and 3 hold 8 s of interior, window 2 holds 10 s)

| profile | group | windows per position | with none (1, 2, 3) | median (1, 2, 3) | middle window at 39 or more |
|---|---|--:|--:|--:|--:|
| query-dense | whole-bin | 216 | 0%, 0%, 0% | 83, 114, 87 | 99.5% |
| query-dense | half-bin | 144 | 0%, 0%, 0% | 60, 81, 64 | 97.9% |
| query-dense | key-lock | 216 | 0%, 0%, 0% | 73, 99, 70 | 96.3% |
| query-dense | high-pass-1khz | 48 | 19%, 12%, 15% | 8, 10, 14 | 14.6% |
| query-dense | broadcast | 48 | 10%, 2%, 4% | 12, 20, 14 | 14.6% |
| query-dense | blend-0db | 48 | 10%, 12%, 6% | 15, 14, 12 | 20.8% |
| query-dense | bass-boost-12db | 48 | 0%, 0%, 0% | 60, 79, 68 | 97.9% |
| query-dense | clipping-12db | 48 | 0%, 4%, 2% | 19, 24, 22 | 25.0% |
| query-dense | bass-kill-26db | 48 | 0%, 0%, 0% | 33, 46, 38 | 60.4% |
| query-dense | low-pass-2khz | 48 | 0%, 0%, 0% | 58, 74, 64 | 89.6% |
| query-dense+quota-40 | whole-bin | 216 | 0%, 0%, 0% | 149, 194, 156 | 100.0% |
| query-dense+quota-40 | half-bin | 144 | 0%, 0%, 0% | 112, 144, 115 | 100.0% |
| query-dense+quota-40 | key-lock | 216 | 0%, 0%, 0% | 136, 180, 134 | 100.0% |
| query-dense+quota-40 | high-pass-1khz | 48 | 0%, 0%, 0% | 24, 27, 25 | 37.5% |
| query-dense+quota-40 | broadcast | 48 | 4%, 0%, 0% | 24, 29, 24 | 33.3% |
| query-dense+quota-40 | blend-0db | 48 | 8%, 6%, 2% | 24, 21, 16 | 25.0% |
| query-dense+quota-40 | bass-boost-12db | 48 | 0%, 0%, 0% | 118, 148, 120 | 100.0% |
| query-dense+quota-40 | clipping-12db | 48 | 0%, 2%, 0% | 29, 41, 39 | 54.2% |
| query-dense+quota-40 | bass-kill-26db | 48 | 0%, 0%, 0% | 68, 83, 70 | 93.8% |
| query-dense+quota-40 | low-pass-2khz | 48 | 0%, 0%, 0% | 106, 144, 111 | 100.0% |
| upper-zone+query-dense+quota-40 | whole-bin | 216 | 0%, 0%, 0% | 146, 192, 152 | 100.0% |
| upper-zone+query-dense+quota-40 | half-bin | 144 | 0%, 0%, 0% | 110, 142, 111 | 100.0% |
| upper-zone+query-dense+quota-40 | key-lock | 216 | 0%, 0%, 0% | 136, 177, 132 | 99.5% |
| upper-zone+query-dense+quota-40 | high-pass-1khz | 48 | 0%, 0%, 0% | 25, 30, 28 | 41.7% |
| upper-zone+query-dense+quota-40 | broadcast | 48 | 4%, 0%, 0% | 22, 28, 24 | 31.2% |
| upper-zone+query-dense+quota-40 | blend-0db | 48 | 8%, 6%, 2% | 24, 19, 16 | 25.0% |
| upper-zone+query-dense+quota-40 | bass-boost-12db | 48 | 0%, 0%, 0% | 116, 144, 117 | 100.0% |
| upper-zone+query-dense+quota-40 | clipping-12db | 48 | 0%, 2%, 0% | 26, 40, 37 | 52.1% |
| upper-zone+query-dense+quota-40 | bass-kill-26db | 48 | 0%, 0%, 0% | 63, 83, 67 | 93.8% |
| upper-zone+query-dense+quota-40 | low-pass-2khz | 48 | 0%, 0%, 0% | 104, 138, 103 | 100.0% |
| upper-reserve-8+query-dense+quota-40 | whole-bin | 216 | 0%, 0%, 0% | 149, 193, 156 | 100.0% |
| upper-reserve-8+query-dense+quota-40 | half-bin | 144 | 0%, 0%, 0% | 112, 144, 116 | 100.0% |
| upper-reserve-8+query-dense+quota-40 | key-lock | 216 | 0%, 0%, 0% | 136, 180, 134 | 100.0% |
| upper-reserve-8+query-dense+quota-40 | high-pass-1khz | 48 | 0%, 0%, 0% | 24, 27, 25 | 37.5% |
| upper-reserve-8+query-dense+quota-40 | broadcast | 48 | 4%, 0%, 0% | 23, 31, 24 | 35.4% |
| upper-reserve-8+query-dense+quota-40 | blend-0db | 48 | 8%, 6%, 2% | 24, 21, 16 | 25.0% |
| upper-reserve-8+query-dense+quota-40 | bass-boost-12db | 48 | 0%, 0%, 0% | 118, 149, 120 | 100.0% |
| upper-reserve-8+query-dense+quota-40 | clipping-12db | 48 | 0%, 2%, 0% | 29, 40, 38 | 54.2% |
| upper-reserve-8+query-dense+quota-40 | bass-kill-26db | 48 | 0%, 0%, 0% | 68, 82, 70 | 93.8% |
| upper-reserve-8+query-dense+quota-40 | low-pass-2khz | 48 | 0%, 0%, 0% | 106, 142, 110 | 100.0% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | whole-bin | 216 | 0%, 0%, 0% | 146, 192, 152 | 100.0% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | half-bin | 144 | 0%, 0%, 0% | 110, 142, 111 | 100.0% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | key-lock | 216 | 0%, 0%, 0% | 136, 177, 132 | 99.5% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | high-pass-1khz | 48 | 0%, 0%, 0% | 25, 30, 28 | 41.7% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | broadcast | 48 | 4%, 0%, 0% | 22, 28, 24 | 31.2% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | blend-0db | 48 | 8%, 6%, 2% | 24, 19, 16 | 25.0% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | bass-boost-12db | 48 | 0%, 0%, 0% | 116, 144, 117 | 100.0% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | clipping-12db | 48 | 0%, 2%, 0% | 26, 40, 37 | 52.1% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | bass-kill-26db | 48 | 0%, 0%, 0% | 63, 83, 67 | 93.8% |
| upper-zone+upper-reserve-8+query-dense+quota-40 | low-pass-2khz | 48 | 0%, 0%, 0% | 104, 138, 103 | 100.0% |
