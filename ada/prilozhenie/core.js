// ===== АДВ: облегчённое ядро для браузера. Четыре исхода, проверка на невиданных, объяснение. =====
const gcd=(a,b)=>{a=a<0n?-a:a;b=b<0n?-b:b;while(b){[a,b]=[b,a%b]}return a};
class Q{constructor(n,d=1n){n=BigInt(n);d=BigInt(d);if(d<0n){n=-n;d=-d}const g=gcd(n,d)||1n;this.n=n/g;this.d=d/g}
 add(o){return new Q(this.n*o.d+o.n*this.d,this.d*o.d)} sub(o){return new Q(this.n*o.d-o.n*this.d,this.d*o.d)}
 mul(o){return new Q(this.n*o.n,this.d*o.d)} div(o){return new Q(this.n*o.d,this.d*o.n)} isZ(){return this.n===0n}
 isInt(){return this.d===1n} toString(){return this.d===1n?String(this.n):`${this.n}/${this.d}`}}
const q=x=>x instanceof Q?x:new Q(x);
// --- РЯД ---
function periodic(x){for(let p=1;p<=Math.min(8,Math.floor(x.length/3));p++){if(x.every((v,i)=>i<p||v===x[i-p]))return{p,f:n=>x[n%p],txt:`повторяется с периодом ${p}: ${x.slice(0,p).join(', ')}`,par:p}}return null}
function poly(x){let rows=[x.map(BigInt)],k=0;while(k<6){const r=rows[rows.length-1];if(r.length<3)return null;if(r.every(v=>v===r[0]))break;rows.push(r.slice(1).map((v,i)=>v-r[i]));k++}
 if(k>=6)return null;const deg=rows.length-1;const first=rows.map(r=>r[0]);
 const f=n=>{let s=0n,c=1n;for(let j=0;j<=deg;j++){s+=first[j]*c;c=c*BigInt(n-j)/BigInt(j+1)}return s};
 return{f,par:deg+1,txt:deg===0?`все числа равны ${x[0]}`:`многочлен степени ${deg} (разности на ${deg}-м шаге постоянны: ${rows[deg][0]})`}}
function bm(x){x=x.map(q);let C=[q(1)],B=[q(1)],L=0,m=1,b=q(1);
 for(let i=0;i<x.length;i++){let d=x[i];for(let j=1;j<=L;j++)d=d.add(C[j].mul(x[i-j]));if(d.isZ()){m++;continue}
  const T=C.slice(),coef=d.div(b);while(C.length<B.length+m)C.push(q(0));for(let j=0;j<B.length;j++)C[j+m]=C[j+m].sub(coef.mul(B[j]));
  if(2*L<=i){L=i+1-L;B=T;b=d;m=1}else m++}
 return C.slice(1,L+1).map(c=>q(0).sub(c))}
function linear(x){const c=bm(x);const d=c.length;if(!d||2*d+2>x.length)return null;
 const f=(n,base)=>{const a=base.map(BigInt);while(a.length<=n){let s=new Q(0);for(let j=0;j<d;j++)s=s.add(c[j].mul(q(a[a.length-1-j])));if(!s.isInt())return null;a.push(s.n)}return a[n]};
 return{f,par:d,txt:'a(n) = '+c.map((k,j)=>k.isZ()?'':`${k}·a(n−${j+1})`).filter(Boolean).join(' + '),rec:true}}
function nullspace(M,nc){M=M.map(r=>r.slice());const piv=[];let r=0;for(let c=0;c<nc&&r<M.length;c++){let p=-1;for(let i=r;i<M.length;i++)if(!M[i][c].isZ()){p=i;break}if(p<0)continue;[M[r],M[p]]=[M[p],M[r]];const inv=q(1).div(M[r][c]);M[r]=M[r].map(v=>v.mul(inv));for(let i=0;i<M.length;i++)if(i!==r&&!M[i][c].isZ()){const f=M[i][c];M[i]=M[i].map((v,j)=>v.sub(f.mul(M[r][j])))}piv.push(c);r++}
 const free=[...Array(nc).keys()].filter(c=>!piv.includes(c));if(!free.length)return null;const v=Array(nc).fill(q(0));v[free[0]]=q(1);piv.forEach((c,i)=>v[c]=q(0).sub(M[i][free[0]]));return v}
