const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:860,height:900}});let err=null;p.on('pageerror',e=>err=e);
await p.addInitScript(()=>{const S=()=>JSON.parse(localStorage.db||"{}"),W=o=>localStorage.db=JSON.stringify(o);// fake artifact database
 window.claude={use:async()=>({doc:x=>({set:async d=>{const o=S();o[x.split("/")[1]]=d;W(o)},delete:async()=>{const o=S();delete o[x.split("/")[1]];W(o)}}),collection:()=>({limit:()=>({get:async()=>({docs:Object.keys(S()).sort().map(id=>({id,data:()=>S()[id]}))})})})})}});
const is=(ok,m)=>{if(!ok||err)throw err||Error(m)};
await p.goto('file://'+__dirname+'/letter-duel.html');await p.waitForFunction(()=>ready);
await p.fill('#note','hi');await p.click('#RL');await p.click('#busy');await p.click('#hint');is(await p.textContent('#hint')===await p.evaluate(()=>cur.w),'hint');await p.click('#L');
let d=await p.evaluate(()=>Object.values(JSON.parse(localStorage.db))[0]);is(d.note==='hi'&&d.looks==='b'&&d.busy&&d.hint&&!d.wrong,'feedback '+JSON.stringify(d));await p.click('#undo');
// simulated reader: prefers the highest-numbered shape, wrong 10% of the time
const intro=[];let n=0;for(;n<400;n++){const c=await p.evaluate(()=>({l:Object.values(cur.l)[0],r:Object.values(cur.r)[0],k:Object.keys(cur.l)[0],n:document.getElementById('new').className==='on',at:log.length,done:prog.textContent.startsWith('All')}));is(1);if(c.done)break;if(c.n)intro.push(c.k+'@'+c.at);
 await p.keyboard.press((c.l>c.r)!==(Math.random()<.1)?'ArrowLeft':'ArrowRight')}
is(n<400,'never finishes');const bad=await p.evaluate(()=>{const R=fitAll();return TARGETS.filter(t=>R[t][0].i!==count(t)-1)});
await p.reload();await p.waitForFunction(()=>ready);is(await p.evaluate(()=>log.length)===n,'reload');is((await p.textContent('#save')).startsWith('All picks saved'),'status');
console.log('ok; finished after',n,'picks; wrong winner:',bad.join(' ')||'none','; intros',intro.join(' '));
const m=await b.newPage({viewport:{width:390,height:844}});await m.goto('file://'+__dirname+'/letter-duel.html');await m.waitForFunction(()=>ready);await m.screenshot({path:'d4.png',fullPage:true});is(await m.evaluate(()=>document.documentElement.scrollWidth<=390),'overflow');
await b.close()})()
