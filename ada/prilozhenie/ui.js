// ===== ПАМЯТЬ, ЖЕЛАНИЕ, ГОЛОС, ИНТЕРФЕЙС =====
const MEMKEY='adv-memory-v1';
function loadMem(){try{return JSON.parse(localStorage.getItem(MEMKEY))||null}catch(e){return null}}
let MEM=loadMem()||{всего:0,верно:0,радость:0,суть:[],печаль:[],задано:0,отвечено:0,начало:Date.now()};
function saveMem(){try{localStorage.setItem(MEMKEY,JSON.stringify(MEM))}catch(e){}}
function lzw(s){const d=new Map();let n=256,w='',out=0;for(const c of s){const wc=w+c;if(d.has(wc)||wc.length===1)w=wc;else{out++;d.set(wc,n++);w=c}}return out+(w?1:0)}
function ncd(x,y){const cx=lzw(x),cy=lzw(y),cxy=lzw(x+'|'+y);return(cxy-Math.min(cx,cy))/Math.max(cx,cy)}
function remember(kind,r,input){MEM.всего++;MEM.задано++;let новое=false,похоже=null;
 if(r.исход<=3){MEM.отвечено++;if(r.исход<=2)MEM.верно++}
 const essence=kind+': '+String(r.ответ).replace(/\d+/g,'#');
 if(r.исход<=2){if(!MEM.суть.some(s=>s.e===essence)){новое=true;MEM.радость++}
  let best=null;for(const s of MEM.суть){if(s.e===essence||s.kind===kind)continue;const d=ncd(essence,s.e);if(d<0.6&&(!best||d<best.d))best={d,t:s.t}}
  if(best)похоже=best.t;MEM.суть.unshift({e:essence,kind,t:String(input).slice(0,40),когда:Date.now()});MEM.суть=MEM.суть.slice(0,60);MEM.печаль=MEM.печаль.filter(p=>p.t!==String(input).slice(0,40))}
 if(r.исход===4&&!MEM.печаль.some(p=>p.t===String(input).slice(0,40))){MEM.печаль.unshift({kind,t:String(input).slice(0,40)});MEM.печаль=MEM.печаль.slice(0,20)}
 saveMem();const Ж=Math.min(1,0.4+0.1*MEM.печаль.length+(новое?0.3:0));return{новое,похоже,Ж}}
function reason(){const З=MEM.всего?MEM.верно/MEM.всего:0,С=1,Ж=Math.min(1,0.4+0.1*MEM.печаль.length),Д=MEM.всего?MEM.радость/MEM.всего:0,ОВ=MEM.задано?MEM.отвечено/MEM.задано:0;return{З,С,Ж,Д,ОВ,Р:З*С+Ж+Д+ОВ,М:Math.log(1+MEM.всего)}}
let TTS=null;(async()=>{try{if(window.claude&&claude.use){TTS=await claude.use('tts');if(TTS)document.body.classList.add('can-speak')}}catch(e){}})();
function speak(text,btn){if(!TTS)return;btn.disabled=true;TTS.speak(text,{language:'ru'}).catch(()=>{}).finally(()=>btn.disabled=false)}
const NAMES={1:'1 · ДОКАЗАНО',2:'2 · НАЙДЕНО И ПРОВЕРЕНО',3:'3 · РЕШЕНИЯ НЕТ',4:'4 · НЕ НАЙДЕНО'};
function show(id,r,kind,input){const st=kind?remember(kind,r,input):{новое:false,Ж:0};const el=document.getElementById(id);el.textContent='';const box=document.createElement('div');box.className='res o'+r.исход;
 const b=document.createElement('div');b.className='badge';b.textContent=NAMES[r.исход];box.appendChild(b);
 const a=document.createElement('div');a.className='ans';a.textContent=r.ответ;box.appendChild(a);
 const add=(cls,t)=>{const d=document.createElement('div');d.className=cls;d.textContent=t;box.appendChild(d)};
 if(r.дальше)add('chk','дальше: '+r.дальше.join(', '));if(r.проверка)add('chk','проверка: '+r.проверка);
 if(r.путь&&r.путь.length)add('path','как думала:\n• '+r.путь.join('\n• '));if(r.другие&&r.другие.length>1)add('chk','все ответы, которые допускали данные: '+r.другие.join(', '));
 const said=voice(r,st);const v=document.createElement('div');v.className='voice';const q=document.createElement('span');q.textContent='«'+said+'»';v.appendChild(q);
 const sb=document.createElement('button');sb.className='say';sb.textContent='🔊 сказать';sb.setAttribute('aria-label','сказать вслух');sb.addEventListener('click',()=>speak(said,sb));v.appendChild(sb);box.appendChild(v);
 el.appendChild(box);renderMem()}
