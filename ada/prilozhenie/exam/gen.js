// Генератор тысяч задач с известными ответами для прогонки Ады. node gen.js SEED N > big.js
let S=+(process.argv[2]||1);const R=()=>{S=(S*1103515245+12345)%2147483648;return S/2147483648};
const ri=(a,b)=>a+Math.floor(R()*(b-a+1));const pick=a=>a[Math.floor(R()*a.length)];
const T=[];const add=(t,b,must)=>T.push({t,b,must});const esc=s=>String(s).replace(/[.*+?^${}()|[\]\\-]/g,'\\$&');
const num=n=>`(^|[^0-9-])${esc(n)}([^0-9]|$)`;
const SEQ={
 'арифм':()=>{const a=ri(-20,50),d=pick([ri(2,15),-ri(2,9)]);return [...Array(8)].map((_,i)=>a+d*i)},
 'геом':()=>{const a=ri(1,6),q=pick([2,3,4,5]);return [...Array(7)].map((_,i)=>a*q**i)},
 'квадраты':()=>{const c=ri(-5,10),s=ri(1,5);return [...Array(7)].map((_,i)=>(i+s)**2+c)},
 'кубы':()=>{const s=ri(1,3);return [...Array(6)].map((_,i)=>(i+s)**3)},
 'фибоначчи':()=>{let a=ri(1,5),b=ri(1,6);const r=[a,b];while(r.length<8){r.push(r.at(-1)+r.at(-2))}return r},
 'вторая разность':()=>{let a=ri(1,10),d=ri(1,5),e=ri(1,4);const r=[a];for(let i=0;i<7;i++){r.push(r.at(-1)+d);d+=e}return r},
 'x·k+c':()=>{let a=ri(1,6);const k=pick([2,3]),c=pick([-1,1,2,-2,3]);const r=[a];while(r.length<7)r.push(r.at(-1)*k+c);return r},
 'чередование':()=>{const a=ri(1,20),p=ri(2,9),m=ri(1,5);const r=[a];for(let i=1;i<9;i++)r.push(r.at(-1)+(i%2?p:-m));return r},
 'треугольные':()=>{const s=ri(1,4);return [...Array(7)].map((_,i)=>(i+s)*(i+s+1)/2)},
 'n·(n+1)':()=>{const s=ri(1,4);return [...Array(7)].map((_,i)=>(i+s)*(i+s+1))},
};
const kinds=Object.keys(SEQ);
for(let i=0;i<1200;i++){const k=kinds[i%kinds.length];const s=SEQ[k]();const show=s.slice(0,-1),next=s.at(-1);if(Math.abs(next)>1e9)continue;add('ряд: '+k,show.join(' '),num(next))}
const AB='абвгдежзийклмнопрстуфхцчшщъыьэюя';
for(let i=0;i<200;i++){const st=ri(1,3);const a=ri(0,AB.length-1-st*5);const L=[0,1,2,3].map(j=>AB[a+st*j]).map(x=>x.toUpperCase());const n=AB[a+st*4];add('буквы',`Какая буква дальше: ${L.join(' ')} ?`,`(^|[^а-я])${n}([^а-я]|$)|«${n}»`)}
for(let i=0;i<300;i++){const a=ri(2,99),b=ri(2,99);const op=pick(['плюс','минус','умножить на']);const v=op==='плюс'?a+b:op==='минус'?a-b:a*b;add('счёт',`Сколько будет ${a} ${op} ${b}?`,num(v))}
for(let i=0;i<100;i++){const a=ri(2,20),b=ri(2,20),c=ri(2,12);add('счёт: порядок',`посчитай ${a}+${b}×${c}`,num(a+b*c))}
const D=['понедельник','вторник','среда','четверг','пятница','суббота','воскресенье'];const Dacc=['понедельник','вторник','среду','четверг','пятницу','субботу','воскресенье'];
for(let i=0;i<200;i++){const d=ri(0,6),n=ri(1,40);const back=R()<0.3;const r=back?((d-n)%7+7)%7:(d+n)%7;add('дни недели',back?`Если сегодня ${D[d]}, какой день был ${n} ${n%10===1&&n%100!==11?'день':n%10>=2&&n%10<=4&&(n%100<12||n%100>14)?'дня':'дней'} назад?`:`Если сегодня ${D[d]}, какой день будет через ${n} ${n%10===1&&n%100!==11?'день':n%10>=2&&n%10<=4&&(n%100<12||n%100>14)?'дня':'дней'}?`,D[r].slice(0,5))}
const NM=[['Аня','Ани','Ане'],['Боря','Бори','Боре'],['Вика','Вики','Вике'],['Гена','Гены','Гене'],['Даша','Даши','Даше'],['Егор','Егора','Егору'],['Зоя','Зои','Зое'],['Ира','Иры','Ире']];
for(let i=0;i<200;i++){const p=[...NM].sort(()=>R()-0.5).slice(0,3);const[adj,top,low]=pick([['выше','высокий','низкий'],['старше','старший','младший'],['быстрее','быстрый','медленный']]);const ask=R()<0.5;add('сравнение',`${p[0][0]} ${adj} ${p[1][1]}, ${p[1][0]} ${adj} ${p[2][1]}. Кто самый ${ask?top:low}?`,(ask?p[0][0]:p[2][0]).slice(0,3))}
const CL=[['кошки','животные','живые'],['розы','цветы','растения'],['вороны','птицы','животные'],['дубы','деревья','растения'],['караси','рыбы','животные'],['квадраты','прямоугольники','фигуры'],['пчёлы','насекомые','животные']];
for(let i=0;i<200;i++){const[a,b,c]=pick(CL);if(R()<0.5)add('силлогизм',`Все ${a} — ${b}, все ${b} — ${c}. Значит ли это, что все ${a} — ${c}?`,'(^|[^а-я])да|следует|верно');else add('силлогизм',`Если все ${a} — ${b}, а некоторые ${b} быстро ${pick(['растут','бегают','исчезают'])}, значит ли это, что некоторые ${a} быстро ${pick(['растут','бегают','исчезают'])}?`,'не следует|нельзя сказать|не обязательно|(^|[^а-я])нет')}
for(let i=0;i<200;i++){const kind=pick(['чёт','квадр','крат']);let L,odd;if(kind==='чёт'){L=[...new Set([...Array(4)].map(()=>2*ri(1,30)))];odd=2*ri(1,30)+1}else if(kind==='квадр'){const s=ri(1,6);L=[0,1,2,3].map(j=>(s+j)**2);odd=(s+1)**2+ri(1,2)}else{const k=pick([3,5,7]);L=[...new Set([...Array(4)].map(()=>k*ri(1,12)))];odd=k*ri(1,12)+ri(1,k-1)}if(L.length<4)continue;const all=[...L];all.splice(ri(0,4),0,odd);add('лишнее: '+kind,`Что лишнее: ${all.join(', ')}?`,num(odd))}
const OB=[['яблок','яблока','яблоко'],['конфет','конфеты','конфета'],['марок','марки','марка'],['книг','книги','книга']];
for(let i=0;i<200;i++){const d=ri(1,9),y=ri(1,20),x=y+d,s=x+y;const p=[...NM].sort(()=>R()-0.5);const o=pick(OB);add('задача: сумма и разность',`У ${p[0][1]} на ${d} ${o[0]} больше, чем у ${p[1][1]}. Вместе у них ${s} ${o[0]}. Сколько ${o[0]} у ${p[0][1]}?`,num(x))}
for(let i=0;i<100;i++){const x=ri(-5,9),y=ri(-5,9),a=ri(1,5),b=ri(1,5),c=ri(1,4),d=ri(1,4);if(a*(-d)-b*c===0)continue;add('уравнения',`${a}x + ${b}y = ${a*x+b*y}, ${c}x - ${d}y = ${c*x-d*y}`,`x\\s*=\\s*${esc(x)}([^0-9]|$)`)}
console.log('module.exports=['+T.map(e=>`{t:${JSON.stringify(e.t)},b:${JSON.stringify(e.b)},must:new RegExp(${JSON.stringify(e.must)},'i')}`).join(',\n')+'];');
console.error(T.length+' задач');
