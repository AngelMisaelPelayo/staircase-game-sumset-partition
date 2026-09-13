# Brief for the game agent: the staircase game, sumset partitions, and the "paint" mechanic

Source: `stair_game_2d.tex` in this directory (math note, compiled with `pdflatex`;
PDF alongside). This file summarizes the parts of that note the game needs. It does
not replace the note; section and label names below point into it.

## 1. The game as it exists

The board is the staircase `S_n`: rows `i = 1..n`, row `i` has `i` cells, cell `(i,j)`
with `1 <= j <= i`. Total cells `T_n = n(n+1)/2`. Level sizes used so far: `n = 6`
(21 tiles); figures in the note come from screenshots of the game (`figures/level_*.png`,
levels for the sequences (1,2,3,6,9) and (1,2,3,7,8)).

Two variants, both implemented in the game:

- **One attribute (colors).** Every tile has a color. Win condition (R): every row is
  monochromatic. Tiles can be moved anywhere, so a level is just its color counts
  `(a_1, ..., a_k)` with `a_1 + ... + a_k = T_n`.
- **Two attributes (colors and figures).** Every tile has a color `c` and a figure `f`
  (square, triangle, circle, ...). Win conditions: (R) rows monochromatic in color,
  (C) every column has a single figure. A level is the `k x m` count matrix
  `A = (a_cf)`, `a_cf` = number of tiles of color `c` and figure `f`, entries summing
  to `T_n`.

Levels are currently generated with a **planted solution**: pick a color for each row
and a figure for each column at random, fill the board accordingly, then scramble.
Such levels are always winnable.

## 2. Why the game is the sumset partition problem

**One attribute (Prop. `prop:1d`).** A level `(a_1,...,a_k)` is winnable iff
`{1,...,n}` can be partitioned into sets `X_1,...,X_k` with `sum(X_c) = a_c`.
Reason: the rows have sizes `1,2,...,n`; the set of row indices colored `c` must have
element sum `a_c`. This is exactly the classical **sumset partition problem**
(Chen–Fu–Wang–Zhou; Lladó–Moragas; connected to the ascending subgraph decomposition
conjecture). Example: (1,2,3,6,9) is winnable on `n=6` only via
`{1},{2},{3},{6},{4,5}`. Example: (1,2,3,7,8) is **not** winnable: 1,2,3 force rows
1,2,3, and `{4,5,6}` cannot be split into sums 7 and 8.

**Two attributes (Prop. `prop:2d`).** A level `A` is winnable iff there are a partition
`R_1..R_k` of the row indices (by color) and a partition `C_1..C_m` of the column
indices (by figure) with

    a_cf = #{ (i,j) in S_n : i in R_c, j in C_f }.

In matrix form `A = X^T L Y` with `L` the lower-triangular all-ones matrix (the
staircase itself). This is a **two-dimensional sumset partition problem**, new in the
literature. Necessary conditions the game can use as sanity checks (Sec. `sec:necessary`):

- Row sums of `A` must be a realizable color sequence; column sums must be realizable
  after reflecting column `j` to `n+1-j` (column `j` has `n+1-j` cells).
- Support rigidity (Prop. `prop:support`): the color of row `n` appears with every
  figure; the figure of column 1 appears with every color. So a matrix like
  `[[1,0],[0,2]]` (one red square, two blue circles, `n=2`) is unwinnable even though
  both marginals are fine.
- For `k = m = 2` the conjecture (`conj:interval`, verified for `n <= 10`) is that for
  fixed marginals the winnable corner entries form an interval `[t_min, t_max]`.

A dynamic program over the "lattice path" of column figures (Prop. `prop:path`) decides
winnability in time polynomial in `n` for fixed `k, m`; the same DP with a cost function
computes the distance below.

## 3. Distance to realizability: the math behind "impossible" levels

Section `sec:distance` of the note. For a level `A` (or sequence `a`) that is not
winnable, define

    d_n(A) = min over winnable B of (1/2) * sum |a_cf - b_cf|

where `B` ranges over winnable count matrices **of the same board, allowing a color or
figure to disappear entirely** (zero rows/columns allowed). Since both sum to `T_n`,
`d_n(A)` is exactly **the number of tiles whose type must be changed** to make the level
winnable. `d_n(A) = 0` iff the level is winnable as dealt.

Key theorem for the game (Prop. `prop:defect`, "defect equals distance"): for any
placement `P` of the tiles, let `def(P)` be the least number of tiles that would have
to be re-typed for `P` to satisfy (R) and (C). Then

    d_n(A) = min over placements P of def(P).

So the two things a player can see coincide: the fewest wrong tiles on the best possible
arrangement equals the fewest repaints needed. In the one-attribute game
`def(P) = sum_i (i - mu_i)`, where `mu_i` is the size of the largest color class in row `i`.

