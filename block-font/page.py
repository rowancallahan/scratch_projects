import base64, json, re
from fontTools.ttLib import TTFont
import build
ns=vars(build)
css=""
import html
PASS={"About this font":open("sample.txt").read().strip(),
"Easy story":"The cat sat by the door and looked at the rain. She did not like to get wet. A small bird came down to drink from a cup on the step. The cat did not move. The bird took a sip, shook its wings, and flew back up to the tree.",
"Morning walk":"I left the house just after seven, when the street was still quiet. The baker had his window open and the smell of bread reached the corner. Two children raced past me on the way to school. By the time I came to the bridge, the sun was over the roofs and the river had turned from grey to gold.",
"How bread rises":"Yeast is a living thing. When it is mixed with warm water and flour, it feeds on sugar and gives off gas. The dough traps that gas in thousands of tiny pockets, which makes it swell. Heat from the oven sets the walls of each pocket, so the loaf keeps its shape after it cools.",
"New: the ferry":"The last ferry left at nine, and Tom missed it by a minute. He sat on a wet bench and counted his coins. An old woman with a red boat was loading crates of onions nearby. She looked at him, pointed to the seat, and said she would take him across if he could keep the onions dry. He held his coat over them the whole way.",
"New: ants":"Ants find food without a map. A scout walks at random until it meets something worth eating. On the way home it leaves a faint trail of scent. Others follow the trail, and each one that finds food adds more scent, so the best path grows stronger. When the food runs out, no one refreshes the trail, and within an hour it has faded away.",
"New: Python code":"""def cheapest(prices: dict[str, float], limit: float) -> list[str]:
    found = []
    for shop, price in prices.items():
        if price <= limit and price != 0:
            found.append(shop)
    return sorted(found, key=lambda s: prices[s])

print(cheapest({"north": 4.5, "south": 0, "each": 9}, limit=5))""",
"Harder: the lighthouse":"Although the lighthouse had been automatic for thirty years, Margaret continued climbing its staircase every evening. She recorded the temperature, the visibility and the direction of the wind in a notebook nobody had requested. When the instruments failed during the February storm, those handwritten observations were the only reliable measurements available."}
for fam in("Practice",):
    for it in("","-Italic","-Bold"):
        f=TTFont(f"Block{fam}{it}.ttf"); f.flavor="woff2"; f.save("t.woff2")
        d=base64.b64encode(open("t.woff2","rb").read()).decode()
        css+=f"@font-face{{font-family:'Block {fam}';font-style:{'italic' if it=='-Italic' else 'normal'};font-weight:{700 if it=='-Bold' else 400};src:url(data:font/woff2;base64,{d})}}\n"
for fam in("Practice",):
    open(f"browser-{fam.lower()}.css","w").write(css+f"p,li,h1,h2,h3,h4,h5,h6,td,th,blockquote,dd,dt,figcaption{{font-family:'Block {fam}',sans-serif!important;letter-spacing:normal!important}}\n")
QUESTIONS={"New: the ferry":["What did Tom miss, and by how much?","What was the woman loading?","What did he have to do in return?"],
"New: ants":["What does a scout leave on the way home?","Why does the best path get stronger?","What happens when the food runs out?"],
"New: Python code":["Which shops are skipped?","What order is the result in?","What does the last line print?"]}
ask={PASS[k]:v for k,v in QUESTIONS.items()}
for fam in ("Curve","Color"):   # the open, curved shapes, plain and in three colours
    f=TTFont(f"open_fonts/Block{fam}.ttf"); f.flavor="woff2"; f.save("t.woff2")
    css+=f"@font-face{{font-family:'Block {fam}';src:url(data:font/woff2;base64,{base64.b64encode(open('t.woff2','rb').read()).decode()})}}\n"
