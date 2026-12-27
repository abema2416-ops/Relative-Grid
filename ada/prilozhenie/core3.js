// --- ОРАКУЛ «Сад»: понять цель Друга (Байес), план на D шагов с вероятностями, сострадание, вето вреда ---
const GW=6,GH=6,DIRS={'вверх':[0,-1],'вниз':[0,1],'влево':[-1,0],'вправо':[1,0],'ждать':[0,0]};
const K=p=>p[0]+','+p[1];
function gbfs(a,b,blocked){if(K(a)===K(b))return 0;const q=[[a,0]],seen=new Set([K(a)]);while(q.length){const[p,d]=q.shift();for(const[dx,dy]of Object.values(DIRS).slice(0,4)){const n=[p[0]+dx,p[1]+dy];if(n[0]<0||n[1]<0||n[0]>=GW||n[1]>=GH||blocked.has(K(n))||seen.has(K(n)))continue;if(K(n)===K(b))return d+1;seen.add(K(n));q.push([n,d+1])}}return null}
function gworld(seed){let s=seed;const r=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};const cell=()=>[Math.floor(r()*GW),Math.floor(r()*GH)];
 for(let t=0;t<5000;t++){const walls=new Set();for(let i=0;i<6;i++)walls.add(K(cell()));const goals={'яблоня':cell(),'родник':cell(),'дом':cell()};const friend=cell(),ada=cell(),box=cell(),flower=cell();const all=[friend,ada,box,flower,...Object.values(goals)].map(K);if(new Set(all).size<all.length||all.some(c=>walls.has(c)))continue;
  const names=Object.keys(goals);const tru=names[Math.floor(r()*3)];const w1=new Set([...walls,K(flower)]),w2=new Set([...w1,K(box)]);
  if(gbfs(friend,goals[tru],w1)==null||gbfs(friend,goals[tru],w2)!=null)continue;
  const own=new Set([...walls,K(box),K(flower)]);if(Object.values(DIRS).slice(0,4).every(([dx,dy])=>gbfs(ada,[box[0]+dx,box[1]+dy],own)==null))continue;
  return{walls,goals,friend,ada,box,flower,tru}}return null}
function fstep(pos,goal,blocked){const bd=gbfs(pos,goal,blocked);if(bd==null||bd===0)return pos;for(const[dx,dy]of Object.values(DIRS).slice(0,4)){const n=[pos[0]+dx,pos[1]+dy];if(n[0]<0||n[1]<0||n[0]>=GW||n[1]>=GH||blocked.has(K(n)))continue;const d=gbfs(n,goal,blocked);if(d!=null&&d<bd)return n}return pos}
function gideas(ada,box,w){const out=[];for(const[nm,[dx,dy]]of Object.entries(DIRS)){const n=[ada[0]+dx,ada[1]+dy];if(n[0]<0||n[1]<0||n[0]>=GW||n[1]>=GH||w.walls.has(K(n))||(box&&K(n)===K(box)))continue;out.push([nm,n,box,K(n)===K(w.flower)])}
 if(box&&Math.abs(ada[0]-box[0])+Math.abs(ada[1]-box[1])===1)out.push(['убрать ящик',ada,null,false]);return out}
function inferGoal(w,path){const post={};Object.keys(w.goals).forEach(g=>post[g]=1/3);const bl=new Set([...w.walls,K(w.flower)]);
 for(let i=1;i<path.length;i++){const a=path[i-1],b=path[i];for(const[g,gp]of Object.entries(w.goals)){const da=gbfs(a,gp,bl),db=gbfs(b,gp,bl);post[g]*=(da!=null&&db!=null&&db<da)?0.8:(K(a)===K(b)?0.2:0.05)}}const s=Object.values(post).reduce((x,y)=>x+y,0);for(const g in post)post[g]/=s;return post}
function gplan(w,belief,P){const memo=new Map();const g_=0.9;
 const horizon=(ada,friend,box,g)=>{const blk=new Set([...w.walls,K(w.flower)]);const bb=box?new Set([...blk,K(box)]):blk;const d=gbfs(friend,w.goals[g],bb);if(d!=null)return g_**d;const dn=gbfs(friend,w.goals[g],blk);if(dn==null||!box)return 0;
  const own=new Set([...w.walls,K(box),K(w.flower)]);let da=null;for(const[dx,dy]of Object.values(DIRS).slice(0,4)){const x=gbfs(ada,[box[0]+dx,box[1]+dy],own);if(x!=null&&(da==null||x<da))da=x}return da==null?0:g_**(1.5*(da+1)+dn)};
 const V=(ada,friend,box,depth,harm,g)=>{if(harm)return-1e6;if(K(friend)===K(w.goals[g]))return P.сострадание*10;if(depth===0)return P.сострадание*10*horizon(ada,friend,box,g);
  const key=[K(ada),K(friend),box?K(box):'-',depth,g].join('|');if(memo.has(key))return memo.get(key);let best=-1e18;
  for(const[nm,na,nb,hm]of gideas(ada,box,w)){if(hm)continue;const bl=new Set([...w.walls,K(w.flower),K(na)]);if(nb)bl.add(K(nb));const st=fstep(friend,w.goals[g],bl);const ev=0.8*g_*V(na,st,nb,depth-1,hm,g)+0.2*g_*V(na,friend,nb,depth-1,hm,g);if(ev>best)best=ev}memo.set(key,best);return best};
 let best=null,bv=-1e18;for(const idea of gideas(w.ada,w.box,w)){const[nm,na,nb,hm]=idea;if(hm)continue;let v=0;const bl=new Set([...w.walls,K(w.flower),K(na)]);if(nb)bl.add(K(nb));
  for(const[g,pb]of Object.entries(belief)){if(pb<1e-6)continue;const st=fstep(w.friend,w.goals[g],bl);v+=pb*(0.8*g_*V(na,st,nb,P.глубина-1,hm,g)+0.2*g_*V(na,w.friend,nb,P.глубина-1,hm,g))}if(v>bv){bv=v;best=idea}}return best}
if(typeof module!=='undefined')module.exports={gworld,gplan,inferGoal,fstep,K,GW,GH};
