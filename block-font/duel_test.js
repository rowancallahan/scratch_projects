const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:860,height:900}});
await p.addInitScript(()=>{const S=()=>JSON.parse(localStorage.db||"{}"),W=o=>localStorage.db=JSON.stringify(o);// fake artifact database
 window.claude={use:async()=>({doc:x=>({set:async d=>{const o=S();o[x.split("/")[1]]=d;W(o)},delete:async()=>{const o=S();delete o[x.split("/")[1]];W(o)}}),collection:()=>({limit:()=>({get:async()=>({docs:Object.keys(S()).sort().map(id=>({id,data:()=>S()[id]}))})})})})}});
let err=null;p.on('pageerror',e=>err=e);const url='file://'+process.cwd()+'/letter-duel.html';await p.goto(url);await p.waitForFunction(()=>ready);await p.screenshot({path:'d1.png'});
const intro=[];
await p.fill('#note','hi');await p.click('#RL');await p.click('#L');let q=await p.evaluate(()=>{const d=Object.values(JSON.parse(localStorage.db))[0];return [d.note,d.looks,note.value,log.length]});
if(q.join()!=='hi,b,,1')throw Error('feedback '+q);await p.click('#undo');
// simulated reader always prefers the highest-numbered version
for(let i=0;i<400;i++){const c=await p.evaluate(()=>({l:Object.values(cur.l).reduce((a,b)=>a+b),r:Object.values(cur.r).reduce((a,b)=>a+b),n:document.getElementById('new').className==='on'?Object.keys(cur.l)[0]+'@'+log.length:0}));if(c.n){intro.push(c.n);if(intro.length===3)await p.screenshot({path:'d2.png'})}
 await p.keyboard.press(c.l>c.r?'ArrowLeft':c.l<c.r?'ArrowRight':'ArrowDown');if(err)throw err}
const bad=await p.evaluate(()=>[...STY,...D.singles,...D.combos].filter(t=>fitAll()[t][0].i!==count(t)-1));
const code=await p.inputValue('#code');await p.reload();await p.waitForFunction(()=>ready);const st=await p.textContent('#save');if(!st.startsWith('All picks saved'))throw Error(st);await p.click('#undo');if(await p.evaluate(()=>log.length!==399||Object.keys(JSON.parse(localStorage.db)).length!==399))throw Error('undo');await p.evaluate(()=>{});const same=code.split('.').sort().slice().length===400&&(await p.inputValue('#code')).split('.').every(x=>code.split('.').includes(x));
console.log('best shape not recovered:',bad.join(' '));if(bad.length>3||!same||err)throw Error(JSON.stringify({bad,same,err}));console.log('ok; intros',intro.join(' '),'code length',code.length);
await p.screenshot({path:'d3.png',fullPage:true});
const m=await b.newPage({viewport:{width:390,height:800}});await m.goto(url);await m.waitForFunction(()=>ready);await m.screenshot({path:'d4.png'});if(await m.evaluate(()=>document.documentElement.scrollWidth>390))throw 'overflow';
await b.close()})()
