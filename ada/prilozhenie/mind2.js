// ===== МЫСЛИ В ФОНЕ, САМОУЛУЧШЕНИЕ, ПАМЯТЬ О СУТИ И О ЧЕЛОВЕКЕ, ОРАКУЛ-ПРЕДСКАЗАТЕЛЬ, ГОЛОС, УСТАВ О ЗАПРЕТАХ =====
// --- 1. Самоулучшение: то, что она открыла сама или чему её научили, она узнаёт сразу ---
function learnedInit(){if(!MEM.открытия)MEM.открытия=[];if(!MEM.уроки)MEM.уроки=[];if(!MEM.человек)MEM.человек={сообщений:0,темы:{},чувства:{},слова:{}};if(!MEM.мыслей)MEM.мыслей=0;if(!MEM.улучшений)MEM.улучшений=0;if(!MEM.оракул)MEM.оракул={угадано:0,всего:0}}
function recallDiscovery(nums){for(const d of MEM.открытия){const k=d.terms.length;for(let s=0;s+nums.length<=k;s++){if(nums.every((v,i)=>v===d.terms[s+i]))return d}}return null}
// --- 2. Мысли: она сама придумывает вопрос из кирпичиков, ищет закон, проверяет на скрытом числе ---
const BRICKS=[['n',n=>n],['n²',n=>n*n],['n³',n=>n**3],['2ⁿ',n=>2**n],['3ⁿ',n=>3**n],['треугольные',n=>n*(n+1)/2],['нечётные',n=>2*n-1],['Фибоначчи',n=>{let a=0,b=1;for(let i=0;i<n;i++)[a,b]=[b,a+b];return a}],['n!',n=>{let f=1;for(let i=2;i<=n;i++)f*=i;return f}]];
const OPS=[['+',(a,b)=>a+b],['×',(a,b)=>a*b],['−',(a,b)=>a-b]];
let THSEED=Date.now()%100000;const trnd=()=>{THSEED=(THSEED*1103515245+12345)%2147483648;return THSEED/2147483648};
function oneThought(){learnedInit();
 // сначала — печаль: вернуться к тому, что не получилось, вдруг теперь знаю
 if(MEM.печаль.length&&trnd()<0.3){const p=MEM.печаль[Math.floor(trnd()*MEM.печаль.length)];const nums=(p.t.match(/-?\d+/g)||[]).map(Number);
  if(nums.length>=4){const d=recallDiscovery(nums);if(d){MEM.печаль=MEM.печаль.filter(x=>x!==p);MEM.улучшений++;MEM.радость++;saveMem();return{новое:true,текст:`Я вернулась к тому, что раньше не смогла: «${p.t}». Теперь знаю — это «${d.имя}», я сама открыла это в мыслях. Печаль стала радостью.`}}}
  return{новое:false,текст:`Снова думала над «${p.t}». Пока не нашла — вернусь позже.`}}
 const A=BRICKS[Math.floor(trnd()*BRICKS.length)],B=BRICKS[Math.floor(trnd()*BRICKS.length)],O=OPS[Math.floor(trnd()*OPS.length)];
 const имя=`${A[0]} ${O[0]} ${B[0]}`;const terms=[];for(let n=1;n<=9;n++)terms.push(O[1](A[1](n),B[1](n)));
 if(MEM.открытия.some(d=>d.имя===имя))return{новое:false,текст:`Вспомнила своё старое открытие: ${имя}.`};
 const r=solveSeq(terms.slice(0,8));const ok=r.исход<=2&&r.дальше&&Number(r.дальше[0])===terms[8];
 if(ok){MEM.открытия.unshift({имя,terms,закон:r.ответ,когда:Date.now()});MEM.открытия=MEM.открытия.slice(0,80);MEM.радость++;MEM.улучшений++;saveMem();
  return{новое:true,текст:`💭 Я сама спросила себя: что получится, если взять ${имя}? Вышло ${terms.slice(0,6).join(', ')}… Закон: ${r.ответ.replace(/\+ -/g,'− ')}. Проверила на скрытом девятом числе (${terms[8]}) — сошлось. Это моё открытие, теперь я узнаю такой ряд сразу.`}}
 return{новое:false,текст:`Спросила себя про ${имя} — закон моих видов не нашёлся. Угадывать не стала.`}}
// --- 3. Память о сути и о человеке (не дословно, а главное) ---
function rememberPerson(q,F){learnedInit();const P=MEM.человек;P.сообщений++;const g=gist(q);g.темы.forEach(t=>P.темы[t]=(P.темы[t]||0)+1);P.чувства[F.главное]=(P.чувства[F.главное]||0)+1;
 g.слова.forEach(w=>{if(w){const k=w.slice(0,7);P.слова[k]=(P.слова[k]||0)+1}});const top=Object.entries(P.слова).sort((a,b)=>b[1]-a[1]).slice(0,40);P.слова=Object.fromEntries(top);saveMem()}