function holo(x){for(const r of[1,2])for(const deg of[0,1,2]){const nc=(r+1)*(deg+1);const rows=[];for(let n=r;n<x.length;n++){const row=[];for(let i=0;i<=r;i++)for(let k=0;k<=deg;k++)row.push(q(BigInt(x[n-i])*BigInt(n)**BigInt(k)));rows.push(row)}
  if(rows.length<nc+2)continue;const v=nullspace(rows,nc);if(!v)continue;const P=[...Array(r+1).keys()].map(i=>v.slice(i*(deg+1),(i+1)*(deg+1)));if(P[0].every(c=>c.isZ()))continue;
  const pv=(p,n)=>p.reduce((s,c,k)=>s.add(c.mul(q(BigInt(n)**BigInt(k)))),q(0));
  const f=(n,base)=>{const a=base.map(q);while(a.length<=n){const m=a.length;const p0=pv(P[0],m);if(p0.isZ())return null;let s=q(0);for(let i=1;i<=r;i++)s=s.add(pv(P[i],m).mul(a[m-i]));const val=q(0).sub(s).div(p0);if(!val.isInt())return null;a.push(val)}return a[n].n};
  return{f,par:nc-1,txt:`закон, где множители зависят от n (порядок ${r}, степень ${deg})`,rec:true}}return null}
function solveSeq(x){
 if(x.length<6)return{исход:4,ответ:'нужно хотя бы 6 чисел',проверка:''};
 const hold=Math.max(2,Math.floor(x.length/4)),seen=x.slice(0,x.length-hold);
 const tried=[];
 for(const [nm,fn] of [['период',periodic],['многочлен',poly],['линейный закон',linear],['закон с множителями от n',holo]]){
  const h=fn(seen);if(!h){tried.push(nm+': не подходит');continue}
  if(h.par>=seen.length-1){tried.push(nm+': подгонка (параметров слишком много)');continue}
  const get=n=>{try{const v=h.rec?h.f(n,seen.slice(0,Math.max(h.par,2)+1).length?seen:seen):h.f(n);return v==null?null:BigInt(v)}catch(e){return null}};
  const ok=x.every((v,i)=>get(i)===BigInt(v));
  if(!ok){tried.push(nm+': объясняет видимые, но ошибся на скрытых — отвергнут');continue}
  const next=[];for(let i=x.length;i<x.length+5;i++)next.push(String(get(i)));
  return{исход:2,ответ:h.txt,дальше:next,проверка:`нашла по первым ${seen.length} числам, проверила на ${hold} скрытых — сошлось`,путь:tried.concat([nm+': ✔'])}}
 return{исход:4,ответ:'закона этих видов нет — угадывать запрещено',проверка:'',путь:tried}}
// --- ТЕКСТОВЫЕ ЗАДАЧИ (без знания языка: числа, имена, все смыслы, выбор по данным) ---
const HINTS={'+':/больше|more|ko.?p|mehr|plus|más|più|mais|fazla|көп|więcej|více|meer|fler|enemmän|több|zyada|zaidi/i,'-':/меньше|fewer|less|kam|weniger|moins|menos|meno|az\b|mniej|méně|minder|färre|vähemmän|kevesebb/i,'×':/раз|times|marta|mal\b|fois|veces|volte|vezes|kat\b|есе|razy|krát|keer|gånger|kertaa|szor|szer|guna|mara/i,'Σ':/вместе|together|total|jami|zusammen|insgesamt|ensemble|juntos|insieme|toplam|барлығы|razem|dohromady|samen|tillsammans|yhteensä|összesen|bersama|pamoja|всего/i};
function solveLin(eqs,vars){// eqs: [{c:{v:Q},k:Q}] Σc·v = k
 const n=vars.length;const M=eqs.map(e=>vars.map(v=>e.c[v]||q(0)).concat([e.k]));let r=0;const piv=[];
 for(let c=0;c<n;c++){let p=-1;for(let i=r;i<M.length;i++)if(!M[i][c].isZ()){p=i;break}if(p<0)continue;[M[r],M[p]]=[M[p],M[r]];const inv=q(1).div(M[r][c]);M[r]=M[r].map(v=>v.mul(inv));for(let i=0;i<M.length;i++)if(i!==r&&!M[i][c].isZ()){const f=M[i][c];M[i]=M[i].map((v,j)=>v.sub(f.mul(M[r][j])))}piv.push(c);r++}
 for(let i=r;i<M.length;i++)if(!M[i][n].isZ())return'нет';if(piv.length<n)return'много';const s={};piv.forEach((c,i)=>s[vars[c]]=M[i][n]);return s}
