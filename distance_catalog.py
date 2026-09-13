"""Catalog of impossible (feasible, non-realizable) levels with their distance and
a nearest realizable target ("tiles to paint"), for 2 < n < 11.

1D: all feasible sequences a_1 >= ... >= a_k >= 1, sum = T_n, 2 <= k <= n.
2D: all feasible k x m matrices (no zero row/column, sum = T_n) for k = m = 2,
    n = 3..10, and for (k,m) = (2,3) with n <= NMAX_23 as a bonus (3x2 is the
    transpose, by duality).

Distance for matrices: one repaint changes the color OR the figure of a tile,
never both (a unit of A moves within a row or within a column of A); changing
both attributes of a tile costs 2.  For sequences one repaint changes the color.
The CSV files list only the instances with d <= DMAX_CSV (default 1: one tile to
paint); SUMMARY.md gives the distribution over all d.

Method: multi-source BFS from the set of realizable (padded) count vectors over
the graph whose edges are unit moves (one tile re-typed).  Graph distance equals
d_n as defined in stair_game_2d.tex (sec:distance): for sequences the nodes are
sorted tuples (colors of a sequence are interchangeable), for matrices the nodes
are labelled matrices; vanishing colors/figures are allowed in the target.
The BFS parent chain yields one nearest target per instance; when several exist
only one is reported.

Outputs (directory catalog/):
  impossible_sequences.csv      n,k,sequence,d,target,paint,solution,color_vanishes,d_novanish
  impossible_matrices_KxM.csv   n,k,m,matrix,d,target,paint,class_vanishes,d_novanish
(1D sequences and targets are written in ASCENDING order; color c is the c-th entry
 of the sequence, so colors in 'paint' and 'solution' are numbered by position in
 the ascending sequence/target (a vanished color is a 0 at the front of the target);
 'solution' is a winning row coloring of the target, "r:c" = row r (r tiles) gets
 color c, so the rows of color c sum to target[c]; among nearest targets one keeping
 every color/figure is preferred; d_novanish is the distance when vanishing is
 forbidden, d'_n in the note)
  SUMMARY.md                    counts per (n,k) and per d, extremal instances

Run: python3 distance_catalog.py [NMAX=10] [NMAX_23=7] [DMAX_CSV=1]
"""
import sys, os, csv, time
DMAX_CSV = 1   # CSV files list only instances with d <= DMAX_CSV (summary covers all d)
from collections import Counter, defaultdict, deque

# ----------------------------------------------------------------- 1D --------

def block_sum_multisets(n):
    """dict: number_of_blocks -> {sorted (desc) block-sum tuple: witness}, over all
    set partitions of [n]; witness = tuple (block index of row 1, ..., row n) of one
    set partition realizing that tuple, block indices ordered by decreasing block
    sum (so block index j of the witness has sum tuple[j])."""
    res = defaultdict(dict)
    assign = []
    def rec(i, blocks):
        if i > n:
            key = tuple(sorted(blocks, reverse=True))
            d = res[len(blocks)]
            if key not in d:
                order = sorted(range(len(blocks)), key=lambda b: -blocks[b])
                rank = {b: j for j, b in enumerate(order)}
                d[key] = tuple(rank[b] for b in assign)
            return
        for b in range(len(blocks)):
            blocks[b] += i; assign.append(b); rec(i+1, blocks); assign.pop(); blocks[b] -= i
        if len(blocks) < n:
            blocks.append(i); assign.append(len(blocks)-1); rec(i+1, blocks)
            assign.pop(); blocks.pop()
    rec(1, [])
    return res

def partitions_upto(total, k, maxpart=None):
    """partitions of total into <= k parts, as sorted (desc) tuples padded with 0
    to length k."""
    if maxpart is None: maxpart = total
    if total == 0:
        yield (0,)*k; return
    if k == 0: return
    for p in range(min(total, maxpart), 0, -1):
        if p*k < total: break
        for rest in partitions_upto(total-p, k-1, p):
            yield (p,)+rest

def neighbors_seq(a):
    k = len(a)
    seen_i = set()
    for i in range(k):
        if a[i] == 0 or a[i] in seen_i: continue
        seen_i.add(a[i])
        seen_j = set()
        for j in range(k):
            if j == i or a[j] in seen_j: continue
            seen_j.add(a[j])
            b = list(a); b[i] -= 1; b[j] += 1
            yield tuple(sorted(b, reverse=True))

