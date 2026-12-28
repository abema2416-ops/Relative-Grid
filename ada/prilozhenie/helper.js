// ===== ПОМОЩНИК-ПОИСКОВИК (семейство АДА): разбирает вопрос → поисковый запрос → находит варианты → ядро выбирает =====
// Вес слова: idf = ln(1 + N / df); совпадение в ключах ×2. Ядро берёт вариант, если он покрывает самое редкое слово запроса.
let KNOW=[],KIDX=null,KN=0;
const QSTOP=new Set('кто что где когда как какой какая какие каком почему зачем сколько чей чья ли же это был была было были есть быть такое такой значит расскажи скажи объясни про о об обо мне ты вы я он она они создал создала основал придумал году году год лет'.split(' '));
function ktok(w){w=w.toLowerCase().replace(/ё/g,'е');if(/^[a-z0-9]+$/.test(w))return w;const l=typeof DICT_READY!=='undefined'&&DICT_READY?lemmatize(w):null;return(l||stem(w)).replace(/ё/g,'е')}
function ktoks(s,stop){return(String(s).toLowerCase().match(/[a-zа-яё0-9]{2,}/g)||[]).filter(w=>!(stop&&QSTOP.has(w))&&!(w.length<3&&!/^[a-z0-9]+$/.test(w))).map(ktok)}
function buildIndex(){KNOW=[];BOOK.forEach(([k,t])=>KNOW.push({k,t,src:'книга'}));KB2.forEach(([y,s,k,t,p])=>KNOW.push({k,t,доказ:p||'',год:+y,раздел:s,src:s}));KN=KNOW.length;KIDX=new Map();
 KNOW.forEach((d,i)=>{const kt=new Set(ktoks(d.k)),tt=new Set(ktoks(d.t));d.kt=kt;d.tt=tt;new Set([...kt,...tt]).forEach(t=>{if(!KIDX.has(t))KIDX.set(t,[]);KIDX.get(t).push(i)})})}
function helperSearch(q){if(!KIDX)buildIndex();const raw=ktoks(q,true);const qt=[...new Set(raw)].filter(t=>KIDX.has(t));if(!qt.length)return null;const idf=t=>Math.log(1+KN/KIDX.get(t).length);const rare=qt.slice().sort((a,b)=>idf(b)-idf(a))[0];
 const sc=new Map();for(const t of qt)for(const i of KIDX.get(t)){const d=KNOW[i];sc.set(i,(sc.get(i)||0)+idf(t)*((d.kt.has(t)?2:0)+(d.tt.has(t)?1:0)))}
 const top=[...sc.entries()].sort((a,b)=>b[1]-a[1]).slice(0,3).map(([i,s])=>({d:KNOW[i],s,cover:qt.filter(t=>KNOW[i].kt.has(t)||KNOW[i].tt.has(t)).length/qt.length}));
 const best=top.find(v=>(v.d.kt.has(rare)||v.d.tt.has(rare))&&v.cover>=0.5);if(!best||best.s<2.5)return null;return{best,top,qt,rare}}
function yearQuery(q){const m=q.toLowerCase().match(/(?:в|году)\s*(\d{3,4})\s*(?:году|г\.?)?(?:\s*(до н\.?\s*э))?/);if(!m||!/что (было|произошло|случилось)|событи/.test(q.toLowerCase()))return null;const y=(m[2]?-1:1)*+m[1];if(!KIDX)buildIndex();const E=KNOW.filter(d=>d.год===y);if(!E.length)return{исход:4,ответ:`О ${Math.abs(y)} годе${y<0?' до н. э.':''} в моей хронике записей нет.`,src:'хроника'};return{исход:2,ответ:E.map(d=>d.t).join(' '),src:'хроника',мысли:'помощник: поиск по году '+y}}
function helperAnswer(q){const yq=yearQuery(q);if(yq)return yq;const H=helperSearch(q);if(!H)return null;const d=H.best.d;const wantProof=/доказ|почему|выведи|вывод|откуда/.test(q.toLowerCase());
 let ans=d.t;if(d.доказ&&(wantProof||/математика|физика/.test(d.раздел||'')))ans+=(/математика/.test(d.раздел||'')?' Доказательство: ':' Почему так: ')+d.доказ;
 const мысли=`помощник-поисковик: запрос [${H.qt.join(', ')}], самое редкое слово «${H.rare}»; варианты: ${H.top.map(v=>`«${v.d.t.slice(0,40)}…» (вес ${v.s.toFixed(1)}, покрытие ${Math.round(v.cover*100)}%)`).join('; ')}; ядро выбрало первый, покрывающий редкое слово. Источник: ${d.src==='книга'?'знание, проверенное людьми (книга Джарвиса)':'хроника и знания людей, раздел «'+d.раздел+'»'}${d.доказ?'; доказательство проверяемо':''}`;
 return{исход:d.доказ&&/математика/.test(d.раздел||'')?1:2,ответ:ans,мысли,src:'помощник: '+(d.раздел||'книга')}}
