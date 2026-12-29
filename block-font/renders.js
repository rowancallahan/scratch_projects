// Writes the PNG sheets in renders/. Run after build.py, page.py and duel.py.
const {chromium}=require('playwright'),fs=require('fs');(async()=>{
const b=await chromium.launch(),font=(f,n)=>`@font-face{font-family:'${n}';src:url(data:font/ttf;base64,${fs.readFileSync(f).toString('base64')})}`;
const css=`<style>${font('BlockPractice.ttf','T')}body{margin:0;padding:32px;background:#fff;color:#111;font:16px/1.4 Inter,sans-serif;width:1036px}h2{font-size:18px;margin:0 0 14px}.t{font-family:T;line-height:1.3}.f{font-family:F;line-height:1.3}.g{display:grid;gap:28px}small{color:#666}svg{fill:#111}</style>`;
const T="I left the house just after seven, when the street was still quiet. The baker had his window open and the smell of bread reached the corner. Two children raced past me on the way to school.";
async function sheet(name,html,js){const p=await b.newPage({viewport:{width:1100,height:200},deviceScaleFactor:2});p.on('pageerror',e=>{throw e});await p.setContent(css+html);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`renders/${name}.png`,fullPage:true});await p.close()}
await sheet('1-reading',`<h2>Same text, same font size (30px)</h2><div class=g style="grid-template-columns:1fr 1fr;font-size:30px"><div style="line-height:1.3">${T}</div><div class=t>${T}</div></div>`);
await sheet('2-sizes',`<h2>Small sizes</h2>`+[10,12,14,18,24].map(s=>`<p style="font-size:${s}px;margin:0 0 18px"><small style="font-size:12px">${s}px</small><br>${T.slice(0,68)}<br><span class=t>${T.slice(0,68)}</span></p>`).join(''));
const W="water friend church school bridge night people garden quick jumping yellow window house mother light phone".split(" ");
await sheet('3-words',`<h2>Words</h2><div class=g style="grid-template-columns:repeat(4,1fr)">${W.map(w=>`<div>${w}<div class=t style="font-size:52px">${w}</div></div>`).join('')}</div>`);
const D=JSON.parse(fs.readFileSync('letter-duel.html','utf8').match(/const D=(\{.*?\}),\$=x/)[1]);
const svg=(d,h,w=333)=>`<svg height=${h} viewBox="0 0 ${w} 900" fill-rule=evenodd><path d="${d}"/></svg>`;
await sheet('4-candidates',`<h2>Shapes in round 3 of the letter duel</h2><div class=g style="grid-template-columns:repeat(5,1fr);gap:16px">${Object.keys(D.cand).map(k=>`<div style="display:flex;gap:16px;align-items:center;border:1px solid #ccc;padding:10px"><b style="width:36px">${k}</b>${D.cand[k].map(d=>svg(d,64)).join('')}</div>`).join('')}</div>`);
await b.close()})()
