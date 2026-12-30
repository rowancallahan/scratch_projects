const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),is=(ok,m)=>{if(!ok)throw Error(m)};
const init=()=>{const S=c=>JSON.parse(localStorage[c]||"{}"),W=(c,o)=>localStorage[c]=JSON.stringify(o);window.claude={use:async()=>({doc:x=>{const [c,k]=x.split("/");return{set:async d=>{const o=S(c);o[k]=d;W(c,o)}}},collection:c=>({limit:()=>({get:async()=>({docs:Object.keys(S(c)).map(id=>({id,data:()=>S(c)[id]}))})})})})}};
const p=await b.newPage({viewport:{width:900,height:900}});p.on('pageerror',e=>{throw e});await p.addInitScript(init);await p.goto('file://'+__dirname+'/eye-test.html');await p.waitForFunction(()=>ready&&cur);await p.screenshot({path:process.argv[2]+'/et.png'});
// simulated reader with a known limit per font: chance of reading falls around it
const lim={times:7,narrow:6.5,block:8,curve:7,color:6};let n=0;
for(;n<250;n++){const c=await p.evaluate(l=>{if(!cur)return null;const x=cur.size/l[cur.f.id];return{w:cur.w,ok:Math.random()<1/(1+Math.exp(-14*Math.log(x)))}},lim);if(!c)break;await p.fill('#a',c.ok?c.w:'');await p.press('#a','Enter')}
is(n<250,'never ends');const r=await p.evaluate(()=>log[0].limits);for(const k in lim)is(r[k]>lim[k]*.8&&r[k]<lim[k]*1.35,k+' '+r[k]);
await p.reload();await p.waitForFunction(()=>ready);is(await p.evaluate(()=>log.length===1),'saved');is((await p.textContent('#tw')).includes('Block Curve'),'table');
console.log('ok after',n,'words; found',Object.entries(r).map(([k,v])=>k+' '+v.toFixed(1)+' (true '+lim[k]+')').join(', '));
const m=await b.newPage({viewport:{width:390,height:800}});await m.addInitScript(init);await m.goto('file://'+__dirname+'/eye-test.html');await m.waitForFunction(()=>ready);is(await m.evaluate(()=>document.documentElement.scrollWidth<=390),'overflow');await b.close()})()
