# Formula-learning network: inputs in rows (w, D, R, E, maxh, turns, divpairs, ones, tall), units +, x, safe /, square.
# Train with sparsity, cut small numbers, retrain, read the formula.
import numpy as np, autograd.numpy as anp
from autograd import grad
import sympy as sp
A=np.load('eql_data.npy'); rng0=np.random.default_rng(42); idx=rng0.permutation(len(A)); cut=int(.8*len(A))
Atr,Ate=A[idx[:cut]],A[idx[cut:]]; X=Atr[:,:9]; y=Atr[:,9]; Xt=Ate[:,:9]; yt=Ate[:,9]
names=['w','D','R','E','maxh','turns','divp','ones','tall']
rng=np.random.default_rng(0)
NI=9; nid,npr,ndv,nsq=3,2,1,1; NZ=nid+2*npr+2*ndv+nsq; NO=nid+npr+ndv+nsq
def unpack(th):
    W1=th[:NI*NZ].reshape(NZ,NI); b1=th[NI*NZ:NI*NZ+NZ]; o=NI*NZ+NZ
    W2=th[o:o+NO]; b2=th[o+NO]; return W1,b1,W2,b2
P=NI*NZ+NZ+NO+1
def forward(th,X,np_=anp):
    W1,b1,W2,b2=unpack(th); z=X@W1.T+b1; k=0; outs=[]
    for i in range(nid): outs.append(z[:,k]); k+=1
    for i in range(npr): outs.append(z[:,k]*z[:,k+1]); k+=2
    for i in range(ndv):
        den=z[:,k+1]; outs.append(np_.where(np_.abs(den)>0.1, z[:,k]/np_.where(np_.abs(den)>0.1,den,1.0), 0.0)); k+=2
    for i in range(nsq): outs.append(z[:,k]**2); k+=1
    H=np_.stack(outs,axis=1); return H@W2+b2
def loss(th,X,y,lam,mask):
    th=th*mask; pr=forward(th,X); return anp.mean((pr-y)**2)+lam*anp.sum(anp.abs(th))
g=grad(loss)
def train(th,mask,lam,steps):
    m=np.zeros(P); v=np.zeros(P); lr=0.01
    for t in range(1,steps+1):
        gr=g(th,X,y,lam,mask); m=0.9*m+0.1*gr; v=0.999*v+0.001*gr*gr
        th=th-lr*(m/(1-0.9**t))/(np.sqrt(v/(1-0.999**t))+1e-8)
    return th*mask
best=None
LAM=float(__import__('sys').argv[1])
for seed in range(4):
    rng=np.random.default_rng(seed); th=rng.normal(0,0.3,P); mask=np.ones(P)
    th=train(th,mask,LAM,2500); mask=(np.abs(th)>0.1).astype(float); th=train(th,mask,0,1500)
    pr=forward(th,Xt,np); acc=np.mean(np.round(pr)==yt); n=int(mask.sum())
    print(f'попытка {seed}: на ПРОВЕРОЧНЫХ точных {acc:.1%}, ненулевых чисел {n}',flush=True)
    if best is None or (acc,-n)>(best[0],-int(best[2].sum())): best=(acc,th,mask)
acc,th,mask=best
base=np.mean((np.where(Xt[:,0]>1,1,0)+Xt[:,2])==yt)
print(f'\nлучшая: {acc:.1%} точных ответов; для сравнения формула [w≥2]+R даёт {base:.1%}')
W1,b1,W2,b2=unpack(th); s=sp.symbols(names); z=[sum(sp.Float(round(W1[j,i],3))*s[i] for i in range(NI) if abs(W1[j,i])>1e-9)+sp.Float(round(b1[j],3)) for j in range(NZ)]
k=0; outs=[]
for i in range(nid): outs.append(z[k]); k+=1
for i in range(npr): outs.append(z[k]*z[k+1]); k+=2
for i in range(ndv):
    den=z[k+1]
    outs.append(sp.Integer(0) if (den.is_number and abs(float(den))<=0.1) else z[k]/den); k+=2
for i in range(nsq): outs.append(z[k]**2); k+=1
expr=sum(sp.Float(round(W2[j],3))*outs[j] for j in range(NO) if abs(W2[j])>1e-9)+sp.Float(round(b2,3))
print('формула:',sp.nsimplify(sp.expand(expr),tolerance=0.01,rational=False))