Important modelling point: the equality above **requires allowing a color to vanish**.
Example: `(T_n - 3, 1, 1, 1)` has `d_n = 1` (repaint one of the three singletons to
join another, giving `(T_n-3, 2, 1, 0)`), but if all four colors must survive the cost
is 3. The game should therefore accept a solution in which some color or figure no
longer appears on the board.

Worked examples from the note:

- `(1,2,3,7,8)` on `n=6`: `d = 1`. Best board has rows 1–3 solved, rows 4–5 holding the
  eight tiles of one color plus one tile of the seven-color, row 6 the other six tiles.
  Repainting that single tile gives `(1,2,3,6,9)`, which is winnable.
  (Screenshot: `figures/level_12378_almost.png`.)
- `[[1,0],[0,2]]` on `n=2`: `d = 1`; repaint the red square as a red circle.
- One attribute, `k <= 4` colors: every unwinnable level has `d = 1`. For `k = 5, 6`
  the maximum is 3; conjecturally the max is `T_floor((k-1)/2)` and independent of `n`.
- Distinct color counts do **not** keep the distance small: the family
  `E_n = (u, v, n-3, n-4, ..., 2, 1)` with `u + v = 3n-3`, `u - v in {1,2}` has
  `d_n(E_n) = floor((n-4)/2)` (Thm. `thm:En`).
- Two colors and two figures: `d` is already unbounded in `n`; the diagonal matrices
  `[[t,0],[0,T_n - t]]` have `d >= min(t, T_n - t)/n`, and exhaustive search gives
  max `d = 2n - 5` for `4 <= n <= 8`.

## 4. The requested mechanic: "paint" tiles

Goal: make unwinnable levels playable, with the distance as the scoring target.

- **Level data.** Along with the counts, store `d = d_n(A)` (computed offline by the
  distance DP or brute force; scripts in this directory: `distance_bruteforce.py`,
  `distance_bfs.py`, `distance_2x2.py`, `distance_family_En.py`). A ready-made catalog
  of the impossible levels with `3 <= n <= 10` at distance `d = 1` (one tile to paint),
  each with a nearest winnable target and the tile to paint, is in `catalog/`
  (`impossible_sequences.csv` for colors only, with sequences in ascending order and a
  `solution` column giving a winning row coloring of the target, `r:c` = row `r` gets
  color `c` = the `c`-th entry; `impossible_matrices_2x2.csv` and
  `impossible_matrices_2x3.csv` for two attributes; `catalog/SUMMARY.md` has the counts
  for all `d`; generator `distance_catalog.py`, third argument raises the `d` cutoff). A level with `d = 0`
  is a normal level. A level with `d > 0` is an "impossible" level and the player is
  given exactly `d` paint charges.
- **Paint action.** The player selects a tile and changes **one** attribute: its color
  (one-attribute game) or its color *or* its figure (two-attribute game). Each repaint
  consumes one charge, so changing both attributes of a tile costs two charges. This is
  the rule adopted for the catalog below; it differs from the note, whose `d_n` counts
  a tile changed in both attributes as one change (`(1/2) * L1` norm). The two metrics
  agree on every `2 x 2` instance computed and differ slightly for `2 x 3`.
- **Win condition.** The board satisfies (R) and (C) after at most `d` repaints.
  By `prop:defect` this is achievable, and `d` is the minimum, so the level is fair:
  fewer charges would make it impossible, and the player can never need more.
- **Vanishing colors are legal.** After painting, a color or figure may have zero tiles.
  Do not require every original color to still appear.
- **Optional UI.** Display the defect of the current arrangement (number of tiles that
  violate (R)/(C) in the cheapest fix; for one attribute it is `sum_i (i - mu_i)`), so
  the player can see when they have reached a board where exactly `d` repaints finish it.
  A greedy "reduce the defect" heuristic is mentioned in the note as the obvious hint
  system but has not been analyzed.
- **Generating impossible levels.** Take a planted winnable level `B` and re-type `d`
  tiles at random to get `A`; then `d_n(A) <= d`, and the true distance must be
  recomputed (it can be smaller). Alternatively use the known extremal families
  (`E_n`, diagonal `2 x 2` matrices, sequences with repeated small parts such as
  `(T_n - 2, 1, 1)` or `(T_n - 8, 2, 2, 2, 2)`).

## 5. Quick reference of labels in `stair_game_2d.tex`

| what | label |
|---|---|
| one-attribute game = sumset partition | `prop:1d` |
| two-attribute game = 2D sumset partition | `prop:2d`, eq. `eq:main` |
| marginal / duality / support conditions | `prop:marginals`, `prop:duality`, `prop:support` |
| lattice-path DP | `prop:path` |
| distance definition | `def:dist` |
| defect equals distance | `prop:defect` |
| `k <= 4` colors have `d <= 1`; `d` bounded for fixed `k` | `prop:fk` |
| unbounded distance with distinct parts | `thm:En` |
| unbounded distance for `2 x 2` | `prop:dist2x2` |
| interval conjecture for `k = m = 2` | `conj:interval` |
