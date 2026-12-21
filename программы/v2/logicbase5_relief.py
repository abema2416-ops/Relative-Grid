exec(open('logicbase5.py').read().split("if __name__=='__main__':")[0])
A=np.load('eql_data.npy'); r=np.random.default_rng(42); idx=r.permutation(len(A)); c=int(.8*len(A))
names=['w','D','R','E','maxh','turns','divp','ones','tall']
T=Task(names,A); TR,TE=A[idx[:c]],A[idx[c:]]
base=np.mean((np.where(TE[:,0]>1,1,0)+TE[:,2])==TE[:,-1])
b=solve(T,TR,TE,rounds=3,corr=3)
print(f'ℓ рельефов: на невиданных {fit(b,T,TE,TE[:,-1]):.1%} (старая [w≥2]+R — {base:.1%}) | формула: {show(expand(b))}')
