import sys
exec(open('gschur.py').read().split("if __name__")[0])
def S(ts, start, lim):
    N = start
    while True:
        ok, col, ncl, t = timed(N, ts, lim)
        if ok is None: return None, N
        if not ok: return N, None
        N += 1
if __name__ == '__main__':
    lim = float(sys.argv[1])
    for c in sys.argv[2:]:
        ts, start = c.split(':'); ts = tuple(map(int, ts.split(','))); v, stuck = S(ts, int(start), lim)
        print(f'S({len(ts)};{",".join(map(str,ts))}) = {v}' if v else f'S({len(ts)};{ts}): не успел на N={stuck}', flush=True)