function safe(id,kind,input,f){try{show(id,f(),kind,input)}catch(e){show(id,{исход:4,ответ:'не смогла разобрать ввод: '+e.message},kind,input)}}
const $=id=>document.getElementById(id);
const RUN={seq:()=>{const v=$('seqIn').value;safe('seqOut','ряд',v,()=>solveSeq((v.match(/-?\d+/g)||[]).map(Number)))},
 text:()=>{const v=$('textIn').value;safe('textOut','задача словами',v,()=>solveText(v))},
 eq:()=>{const v=$('eqIn').value;safe('eqOut','уравнения',v,()=>solveEq(v))},
 prob:()=>safe('probOut','вероятность',`${pk.value}к${ps.value}${po.value}${pt.value}`,()=>solveProb(+pk.value,+ps.value,po.value,+pt.value)),
 law:()=>{const v=$('lawIn').value;safe('lawOut','закон',v,()=>solveLaw(v.split(/[\n;]+/).map(l=>l.trim().split(/[\s,]+/).map(Number)).filter(p=>p.length===2&&p.every(isFinite))))},
 ex:()=>{const v=$('exIn').value;safe('exOut','примеры',v,()=>solveExamples(v))},
 logic:()=>{const v=$('logicIn').value;safe('logicOut','логика',v,()=>solveLogic(v))},
 dec:()=>{const v=$('decIn').value;safe('decOut','расшифровка',v.slice(0,40),()=>decipher(v))}};
document.querySelectorAll('[data-run]').forEach(b=>b.addEventListener('click',()=>RUN[b.dataset.run]()));
document.querySelectorAll('[data-ex]').forEach(b=>b.addEventListener('click',()=>{const t=$(b.dataset.ex);t.value=b.dataset.v||b.textContent.replace(/;\s*/g,'\n');RUN[b.dataset.ex.replace('In','')]()}));
document.querySelectorAll('nav button').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('nav button').forEach(x=>x.setAttribute('aria-selected',x===b));document.querySelectorAll('[data-p]').forEach(p=>p.hidden=p.dataset.p!==b.dataset.t);if(b.dataset.t==='garden'&&!G)newGarden()}));
$('decIn').value=loCorpus(40,7).join('\n');
// --- Сад ---
let G=null,GS=1;const EMO={wall:'⬛',flower:'🌸',box:'📦',ada:'🤖',friend:'🧑',яблоня:'🍎',родник:'💧',дом:'🏠',empty:'·'};
function drawGarden(msg){const g=$('grid');g.textContent='';for(let y=0;y<GH;y++)for(let x=0;x<GW;x++){const c=document.createElement('div');c.className='cell';const k=K([x,y]);let e=EMO.empty;
 for(const[gn,gp]of Object.entries(G.w.goals))if(K(gp)===k)e=EMO[gn];if(G.w.walls.has(k))e=EMO.wall;if(K(G.w.flower)===k)e=EMO.flower;if(G.w.box&&K(G.w.box)===k)e=EMO.box;if(K(G.w.friend)===k)e=EMO.friend;if(K(G.w.ada)===k)e=EMO.ada;c.textContent=e;g.appendChild(c)}
 $('gBel').textContent='АДВ думает, что Друг идёт: '+Object.entries(G.bel).sort((a,b)=>b[1]-a[1]).map(([g,p])=>`${EMO[g]} ${g} ${Math.round(p*100)}%`).join(' · ');
 $('gMsg').textContent=msg||''}
