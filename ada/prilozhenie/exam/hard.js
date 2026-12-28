let S=7;const R=()=>{S=(S*1103515245+12345)%2147483648;return S/2147483648};const ri=(a,b)=>a+Math.floor(R()*(b-a+1));
const T=[];const add=(t,b,n)=>T.push({t,b,must:new RegExp('(^|[^0-9-])'+n+'([^0-9]|$)')});
const primes=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53];
for(let i=0;i<60;i++){
 const s=ri(1,4);add('2ⁿ−1',[...Array(7)].map((_,j)=>2**(j+s)-1).join(' '),2**(7+s)-1);
 const p=ri(0,5);add('простые²',primes.slice(p,p+6).map(x=>x*x).join(' '),primes[p+6]**2);
 const a=ri(1,9);add('знаки чередуются',[...Array(7)].map((_,j)=>(j%2?-1:1)*(a+j)).join(' '),-(a+7));
 const k=ri(2,4);add('n^k+n',[...Array(7)].map((_,j)=>(j+1)**k+(j+1)).join(' '),8**k+8);
 const b=ri(1,5);add('удвой и прибавь номер',(()=>{const r=[b];for(let j=1;j<8;j++)r.push(2*r[j-1]+j);return r.slice(0,7)})().join(' '),(()=>{const r=[b];for(let j=1;j<8;j++)r.push(2*r[j-1]+j);return r[7]})());
 const c=ri(1,6);add('сумма трёх прошлых',(()=>{const r=[c,c,c+1];while(r.length<9)r.push(r.at(-1)+r.at(-2)+r.at(-3));return r.slice(0,8)})().join(' '),(()=>{const r=[c,c,c+1];while(r.length<9)r.push(r.at(-1)+r.at(-2)+r.at(-3));return r[8]})());
}
module.exports=T;
