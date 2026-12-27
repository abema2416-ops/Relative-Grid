import sys, time
exec(open('kents.py').read().split("if __name__")[0])
for N in map(int, sys.argv[1:]):
    t=time.time(); sols=enum(N,5,20); print(N, len(sols), round(time.time()-t,1), flush=True)