def bfs(sources, neighbors):
    """multi-source BFS; returns dist and root (nearest source) dicts."""
    dist = {s: 0 for s in sources}; root = {s: s for s in sources}
    q = deque(sources)
    while q:
        u = q.popleft()
        for v in neighbors(u):
            if v not in dist:
                dist[v] = dist[u]+1; root[v] = root[u]; q.append(v)
    return dist, root

def paint_seq(a, b):
    """describe the re-typings turning sorted a into sorted b (position-wise)."""
    los = [(f"color{i+1}(count {a[i]})", a[i]-b[i]) for i in range(len(a)) if a[i] > b[i]]
    gai = [(f"color{i+1}(count {a[i]})", b[i]-a[i]) for i in range(len(a)) if a[i] < b[i]]
    moves = []
    li = gi = 0
    los = [list(x) for x in los]; gai = [list(x) for x in gai]
    while li < len(los):
        m = min(los[li][1], gai[gi][1])
        moves.append(f"{m} tile(s) {los[li][0]} -> {gai[gi][0]}")
        los[li][1] -= m; gai[gi][1] -= m
        if los[li][1] == 0: li += 1
        if gai[gi][1] == 0: gi += 1
    return "; ".join(moves)

def solution_seq(witness, k):
    """row coloring of a realizable target with k slots, colors numbered by position
    in the ASCENDING target: witness block j (desc order, j < kk) -> color k-j."""
    return " ".join(f"{r+1}:{k-j}" for r, j in enumerate(witness))

