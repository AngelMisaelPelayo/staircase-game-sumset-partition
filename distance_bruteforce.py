import itertools, sys
from functools import lru_cache

def set_partitions_sums(n, kmax):
    """sorted tuples of block sums (padded with 0 to length kmax) over all partitions of [n] into <= kmax blocks"""
    res=set()
    def rec(i, blocks):
        if i>n:
            t=tuple(sorted(blocks,reverse=True))+(0,)*(kmax-len(blocks))
            res.add(t); return
        for b in range(len(blocks)):
            blocks[b]+=i; rec(i+1,blocks); blocks[b]-=i
        if len(blocks)<kmax:
            blocks.append(i); rec(i+1,blocks); blocks.pop()
    rec(1,[])
    return res

def partitions_exact(total, k, maxpart=None):
    """partitions of total into exactly k positive parts, sorted decreasing"""
    if maxpart is None: maxpart=total
    if k==0:
        if total==0: yield ()
        return
    for p in range(min(total-(k-1), maxpart), 0, -1):
        if p*k < total: break
        for rest in partitions_exact(total-p, k-1, p):
            yield (p,)+rest

if __name__=="__main__":
    for n in range(4, 11):
      T=n*(n+1)//2
      for k in range(3,6):
          real=set_partitions_sums(n,k)
          best=0; arg=[]; bestd=0; argd=[]
          cnt=0; nonreal=0
          for a in partitions_exact(T,k):
              cnt+=1
              if a+(0,)*0 in real: continue
              nonreal+=1
              d=min(sum(abs(x-y) for x,y in zip(a,b))//2 for b in real)
              if d>best: best=d; arg=[a]
              elif d==best: arg.append(a)
              if len(set(a))==k:
                  if d>bestd: bestd=d; argd=[a]
                  elif d==bestd: argd.append(a)
          print(f"n={n} k={k}: feasible={cnt} nonreal={nonreal} maxdist={best} e.g. {arg[:3]} | distinct-parts maxdist={bestd} e.g. {argd[:3]}")
      sys.stdout.flush()
