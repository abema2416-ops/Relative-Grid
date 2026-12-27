const fs=require('fs');const h=fs.readFileSync('/home/claude/adv_app/index.html','utf8');let js=h.split('<script>')[1].split('</script>')[0];
const store={};globalThis.localStorage={getItem:k=>store[k]||null,setItem:(k,v)=>store[k]=v};
const el=()=>({addEventListener(){},append(){},appendChild(){},before(){},scrollIntoView(){},classList:{add(){},toggle(){},contains(){return false}},set textContent(v){},style:{},dataset:{},setAttribute(){}});
globalThis.document={getElementById:el,createElement:el,querySelectorAll:()=>[],body:el(),hidden:false};globalThis.window={};
js=js.replace(/setInterval\(thinkTick,15000\);setTimeout\(thinkTick,4000\);/,'').replace(/addMsg\('she','Здравствуйте[^\n]*/,'').replace('function addMsg(who,','function addMsg_(who,');
let OUT=[];eval(js+`;globalThis.SEND=send;function addMsg(w,t){if(w==='she')OUT.push(String(t))}`);
const E=require('/home/claude/adv_app/exam/exam.js');const key=process.argv[2]||'b';let ok=0;const bad=[];
for(const e of E){OUT=[];LAST=null;TOGETHER=null;SEND(e[key]);const ans=OUT.join(' ');const tech=/исход|NCD|τ|Σ|·a\(n/.test(ans);const pass=e.must.test(ans)&&!(e.not&&e.not.test(ans))&&ans.length<=480&&!tech;if(pass)ok++;else bad.push([e[key],ans.slice(0,150).replace(/\n/g,' ')])}
console.log(`ЭКЗАМЕН (${key}): ${ok}/${E.length}`);if(process.argv[3])bad.forEach(b=>console.log(' ✗',b[0],'→',b[1]));
