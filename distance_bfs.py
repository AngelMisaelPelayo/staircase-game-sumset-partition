import sys
from functools import lru_cache

def n_realizable(seq, n):
    """exact: partition [n] into blocks with sums = entries of seq (zeros dropped)."""
    parts=tuple(sorted((x for x in seq if x>0), reverse=True))
    if sum(parts)!=n*(n+1)//2: return False
    @lru_cache(maxsize=None)
    def rec(rem, e):
        if e==0: return all(r==0 for r in rem)
        seen=set()
        for i,r in enumerate(rem):
            if r>=e and r not in seen:
                seen.add(r)
                new=list(rem); new[i]=r-e
                if rec(tuple(sorted(new,reverse=True)), e-1): return True
        return False
    return rec(parts, n)

def distance(seq, n, maxd=4, allow_vanish=True):
    """min #tile changes to reach an n-realizable multiset (BFS over unit moves)."""
    start=tuple(sorted(seq,reverse=True))
    if n_realizable(start,n): return 0, start
    frontier={start}; seen={start}
    for d in range(1, maxd+1):
        nxt=set()
        for a in frontier:
            k=len(a)
            for i in range(k):
                if a[i]==0: continue
                for j in range(k):
                    if i==j: continue
                    b=list(a); b[i]-=1; b[j]+=1
                    if b[i]==0 and not allow_vanish: continue
                    b=tuple(sorted(b,reverse=True))
                    if b in seen: continue
                    seen.add(b); nxt.add(b)
        for b in nxt:
            if n_realizable(b,n): return d, b
        frontier=nxt
    return None, None

def Dn(n): return (n+2, n+1) + tuple(range(n-2, 4, -1)) + (3,2,1)
def On(n):
    s=n//2; return (s*s-s-1, n+1) + tuple(range(n-1, 0, -2))

if __name__=="__main__":
    print("sanity vs brute force:")
    for seq,n in [((1,2,3,7,8),6),((11,10,5,4,3,2,1),8),((14,13,7,6,5,4,3,2,1),10),((28,17,16,8,7,6,5,4),13),((26,16,15,6,5,4,3,2,1),12)]:
        print(seq, n, "vanish-allowed:", distance(seq,n), " exact-k:", distance(seq,n,allow_vanish=False)); sys.stdout.flush()
    print("D_n:")
    for n in range(6, 19):
        D=Dn(n); assert sum(D)==n*(n+1)//2, (n,D)
        print(n, D, distance(D,n), distance(D,n,allow_vanish=False)); sys.stdout.flush()
    print("O_n:")
    for n in range(8, 19, 2):
        O=On(n); assert sum(O)==n*(n+1)//2, (n,O)
        print(n, O, distance(O,n), distance(O,n,allow_vanish=False)); sys.stdout.flush()
