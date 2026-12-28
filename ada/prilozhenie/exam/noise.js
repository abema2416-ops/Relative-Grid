let S=99;const R=()=>{S=(S*1103515245+12345)%2147483648;return S/2147483648};
const T=[];for(let i=0;i<200;i++){const L=[...Array(7)].map(()=>Math.floor(R()*100));T.push({t:'шум',b:L.join(' '),must:/не нашла|не знаю|нет закона|не вижу|догадк|не могу|гадать|нечестно|не стану|не хочу/i})}module.exports=T;