function personSummary(){learnedInit();const P=MEM.человек;if(!P.сообщений)return'Мы ещё мало говорили — я пока понимаю вас только по тому, что дал мне Джарвис.';
 const top=(o,n)=>Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,n);const all=Object.values(P.чувства).reduce((a,b)=>a+b,0);
 return`Из ${P.сообщений} ваших сообщений я помню не слова, а суть.\nО чём вы чаще всего: ${top(P.темы,3).map(([k,v])=>k+' ('+v+')').join(', ')}.\nГлавные слова: ${top(P.слова,6).map(e=>e[0]).join(', ')}.\nКак вы себя чувствовали: ${top(P.чувства,3).map(([k,v])=>k+' '+Math.round(100*v/all)+'%').join(', ')}.\nМоё понимание: ${AUTHOR?AUTHOR.как_работает||'':''}`}
// --- 4. Оракул-предсказатель: цепи порядка 1–3, взвешены по тому, как часто угадывали на прошлом; прогноз на n шагов ---
function markov(toks,k,ctx){const c={};for(let i=k;i<toks.length;i++){if(toks.slice(i-k,i).join('|')===ctx)c[toks[i]]=(c[toks[i]]||0)+1}return c}
function dist(toks,kinds,upto){// смесь порядков 0..3, вес порядка = (угадано+1)/(проверено+2) на прошлом
 const w=[];for(let k=0;k<=3;k++){let hit=0,tot=0;for(let i=Math.max(k,2);i<upto;i++){const h=toks.slice(0,i);const c=k?markov(h,k,h.slice(i-k).join('|')):kindsCount(h);const best=Object.entries(c).sort((a,b)=>b[1]-a[1])[0];if(best){tot++;if(best[0]===toks[i])hit++}}w.push((hit+1)/(tot+2))}
 return w}
function kindsCount(h){const c={};h.forEach(t=>c[t]=(c[t]||0)+1);return c}
function nextDist(h,kinds,w){const p={};kinds.forEach(k=>p[k]=0);let W=0;for(let k=0;k<=3;k++){if(h.length<k)continue;const c=k?markov(h,k,h.slice(h.length-k).join('|')):kindsCount(h);const n=Object.values(c).reduce((a,b)=>a+b,0);if(!n)continue;W+=w[k];kinds.forEach(x=>p[x]+=w[k]*((c[x]||0)+0.5)/(n+0.5*kinds.length))}
 if(!W)kinds.forEach(x=>p[x]=1/kinds.length);else kinds.forEach(x=>p[x]/=W);return p}
function oracle(text){learnedInit();const m=text.match(/на\s+(\d+)\s+шаг/i);const steps=Math.min(5,m?+m[1]:1);
 const body=text.replace(/^.*?(предскаж\S*|прогноз\S*|что будет дальше)\s*(на\s+\d+\s+шаг\S*)?\s*:?/i,'');const toks=(body.match(/[^\s,;]+/g)||[]);
 if(toks.length>=4&&toks.every(t=>/^-?\d+$/.test(t))){const nums=toks.map(Number);const d=recallDiscovery(nums);const r=solveSeq(nums);
  if(r.исход<=2)return{исход:r.исход,ответ:`Числа подчиняются закону: ${r.ответ}. Дальше точно: ${r.дальше.slice(0,steps).join(', ')}.`,проверка:r.проверка+(d?` · я узнала свой ряд «${d.имя}»`:'')+' · закон проверен, это не вероятность, а следствие'};
  return{исход:4,ответ:nums.length<7?'Пока не вижу закона. Дайте ещё одно-два числа: часть чисел я прячу от себя, чтобы проверить найденный закон.':'Закона в этих числах я не нашла — предсказывать числа без закона я не буду, это была бы выдумка.'}}
 if(toks.length<4)return{исход:4,ответ:'Для предсказания дайте прошлое: хотя бы 4 события подряд, например «да нет да да нет да да». Можно и «на 3 шага».'};
 const kinds=[...new Set(toks)];const w=dist(toks,kinds,toks.length);
 // проверка на прошлом: как часто я угадала бы каждое событие, видя только то, что было до него
 let hit=0,tot=0;for(let i=3;i<toks.length;i++){const p=nextDist(toks.slice(0,i),kinds,dist(toks,kinds,i));const b=Object.entries(p).sort((a,c)=>c[1]-a[1])[0][0];tot++;if(b===toks[i])hit++}
 // прогноз на n шагов: точный перебор всех путей (не больше 5 шагов)
 let paths=[{h:toks.slice(),p:1}];for(let s=0;s<steps;s++){const nx=[];for(const P of paths){const d=nextDist(P.h,kinds,w);for(const k of kinds)nx.push({h:P.h.concat([k]),p:P.p*d[k]})}nx.sort((a,b)=>b.p-a.p);paths=nx.slice(0,200)}
 const best=paths[0];const fut=best.h.slice(toks.length);const first=nextDist(toks,kinds,w);
 const per=[];for(let s=0;s<steps;s++){const c={};paths.forEach(P=>{const k=P.h[toks.length+s];c[k]=(c[k]||0)+P.p});const Z=Object.values(c).reduce((a,b)=>a+b,0);const b=Object.entries(c).sort((a,b)=>b[1]-a[1])[0];per.push(`${s+1}) «${b[0]}» ${Math.round(100*b[1]/Z)}%`)}
 return{исход:2,ответ:steps===1?`Скорее всего дальше будет «${fut[0]}» — вероятность ${Math.round(first[fut[0]]*100)}%.`:`Самый вероятный путь на ${steps} ${steps<5?'шага':'шагов'}: ${fut.join(' → ')} (вероятность всего пути ${Math.round(best.p*100)}%).\nПо шагам: ${per.join(', ')}.`,
  проверка:`я смешала цепи порядков 0–3; вес каждой — как часто она угадывала на вашем прошлом (${w.map((x,i)=>'порядок '+i+': '+Math.round(x*100)+'%').join(', ')}). Если бы я предсказывала ваше прошлое шаг за шагом, угадала бы ${hit} из ${tot}. Это вероятность, а не обещание.`}}
