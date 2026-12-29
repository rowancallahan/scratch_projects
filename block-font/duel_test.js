const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:860,height:900}});
let err=null;p.on('pageerror',e=>err=e);const url='file://'+process.cwd()+'/letter-duel.html';await p.goto(url);await p.screenshot({path:'d1.png'});
const intro=[];
// simulated reader always prefers the highest-numbered version
for(let i=0;i<400;i++){const c=await p.evaluate(()=>({l:Object.values(cur.l).reduce((a,b)=>a+b),r:Object.values(cur.r).reduce((a,b)=>a+b),n:document.getElementById('new').className==='on'?Object.keys(cur.l)[0]+'@'+log.length:0}));if(c.n){intro.push(c.n);if(intro.length===3)await p.screenshot({path:'d2.png'})}
 await p.keyboard.press(c.l>c.r?'ArrowLeft':c.l<c.r?'ArrowRight':'ArrowDown');if(err)throw err}
const bad=await p.evaluate(()=>[...STY,...D.singles,...D.combos].filter(t=>fitAll()[t][0].i!==count(t)-1));
const code=await p.inputValue('#code');await p.reload();const same=code===await p.inputValue('#code');
console.log('best shape not recovered:',bad.join(' '));if(bad.length>3||!same||err)throw Error(JSON.stringify({bad,same,err}));console.log('ok; intros',intro.join(' '),'code length',code.length);
await p.screenshot({path:'d3.png',fullPage:true});
const m=await b.newPage({viewport:{width:390,height:800}});await m.goto(url);if(await m.evaluate(()=>document.documentElement.scrollWidth>390))throw 'overflow';
await b.close()})()