order=sorted(ns["SHAPES"],key=lambda k:(len(k),k))
key="".join(f"<div class=k><b>{k}</b><span class=t>{k}</span></div>" for k in order)
open("block-font-practice.html","w").write(f"""<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Block font practice</title><meta name="claude:search" content="A practice page for an experimental reading font whose letters are tall, narrow and equal in size, with pairs such as th, ch and ee drawn as one symbol. It has sample passages with a reading timer, a word drill and a key to every symbol."><style>
{css}
:root{{color-scheme:light dark}}body{{font:16px/1.5 Inter,system-ui,sans-serif;max-width:980px;margin:auto;padding:24px 16px}}
textarea{{width:100%;box-sizing:border-box;font:inherit;height:90px}}.t{{font-family:var(--f,'Block Curve')}}
#cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:28px;margin:16px 0}}#cols div div{{line-height:1.3;font-size:var(--s);white-space:pre-wrap;overflow-wrap:anywhere}}
#key{{display:grid;grid-template-columns:repeat(auto-fill,minmax(125px,1fr));gap:8px}}.k{{display:flex;justify-content:space-between;align-items:center;border:1px solid #8886;padding:6px 12px}}.k span{{font-size:32px;line-height:1.3}}
#w{{font-size:72px;line-height:1.3}}input,select,button{{font:inherit}}h2{{font-size:18px;margin-top:32px}}</style>
<p><label><b>Block version</b> <select onchange="document.body.style.setProperty('--f',this.value)"><option value="'Block Curve'">Block Curve (open shapes)<option value="'Block Color'">Block Color (same shapes, three colours)<option value="'Block Practice'">Block 1.5 (older shapes)</select></label></p><h2>Read a sample</h2><p>Pick one font, read a passage you have not seen, and time it.</p>
<select id=p aria-label=Passage>{"".join(f'<option value="{html.escape(v)}">{k}' for k,v in PASS.items())}</select>
<select id=v aria-label=Font><option value="">All<option value=0>Normal only<option value=1>Block only</select>
<button id=g>Start timer</button> <span id=z></span><details><summary>Edit the text</summary><textarea id=i>{open('sample.txt').read().strip()}</textarea></details>
<label>Size <input type=range id=s min=8 max=48 value=22> <output id=o></output></label>
<div id=cols><div><b>Normal</b><div></div></div><div><b>Block</b><div class=t></div></div></div>
<div id=ask></div><h2>Drill: type the word shown</h2><button id=r>Reveal</button><div id=w class=t></div><input id=a autocomplete=off autocapitalize=off spellcheck=false aria-label="Your answer"> <span id=c></span>
<h2>Key</h2><div id=key>{key}</div>
<h2>Rules</h2><p>Mark inside c or g = soft (s, j). Line on the left = capital. Overline = italic in Block 1.5; the newer versions just slant.</p>
<p>{"".join(f'<span style="display:inline-block;margin:0 24px 8px 0">{w}<br><span class=t style="font-size:30px;line-height:1.2">{w}</span></span>' for w in ["make","know","night","city","page","watch","what","would"])}</p><p>Capital: <span class=t style="font-size:32px">Then</span> &nbsp; Italic: <i class=t style="font-size:32px">then</i></p><p class=t style="font-size:32px;line-height:1.3">&quot;Don't stop!&quot; 10:45, why? (yes); a-b 3.14 &amp; $20</p>
<script>
const $=x=>document.getElementById(x),W="the and that have with this from they what were when your said there each which their time will about many then them these some would make like into look more write number people water call first down side been find long came part over such take only little work know place year back give most very after thing name good sentence great think help through much before line right mean same tell follow want show also around three small does another well large must even land here home read hand spell found still learn should world school keep never city last light thought head story left few while along might close seem next open begin life always those both paper together group often run ship phone rain quick jump zero".split(" ");
let word,n=0;const upd=()=>{{document.querySelectorAll("#cols div div").forEach(d=>d.textContent=$("i").value);$("cols").style.setProperty("--s",$("s").value+"px");$("o").value=$("s").value+"px"}};
const next=()=>{{word=W[Math.floor(Math.random()*W.length)];$("w").textContent=word;$("a").value="";$("c").textContent=n+" read"}};
let t0=0;const ASK={json.dumps(ask)};$("p").onchange=()=>{{$("i").value=$("p").value;$("ask").innerHTML="";const q=ASK[$("p").value];if(q){{const o=document.createElement("ol");q.forEach(x=>o.appendChild(document.createElement("li")).textContent=x);$("ask").append("Then answer without looking back:",o)}}upd()}};
$("v").onchange=()=>document.querySelectorAll("#cols>div").forEach((d,k)=>d.hidden=$("v").value!==""&&+$("v").value!==k);
$("g").onclick=()=>{{if(t0){{const s=(performance.now()-t0)/1000;$("z").textContent=Math.round($("i").value.trim().split(/\\s+/).length*60/s)+" words per minute";t0=0;$("g").textContent="Start timer"}}else{{t0=performance.now();$("z").textContent="";$("g").textContent="Stop"}}}};
$("i").oninput=$("s").oninput=upd;$("r").onclick=()=>$("c").textContent=word;
$("a").oninput=()=>{{if($("a").value.trim().toLowerCase()===word){{n++;next()}}}};upd();next();
</script></html>""")
