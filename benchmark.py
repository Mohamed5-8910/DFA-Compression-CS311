import csv, time, statistics, platform
from dfa import *

def main():
    print(platform.python_version(),platform.platform())
    with open('benchmark_results.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['states','method','median_ms','candidate_edges','stored_transitions','original_transitions','equivalent'])
        for n in (50,100,200,400,800):
            d=synthetic(n)
            for mode in (False,True):
                times=[]
                for _ in range(3):
                    start=time.perf_counter(); c=compress(d,mode,k=2,r=16); times.append((time.perf_counter()-start)*1000)
                row=[n,'Sparse-D2FA' if mode else 'D2FA',round(statistics.median(times),3),c.edges,c.size,n*len(d.alphabet),verify(d,c)]
                w.writerow(row); print(row)
if __name__=='__main__': main()
