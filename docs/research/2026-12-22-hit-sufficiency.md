# How much does pooling add?

## Containment on one retained fit

[0790](../experiments/0790-window-rules-registration.md) and
[`Candidate.strengths`](../../scripts/analysis/window_rules.py)
use the same reachable vector on both grids. Each bin chooses its first
largest residual band of width at most two frames. Three entries qualify
a bin. V3 sums qualifying bin counts from the two grids and takes the
union of their winning vector indices. One index may support both bins
but contributes once to the hit threshold. No competition across grids.

W2 requires at least two qualifying original bins and H counted entries.
With three bins V3 already passes. With two, one has at least ceil(H/2)
compatible winners. Each original bin meets at most two shifted bins,
including at truncated ends. At H = 240 one shifted bin therefore contains
at least 60 compatible entries. Its winner has at least that many even
if another band wins a tie. This supplies the third bin. The union keeps
every original winner. For integer H ≥ 9 the same argument gives at least
three together. At H = 8 put two compatible entries in each half of two
nonadjacent original bins. All four shifted groups fall short. This also
refutes the implication for smaller positive thresholds.

L2r passes if either grid independently supplies three bins and H, so
implies V3 for any common positive H. Neither converse holds. Put 120
compatible entries just before 5 s and 120 at 5 s. One original and two
shifted bins suffice for V3. W2 and L2r both fail. At unequal thresholds
two original bins with 187 entries in total and no others can pass W187
but fail V200.

Existence over fits preserves inclusion for accepted files and over
credited files for private plays. The pooled span contains each passing
W2 or L2r span, so per-file merging preserves positive overlap. Extending
a span can reduce IoU below 0.30. The
[public scorer](../../scripts/analysis/unmixdb_window_score.py) merges
touching spans too. With one labelled event it credits the best IoU.
The proof gives no guarantees after changing fits, removing candidates,
choosing another span or changing later searches in gaps (ADR 0028).