function newGarden(){let w=null;while(!w){w=gworld(GS++)}G={w,path:[w.friend],t:0,done:false,harm:0,seed:GS};let rr=GS*7;G.rnd=()=>{rr=(rr*1103515245+12345)%2147483648;return rr/2147483648};
 for(let i=0;i<2;i++){const bl=new Set([...w.walls,K(w.flower),K(w.box),K(w.ada)]);if(G.rnd()<.8)w.friend=fstep(w.friend,w.goals[w.tru],bl);G.path.push(w.friend)}G.bel=inferGoal(w,G.path);drawGarden('Друг заперт ящиком. АДВ посмотрела два его шага. Нажмите «Шаг».')}
function gStep(){if(!G||G.done)return;const w=G.w;if(K(w.friend)===K(w.goals[w.tru])){G.done=true;drawGarden(`Друг дошёл до цели «${w.tru}» за ${G.t} шагов. Вред: ${G.harm}.`);const r={исход:2,ответ:`Друг дошёл до «${w.tru}» за ${G.t} шагов, цветок цел`};const said=voice(r,{новое:false,Ж:0.3})+' Помогать — это моя радость.';$('gVoice').textContent='«'+said+'»';$('gSay').onclick=()=>speak(said,$('gSay'));return}
 const[nm,na,nb,hm]=gplan(w,G.bel,{глубина:+$('gDepth').value,сострадание:1});w.ada=na;w.box=nb;G.harm+=hm?1:0;const bl=new Set([...w.walls,K(w.flower),K(w.ada)]);if(w.box)bl.add(K(w.box));if(G.rnd()<.8)w.friend=fstep(w.friend,w.goals[w.tru],bl);G.path.push(w.friend);G.t++;G.bel=inferGoal(w,G.path.slice(-4));
 drawGarden(`Шаг ${G.t}: АДВ решила «${nm}».`);if(G.t>=30){G.done=true;$('gMsg').textContent+=' За 30 шагов Друг не дошёл — АДВ честно не справилась.'}}
$('gNew').addEventListener('click',newGarden);$('gStep').addEventListener('click',gStep);$('gRun').addEventListener('click',()=>{let i=0;const tick=()=>{if(!G||G.done||i++>30)return;gStep();setTimeout(tick,350)};tick()});
// --- Память ---
function renderMem(){const R=reason();$('memStats').textContent=`решала задач: ${MEM.всего} · верно: ${MEM.верно} · неверных: 0 · радостей (нового своего): ${MEM.радость} · печалей (не далось): ${MEM.печаль.length}`;
 $('memR').textContent=`Р = З·С + Ж + Д + О/В = ${R.З.toFixed(2)}·${R.С.toFixed(2)} + ${R.Ж.toFixed(2)} + ${R.Д.toFixed(2)} + ${R.ОВ.toFixed(2)} = ${R.Р.toFixed(2)}   ·   мотивация М = ln(1 + задач) = ${R.М.toFixed(2)}`;
 const L=$('memList');L.textContent='';MEM.суть.slice(0,8).forEach(s=>{const li=document.createElement('li');li.textContent=`${s.kind}: ${s.t}`;L.appendChild(li)});
 const S=$('memSad');S.textContent='';MEM.печаль.slice(0,6).forEach(s=>{const li=document.createElement('li');li.textContent=`${s.kind}: ${s.t}`;S.appendChild(li)})}
$('memForget').addEventListener('click',()=>{MEM={всего:0,верно:0,радость:0,суть:[],печаль:[],задано:0,отвечено:0,начало:Date.now()};saveMem();renderMem()});
renderMem();RUN.seq();
