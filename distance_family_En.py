from distance_bfs import distance, n_realizable
import sys, time
def En(n):
    s=3*n-3
    if s%2: u,v=(s+1)//2,(s-1)//2
    else: u,v=s//2+1,s//2-1
    return (u,v)+tuple(range(n-3,0,-1))
if __name__=="__main__":
    for n in range(7,15):
      E=En(n); assert sum(E)==n*(n+1)//2
      t0=time.time()
      d,B=distance(E,n,maxd=4)
      print(n, E, "dist=",d, "nearest=",B, f"({time.time()-t0:.0f}s)"); sys.stdout.flush()