def run_1d(NMAX, outdir):
    rows = []; summary = {}
    for n in range(3, NMAX+1):
        T = n*(n+1)//2
        bs = block_sum_multisets(n)
        for k in range(2, n+1):
            t0 = time.time()
            real = set(); wit = {}
            for kk in range(1, k+1):
                for t, wt in bs[kk].items():
                    real.add(t + (0,)*(k-kk)); wit[t + (0,)*(k-kk)] = wt
            nodes = list(partitions_upto(T, k))
            full = [t for t in real if t[-1] > 0]          # exactly k colors
            dist, root = bfs(full + [t for t in real if t[-1] == 0], neighbors_seq)
            dist2, _ = bfs(full, neighbors_seq)              # vanishing forbidden
            cnt = Counter(); nfeas = 0; ext = []
            for a in nodes:
                if a[-1] == 0: continue          # exactly k positive parts
                nfeas += 1
                d = dist[a]; cnt[d] += 1
                if d == 0 or d > DMAX_CSV: continue
                b = root[a]
                sol = solution_seq(wit[b], k)
                # check: rows of color c sum to the c-th entry of the ascending target
                ra = a[::-1]; rb = b[::-1]
                sums = [0]*k
                for r, j in enumerate(wit[b]): sums[k-1-j] += r+1
                assert tuple(sums) == rb, (a, b, sol)
                rows.append((n, k, " ".join(map(str, ra)), d, " ".join(map(str, rb)),
                             paint_seq(ra, rb), sol, int(b[-1] == 0), dist2[a]))
                ext.append((d, a, b))
            md = max(cnt)
            summary[(n, k)] = dict(feasible=nfeas, counts=dict(sorted(cnt.items())),
                                   maxd=md, extremal=[x for x in ext if x[0] == md][:3])
            print(f"1D n={n} k={k}: feasible={nfeas} impossible={nfeas-cnt[0]} "
                  f"dist={dict(sorted(cnt.items()))} ({time.time()-t0:.1f}s)", flush=True)
    with open(os.path.join(outdir, "impossible_sequences.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["n","k","sequence","d","target","paint","solution","color_vanishes","d_novanish"])
        w.writerows(rows)
    return summary

# ----------------------------------------------------------------- 2D --------

def realizable_matrices(n, k, m):
    """all A = X^T L Y over maps x:[n]->[k], y:[n]->[m] (classes may be empty)."""
    from itertools import product
    T = n*(n+1)//2
    # for each y, prefix counts v(i)_f = |C_f ∩ [i]|
    ys = []
    for y in product(range(m), repeat=n):
        v = []; c = [0]*m
        for i in range(n):
            c[y[i]] += 1; v.append(tuple(c))
        ys.append(v)
    res = set()
    for x in product(range(k), repeat=n):
        for v in ys:
            A = [[0]*m for _ in range(k)]
            for i in range(n):
                row = A[x[i]]; vi = v[i]
                for f in range(m): row[f] += vi[f]
            res.add(tuple(e for r in A for e in r))
    return res

def make_neighbors_mat(k, m):
    """one move = repaint one tile changing its color OR its figure, not both:
    a unit moves between cells of the same row (color) or the same column (figure).
    Changing both attributes of one tile therefore costs 2."""
    def nb(A):
        for i in range(k*m):
            if A[i] == 0: continue
            c, f = divmod(i, m)
            for f2 in range(m):
                if f2 != f:
                    b = list(A); b[i] -= 1; b[c*m+f2] += 1; yield tuple(b)
            for c2 in range(k):
                if c2 != c:
                    b = list(A); b[i] -= 1; b[c2*m+f] += 1; yield tuple(b)
    return nb

def compositions(total, parts):
    if parts == 1:
        yield (total,); return
    for p in range(total+1):
        for rest in compositions(total-p, parts-1):
            yield (p,)+rest

def is_feasible_mat(A, k, m):
    return all(any(A[c*m+f] for f in range(m)) for c in range(k)) and \
           all(any(A[c*m+f] for c in range(k)) for f in range(m))

def fmt_mat(A, k, m):
    return "[" + "; ".join(" ".join(str(A[c*m+f]) for f in range(m)) for c in range(k)) + "]"

def paint_mat(A, B, k, m):
    los = [[(i//m+1, i%m+1), A[i]-B[i]] for i in range(k*m) if A[i] > B[i]]
    gai = [[(i//m+1, i%m+1), B[i]-A[i]] for i in range(k*m) if A[i] < B[i]]
    moves = []; li = gi = 0
    while li < len(los):
        q = min(los[li][1], gai[gi][1])
        (c1,f1),(c2,f2) = los[li][0], gai[gi][0]
        moves.append(f"{q} tile(s) (color{c1},fig{f1}) -> (color{c2},fig{f2})")
        los[li][1] -= q; gai[gi][1] -= q
        if los[li][1] == 0: li += 1
        if gai[gi][1] == 0: gi += 1
    return "; ".join(moves)

def run_2d(k, m, nrange, outdir):
    rows = []; summary = {}
    for n in nrange:
        t0 = time.time(); T = n*(n+1)//2
        real = realizable_matrices(n, k, m)
        full = [A for A in real if is_feasible_mat(A, k, m)]
        nb = make_neighbors_mat(k, m)
        dist, root = bfs(full + [A for A in real if not is_feasible_mat(A, k, m)], nb)
        dist2, _ = bfs(full, nb)
        cnt = Counter(); nfeas = 0; nreal = 0; ext = []
        for A in compositions(T, k*m):
            if not is_feasible_mat(A, k, m): continue
            nfeas += 1; d = dist[A]; cnt[d] += 1
            if d == 0: nreal += 1; continue
            B = root[A]
            if d <= DMAX_CSV:
                rows.append((n, k, m, fmt_mat(A,k,m), d, fmt_mat(B,k,m), paint_mat(A,B,k,m),
                             int(not is_feasible_mat(B,k,m)), dist2[A]))
            ext.append((d, A, B))
        md = max(cnt)
        summary[n] = dict(feasible=nfeas, realizable=nreal, counts=dict(sorted(cnt.items())),
                          maxd=md, extremal=[(d, fmt_mat(A,k,m), fmt_mat(B,k,m)) for d,A,B in ext if d == md][:3])
        print(f"2D {k}x{m} n={n}: feasible={nfeas} realizable={nreal} "
              f"dist={dict(sorted(cnt.items()))} ({time.time()-t0:.1f}s)", flush=True)
    with open(os.path.join(outdir, f"impossible_matrices_{k}x{m}.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["n","k","m","matrix","d","target","paint","class_vanishes","d_novanish"])
        w.writerows(rows)
    return summary

# ------------------------------------------------------------- summary -------

def write_summary(s1, s22, s23, outdir, NMAX, NMAX_23):
    L = []
    L.append("# Catalog of impossible levels and their distance\n")
    L.append("Generated by `distance_catalog.py`. `d` = distance to realizability = number of "
             "repaints, where one repaint changes the color of a tile or (2D) its figure, not both. "
             "Targets allow a color/figure to vanish. The CSV files list the instances with "
             f"`d <= {DMAX_CSV}` with one nearest target each; the tables below cover all `d`. "
             "In `impossible_sequences.csv` sequences and targets are in ascending order, color c = "
             "c-th entry, and `solution` gives a winning row coloring of the target (`r:c` = row r "
             "gets color c); the tables below keep the descending convention of the notes.\n")
    L.append(f"## 1D sequences, 3 <= n <= {NMAX}, 2 <= k <= n\n")
    L.append("| n | k | feasible | impossible | d=1 | d=2 | d=3 | d=4 | d=5 | d=6 | d>=7 | max d | extremal example (a -> target) |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    tot = Counter(); totfeas = 0
    per_n = defaultdict(Counter)
    for (n, k), v in sorted(s1.items()):
        c = v["counts"]; imp = v["feasible"] - c.get(0, 0); totfeas += v["feasible"]
        for d, x in c.items():
            tot[d] += x; per_n[n][d] += x
        ex = v["extremal"][0] if v["extremal"] else None
        exs = f"({' '.join(map(str,ex[1]))}) -> ({' '.join(map(str,ex[2]))})" if ex else "-"
        L.append(f"| {n} | {k} | {v['feasible']} | {imp} | " +
                 " | ".join(str(c.get(d, 0)) for d in range(1, 7)) +
                 f" | {sum(x for d,x in c.items() if d>=7)} | {v['maxd']} | {exs} |")
    L.append("\n### 1D totals per n\n")
    L.append("| n | feasible | impossible | " + " | ".join(f"d={d}" for d in range(1, max(tot)+1)) + " |")
    L.append("|---|---|---|" + "---|"*max(tot))
    for n in sorted(per_n):
        c = per_n[n]; feas = sum(c.values())
        L.append(f"| {n} | {feas} | {feas-c.get(0,0)} | " + " | ".join(str(c.get(d,0)) for d in range(1, max(tot)+1)) + " |")
    L.append(f"| all | {totfeas} | {totfeas-tot[0]} | " + " | ".join(str(tot.get(d,0)) for d in range(1, max(tot)+1)) + " |")
    L.append("\n### 1D max d per (k, n)\n")
    ks = sorted({k for (_, k) in s1}); ns = sorted({n for (n, _) in s1})
    L.append("| k \\ n | " + " | ".join(map(str, ns)) + " |"); L.append("|---|" + "---|"*len(ns))
    for k in ks:
        L.append(f"| {k} | " + " | ".join(str(s1[(n,k)]["maxd"]) if (n,k) in s1 else "-" for n in ns) + " |")

    for label, s in (("2x2", s22), ("2x3 (3x2 by transposition)", s23)):
        if not s: continue
        L.append(f"\n## 2D matrices {label}\n")
        mx = max(v["maxd"] for v in s.values())
        L.append("| n | feasible | realizable | impossible | " + " | ".join(f"d={d}" for d in range(1, mx+1)) + " | max d | extremal example (A -> target) |")
        L.append("|---|---|---|---|" + "---|"*mx + "---|---|")
        for n, v in sorted(s.items()):
            c = v["counts"]; imp = v["feasible"] - v["realizable"]
            ex = v["extremal"][0]; exs = f"{ex[1]} -> {ex[2]}"
            L.append(f"| {n} | {v['feasible']} | {v['realizable']} | {imp} | " +
                     " | ".join(str(c.get(d,0)) for d in range(1, mx+1)) + f" | {v['maxd']} | {exs} |")
    with open(os.path.join(outdir, "SUMMARY.md"), "w") as f:
        f.write("\n".join(L) + "\n")

if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    NMAX_23 = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    DMAX_CSV = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog")
    os.makedirs(outdir, exist_ok=True)
    s1 = run_1d(NMAX, outdir)
    s22 = run_2d(2, 2, range(3, NMAX+1), outdir)
    s23 = run_2d(2, 3, range(3, NMAX_23+1), outdir)
    write_summary(s1, s22, s23, outdir, NMAX, NMAX_23)
    print("done; see", outdir)