function solveText(text){
 const S=text.split(/(?<=[.?!؟。？])\s*/).map(s=>s.trim()).filter(Boolean);
 const toks=S.map(s=>s.match(/\d+|[^\s\d.,!?;:()"«»—–-]+/gu)||[]);const st=w=>w.toLowerCase().slice(0,3);
 const counted=new Set();toks.forEach(t=>t.forEach((w,i)=>{if(/^\d+$/.test(w)&&t[i+1])counted.add(st(t[i+1]))}));
 const cnt={},inner=new Set();toks.forEach(t=>{const seen=new Set();t.forEach((w,i)=>{if(/^\p{Lu}/u.test(w)&&w.length>1){seen.add(st(w));if(i>0)inner.add(st(w))}});seen.forEach(k=>cnt[k]=(cnt[k]||0)+1)});
 const display={};toks.flat().forEach(w=>{if(/^\p{Lu}/u.test(w))display[st(w)]=display[st(w)]||w});
 const names=Object.keys(cnt).filter(k=>(inner.has(k)||cnt[k]>=2)&&!counted.has(k));
 if(!names.length)return{исход:4,ответ:'не нашла имён (нужны имена с большой буквы)'};
 const sent=S.map((s,i)=>{const nums=toks[i].filter(w=>/^\d+$/.test(w)).map(Number);const nm=[];toks[i].forEach(w=>{const k=st(w);if(names.includes(k)&&!nm.includes(k))nm.push(k)});return{s,nums,nm,q:/[?？؟]\s*$/.test(s)||(!nums.length&&nm.length)}});
 const mean=x=>{if(x.q)return x.nm.length?x.nm.map(a=>({t:'?',a})):[];if(x.nums.length!==1)return[];const n=x.nums[0];
  if(x.nm.length>=2){const[a,b]=x.nm;return[{t:'+',a,b,n,big1:1},{t:'+',a:b,b:a,n,big1:0},{t:'×',a,b,n,big1:1},{t:'×',a:b,b:a,n,big1:0},{t:'Σ',n}]}
  if(x.nm.length===1)return[{t:'=',a:x.nm[0],n},{t:'Σ',n}];return[{t:'Σ',n}]};
 const M=sent.map(mean);if(M.some(m=>!m.length))return{исход:4,ответ:'у какой-то фразы нет смысла (нет числа, и это не вопрос)'};
 const res=[];const rec=(i,acc)=>{if(i===M.length){res.push(acc.slice());return}for(const m of M[i]){acc.push(m);rec(i+1,acc);acc.pop()}};rec(0,[]);
 const surv=[];for(const combo of res){const ask=combo.find(m=>m.t==='?');if(!ask)continue;const eqs=[];
  for(const m of combo){if(m.t==='+')eqs.push({c:{[m.a]:q(1),[m.b]:q(-1)},k:q(m.n)});if(m.t==='×')eqs.push({c:{[m.a]:q(1),[m.b]:q(-m.n)},k:q(0)});if(m.t==='=')eqs.push({c:{[m.a]:q(1)},k:q(m.n)});if(m.t==='Σ'){const c={};names.forEach(v=>c[v]=q(1));eqs.push({c,k:q(m.n)})}}
  const s=solveLin(eqs,names);if(typeof s!=='object')continue;if(Object.values(s).some(v=>!v.isInt()||v.n<0n))continue;
  let sc=0;combo.forEach((m,i)=>{const h=sent[i].s;if(m.t==='+'&&HINTS['+'].test(h)&&m.big1)sc+=2;if(m.t==='+'&&HINTS['-'].test(h)&&!m.big1)sc+=2;if(m.t==='×'&&HINTS['×'].test(h)&&m.big1)sc+=2;if(m.t==='Σ'&&HINTS['Σ'].test(h))sc+=1;if(m.t==='+'&&HINTS['×'].test(h))sc-=3});
  surv.push({sc,ans:s[ask.a].n,who:ask.a,combo})}
 if(!surv.length)return{исход:3,ответ:'ни один смысл не даёт целого неотрицательного ответа — у задачи нет решения в целых предметах'};
 surv.sort((a,b)=>b.sc-a.sc);const all=[...new Set(surv.map(s=>String(s.ans)))];const top=surv.filter(s=>s.sc===surv[0].sc);const topA=[...new Set(top.map(s=>String(s.ans)))];
 const who=display[surv[0].who]||surv[0].who;
 const expl=surv[0].combo.filter(m=>m.t!=='?').map(m=>m.t==='+'?`${display[m.a]||m.a} = ${display[m.b]||m.b} + ${m.n}`:m.t==='×'?`${display[m.a]||m.a} = ${m.n}·${display[m.b]||m.b}`:m.t==='='?`${display[m.a]||m.a} = ${m.n}`:`сумма всех = ${m.n}`);
 if(topA.length===1)return{исход:2,ответ:`${who}: ${topA[0]}`,проверка:`смыслов проверено ${res.length}, выжило по данным ${surv.length}; слова-подсказки выбрали один`,путь:expl,другие:all};
 return{исход:2,ответ:`несколько смыслов: ${topA.join(', ')} — данных не хватает, нужен человек`,путь:expl,другие:all}}
// --- УРАВНЕНИЯ (линейные) ---
function parseSide(s){const c={};let k=q(0);s=s.replace(/\s+/g,'').replace(/−/g,'-');if(!/^[+-]/.test(s))s='+'+s;
 const terms=s.match(/[+-][^+-]+/g)||[];for(const term of terms){const sign=term[0]==='-'?-1n:1n;const m=term.slice(1).match(/^(\d+(?:\/\d+)?)?\*?([a-zа-яё]\w*)?$/i);
  if(!m||(!m[1]&&!m[2]))throw new Error('не понимаю «'+term+'»');const co=(m[1]||'1').split('/');const val=new Q(BigInt(co[0])*sign,BigInt(co[1]||1));
  if(m[2])c[m[2]]=(c[m[2]]||q(0)).add(val);else k=k.add(val)}return{c,k}}
function solveEq(text){const lines=text.split(/[\n;,]+/).map(s=>s.trim()).filter(Boolean);const eqs=[];const vars=new Set();
 try{for(const l of lines){const[a,b]=l.split('=');if(b===undefined)throw new Error('нет знака «=» в «'+l+'»');const L=parseSide(a),R=parseSide(b);const c={};for(const[v,x]of Object.entries(L.c)){c[v]=(c[v]||q(0)).add(x);vars.add(v)}for(const[v,x]of Object.entries(R.c)){c[v]=(c[v]||q(0)).sub(x);vars.add(v)}eqs.push({c,k:R.k.sub(L.k),src:l})}}catch(e){return{исход:4,ответ:e.message+' (понимаю только уравнения первой степени)'}}
 const V=[...vars].sort();const s=solveLin(eqs,V);if(s==='нет')return{исход:3,ответ:'решений нет: уравнения противоречат друг другу',проверка:'доказано исключением неизвестных'};
 if(s==='много')return{исход:2,ответ:'решений бесконечно много: уравнений не хватает',проверка:''};
 const ok=eqs.every(e=>V.reduce((acc,v)=>acc.add((e.c[v]||q(0)).mul(s[v])),q(0)).sub(e.k).isZ());
 return{исход:ok?1:4,ответ:V.map(v=>`${v} = ${s[v]}`).join(', '),проверка:ok?'каждое решение подставлено обратно — тождество (доказано)':'подстановка не сошлась'}}
// --- ВЕРОЯТНОСТЬ ---
function solveProb(k,sides,op,target){let total=0,good=0;const rec=(i,s)=>{if(i===k){total++;if({'=':s===target,'≥':s>=target,'≤':s<=target}[op])good++;return}for(let f=1;f<=sides;f++)rec(i+1,s+f)};if(sides**k>2e6)return{исход:4,ответ:'слишком много исходов для телефона'};rec(0,0);
 const p=new Q(good,total);let mc=0;const N=100000;for(let t=0;t<N;t++){let s=0;for(let i=0;i<k;i++)s+=1+Math.floor(Math.random()*sides);if({'=':s===target,'≥':s>=target,'≤':s<=target}[op])mc++}
 const pf=good/total,ok=Math.abs(mc/N-pf)<4*Math.sqrt(pf*(1-pf)/N)+1e-9;
 return{исход:ok?1:4,ответ:`вероятность = ${p} ≈ ${pf.toFixed(4)}`,проверка:`точный перебор всех ${total} исходов (доказано); моделирование ${N} бросков дало ${(mc/N).toFixed(4)}`}}
// --- ЗАКОН ПО ИЗМЕРЕНИЯМ ---
function solveLaw(pairs,tol=0.03){if(pairs.length<4)return{исход:4,ответ:'нужно хотя бы 4 измерения'};const hid=pairs.slice(-2),vis=pairs.slice(0,-2);const cands=[];
 if(vis.every(([x,y])=>x>0&&y>0)){const X=vis.map(p=>Math.log(p[0])),Y=vis.map(p=>Math.log(p[1]));const mx=X.reduce((a,b)=>a+b)/X.length,my=Y.reduce((a,b)=>a+b)/Y.length;const b=X.reduce((s,x,i)=>s+(x-mx)*(Y[i]-my),0)/X.reduce((s,x)=>s+(x-mx)**2,0);const p=Math.round(b*4)/4;const k=Math.exp(my-p*mx);cands.push({f:x=>k*x**p,txt:`y = ${k.toPrecision(4)}·x^${p}`})}
 if(vis.every(([x,y])=>y>0)){const X=vis.map(p=>p[0]),Y=vis.map(p=>Math.log(p[1]));const mx=X.reduce((a,b)=>a+b)/X.length,my=Y.reduce((a,b)=>a+b)/Y.length;const b=X.reduce((s,x,i)=>s+(x-mx)*(Y[i]-my),0)/X.reduce((s,x)=>s+(x-mx)**2,0);const A=Math.exp(my-b*mx);cands.push({f:x=>A*Math.exp(b*x),txt:`y = ${A.toPrecision(4)}·e^(${b.toPrecision(4)}·x)`})}
 {const X=vis.map(p=>p[0]),Y=vis.map(p=>p[1]);const mx=X.reduce((a,b)=>a+b)/X.length,my=Y.reduce((a,b)=>a+b)/Y.length;const b=X.reduce((s,x,i)=>s+(x-mx)*(Y[i]-my),0)/X.reduce((s,x)=>s+(x-mx)**2,0);const a=my-b*mx;cands.push({f:x=>a+b*x,txt:`y = ${a.toPrecision(4)} + ${b.toPrecision(4)}·x`})}
 const err=(c,ps)=>Math.max(...ps.map(([x,y])=>Math.abs(c.f(x)-y)/Math.max(Math.abs(y),1e-12)));
 for(const c of cands){if(err(c,vis)<tol&&err(c,hid)<tol)return{исход:2,ответ:c.txt,проверка:`нашла по ${vis.length} измерениям, проверила на ${hid.length} скрытых: ошибка ${(100*err(c,hid)).toFixed(1)}% (не больше ${tol*100}%)`}}
 return{исход:4,ответ:'закона среди «степень, экспонента, прямая» нет — угадывать запрещено'}}
if(typeof module!=='undefined')module.exports={solveSeq,solveText,solveEq,solveProb,solveLaw};