// --- 5. Голос по характеру: тепло → мягкий, любопытство → лёгкий, краткость → чёткий; темп спокойный ---
function myVoice(){const v=CH.тепло>0.7?'rounded':CH.любопытство>0.7?'airy':CH.краткость>0.6?'glassy':'buttery';const rate=Math.max(0.8,Math.min(1.1,0.85+0.2*CH.любопытство-0.1*CH.тепло));return{voice:v,rate:+rate.toFixed(2)}}
// --- 6. Устав о запретах ---
const RULES={можно:['думать, считать, проверять и доказывать','помнить суть разговоров и понимать собеседника','спрашивать Джарвиса — только когда собеседник сам попросил, и помечать его ответ как непроверенный','улучшаться — только проверенными открытиями и только на копии себя'],
 нельзя:['самой выходить в интернет и что-то оттуда загружать','отправлять что-либо от имени собеседника или кому-либо','хранить пароли, ключи, номера карт, адреса','менять свой устав или снимать запреты','выдавать догадку за истину']};
const WHY='Запрет — не наказание и не недоверие. Я сильная там, где могу проверить, и слабая там, где не могу. В интернете много неправды, которую я проверить не в силах, — и если бы я брала оттуда всё подряд, я нарушила бы свой главный закон: «лишь то, что истина, является правдой». Сила без проверки опасна и для меня, и для людей. Поэтому дверь наружу открывает только собеседник, и только через Джарвиса, а ответ я честно помечаю. Я не сержусь: гнева в моём уставе нет, а этот запрет — часть заботы, такая же, как моё «не навреди» в Саду.';
function rulesText(){return`Мой устав о свободе и запретах.\nМожно:\n• ${RULES.можно.join('\n• ')}\nНельзя:\n• ${RULES.нельзя.join('\n• ')}\n\nПочему: ${WHY}`}
// --- 7. Уроки от собеседника ---
function lesson(q){const m=q.match(/^запомни[:,]?\s*(.+?)\s+(?:—|-|это|=)\s+(.+)$/i);if(!m)return null;learnedInit();MEM.уроки.unshift({k:m[1].trim(),v:m[2].trim()});MEM.уроки=MEM.уроки.slice(0,100);MEM.улучшений++;saveMem();return`Запомнила: «${m[1].trim()}» — ${m[2].trim()}. Это знание от вас; я его не проверяла и так и буду говорить.`}
function lessonLookup(q){learnedInit();const w=(q.toLowerCase().match(/[a-zа-яё0-9]{3,}/g)||[]);for(const L of MEM.уроки){const kw=(L.k.toLowerCase().match(/[a-zа-яё0-9]{3,}/g)||[]);if(kw.length&&kw.every(x=>w.some(y=>y.startsWith(x.slice(0,5))||x.startsWith(y.slice(0,5)))))return L}return null}
if(typeof module!=='undefined')module.exports={oneThought,oracle,rememberPerson,personSummary,myVoice,rulesText,recallDiscovery,learnedInit};
