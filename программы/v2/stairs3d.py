# 3D: plate n x n (2 stretches), then ANY subset of its cells sideways x2 (every cell is at t=0) -> n heights in 3 actions.
exec(open('shapes.py').read().split("F={'круг'")[0])
for n in (3,5,10,40):
    s=({(0,0,0)},set())
    s=stretch(*s,{(0,0,0)},1,1,0,n); s=stretch(*s,set(s[0]),2,1,0,n)
    G={(0,y,z) for _,y,z in s[0] if z<=y}; s=stretch(*s,G,0,1,0,2)
    C=s[0]; col={}
    for x,y,z in C: col.setdefault((x,y),set()).add(z)
    relief=all(v==set(range(len(v))) for v in col.values())
    print('n =',n,'| 3 действия | разных высот',len({len(v) for v in col.values()}),'| рельеф:',relief,'| все швы склеены:',s[1]==glue_all(C))
