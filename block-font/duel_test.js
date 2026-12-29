const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:860,height:900}});let err=null;p.on('pageerror',e=>err=e);
await p.addInitScript(()=>{const S=c=>JSON.parse(localStorage[c]||"{}"),W=(c,o)=>localStorage[c]=JSON.stringify(o);// fake artifact database
 window.claude={use:async()=>({doc:x=>{const [c,k]=x.split("/");return{set:async d=>{const o=S(c);o[k]=d;W(c,o)},delete:async()=>{const o=S(c);delete o[k];W(c,o)}}},collection:c=>({limit:()=>({get:async()=>({docs:Object.keys(S(c)).sort().map(id=>({id,data:()=>S(c)[id]}))})})})})}});
const is=(ok,m)=>{if(!ok||err)throw err||Error(m)};
await p.goto('file://'+__dirname+'/letter-duel.html');await p.waitForFunction(()=>ready);
await p.fill('#note','hi');await p.click('#RL');await p.click('#busy');await p.click('#hint');is(await p.textContent('#hint')===await p.evaluate(()=>cur.w),'hint');await p.click('#L');
let d=await p.evaluate(()=>Object.values(JSON.parse(localStorage.round3))[0]);is(d.note==='hi'&&d.looks==='b'&&d.busy&&d.hint&&!d.wrong,'feedback '+JSON.stringify(d));await p.click('#undo');
// "I don't like either": pick a third shape, then ask for a new one
await p.evaluate(()=>{cur={l:{ea:0},r:{ea:1},w:Object.keys(D.tok.ea)[0],s:'l'};draw()});await p.click('#more');is(await p.locator('#opts button').count()===3,'options');await p.screenshot({path:'d2.png',fullPage:true});await p.click('#opts button:nth-child(3)');
is(await p.evaluate(()=>log.length===2&&log.every(x=>x.a.ea===2)&&$('all').hidden),'panel pick');
await p.evaluate(()=>{cur={l:{oa:0},r:{oa:1},w:Object.keys(D.tok.oa)[0],s:'l'};draw()});await p.click('#more');await p.click('#ask');is((await p.textContent('#askmsg')).startsWith('Type'),'empty request');await p.fill('#want','a c with k arms');await p.click('#ask');await p.waitForFunction(()=>$('all').hidden);
is(await p.evaluate(()=>{const r=Object.values(JSON.parse(localStorage.requests3))[0];return r.symbol==='oa'&&r.text==='a c with k arms'&&$('prog').textContent.includes('oa')}),'request');
await p.click('#undo');await p.click('#undo');
// simulated reader: prefers the highest-numbered shape, wrong 10% of the time
const intro=[];let n=0;for(;n<400;n++){const c=await p.evaluate(()=>({l:Object.values(cur.l)[0],r:Object.values(cur.r)[0],k:Object.keys(cur.l)[0],n:document.getElementById('new').className==='on',at:log.length,done:prog.textContent.startsWith('All')}));is(1);if(c.done)break;if(c.k==='oa')throw Error('asked about a symbol awaiting redraw');if(c.n)intro.push(c.k+'@'+c.at);
 await p.keyboard.press((c.l>c.r)!==(Math.random()<.1)?'ArrowLeft':'ArrowRight')}
is(n<400,'never finishes');const bad=await p.evaluate(()=>{const R=fitAll();return TARGETS.filter(t=>R[t]&&R[t][0].i!==count(t)-1)});
await p.reload();await p.waitForFunction(()=>ready);is(await p.evaluate(()=>log.length===Object.keys(JSON.parse(localStorage.round3)).length&&waiting4.has('oa')).then(x=>x),'reload');is((await p.textContent('#save')).startsWith('All picks saved'),'status');
console.log('ok; finished after',n,'picks; wrong winner:',bad.join(' ')||'none','; intros',intro.join(' '));
const m=await b.newPage({viewport:{width:390,height:844}});await m.goto('file://'+__dirname+'/letter-duel.html');await m.waitForFunction(()=>ready);await m.screenshot({path:'d4.png',fullPage:true});is(await m.evaluate(()=>document.documentElement.scrollWidth<=390),'overflow');
await b.close()})()
