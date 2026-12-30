"""Builds same-space.html: many fonts, same box, same amount of text; the reader ranks them. Usage: python3 versus.py fontdir"""
import base64, io, json, sys
from fontTools.ttLib import TTFont
from compare import FREQ
from PIL import ImageFont
N = sys.argv[1]; L = "/usr/share/fonts/truetype/liberation/Liberation"
F = [("times", "Times", L + "Serif-Regular.ttf", 1.15), ("block", "Block", "BlockPractice.ttf", .75), ("dserif", "Times + combos", "classic/DenseSerif.ttf", 1.15),
     ("dsans", "Narrow sans + combos", "classic/DenseSans.ttf", 1.15), ("narrow", "Narrow sans (Roboto Condensed)", N + "/roboto-condensed-latin-500-normal.ttf", 1.15),
     ("book", "Book serif (Source Serif)", N + "/source-serif-4-latin-400-normal.ttf", 1.15), ("helv", "Helvetica style (Liberation Sans)", L + "Sans-Regular.ttf", 1.15),
     ("code", "Narrow coding font (Iosevka)", N + "/iosevka-latin-500-normal.ttf", 1.15), ("mono", "Courier-width coding font (Liberation Mono)", L + "Mono-Regular.ttf", 1.15)]
T = """The old ferry left the harbour just after nine, carrying forty people and a crate of oranges. Nobody spoke much. A boy near the rail counted the lights along the shore until fog covered them, and then he began to count the seconds between each low call of the horn, writing every number on the back of his ticket with a short pencil.
My grandmother kept bees behind the kitchen, eight white boxes in a crooked row. She never wore gloves. When the weather turned she would press her ear against the wood and listen, and from the sound alone she could tell us which family would last the winter and which one we should feed with sugar water before the first hard frost came.
The library closes early on Fridays, so we met at the north door around four. She had found three maps of the valley, each drawn by a different hand, and none of them agreed about the river. One showed a bridge that no longer stands. Another had a road running straight through what everybody knows is the middle of the lake.
Bread is mostly patience. Mix the flour and water, then leave them alone for an hour before you add the salt. Fold the dough each time it spreads, and wait again. A cool room is better than a warm one, because slow bread tastes of something. Bake it darker than you think you should, and do not cut the loaf until it has gone quiet.
Our train stopped outside the town for no reason we could see. Through the window there was a field, a fence, and one brown horse that looked at us without interest. After twenty minutes the guard came through and said a tree was down across the line. He seemed pleased about it, as though he had been waiting years for a tree.
She learned to repair clocks from a man who hardly talked. He would set a broken movement on the table, point to it, and go out to feed his birds. If she had found the fault by the time he returned, he nodded. If she had not, he sat down beside her and they looked at it together until one of them began to laugh at the answer.
Sound moves faster through water than through air, which is why a swimmer cannot tell where a boat is coming from. Both ears hear the engine at nearly the same moment, and the brain, which usually compares the two, has nothing to work with. The noise seems to come from everywhere at once, or from inside your own head.
The house at the end of our street has been for sale since March. People arrive, walk around it slowly, and drive away. My brother thinks the stairs are the problem, since they are steep and turn twice. I think it is the garden. Somebody planted it with great care, and strangers can feel that they would only disappoint it.
In the second week the snow was too deep for the truck, so we carried the mail up by hand. It took most of a morning. At each cabin somebody offered soup, and it would have been rude to refuse, so by the last door we could hardly walk. There were eleven letters that day, and nine of them turned out to be bills.
A good map leaves things out. If it showed every stone and puddle it would be as large as the country and about as useful. What the reader wants is a choice made by somebody careful: this road matters, that one floods, here is water you can drink. The empty parts are not mistakes. They are the maker telling you to keep moving.
The choir practised in a room above the bakery, and by the third song everyone was hungry. The teacher knew this and used it. Sing the hard page cleanly, she told them, and we can stop. They never sang better than in those last ten minutes, with the smell of warm rolls rising through the floor and the light going out of the sky.
He bought the boat for less than the price of a bicycle and soon found out why. Water came in along both sides whenever anyone sat down. All spring he scraped, filled and painted, and in June he rowed it proudly to the middle of the pond, where it stayed dry for almost an hour before it settled, quite gently, on to the mud.""".split("\n")
assert len(T) == 12 and all(len(t) > 305 for t in T), [len(t) for t in T]
def em(p): f = ImageFont.truetype(p, 200); s = " ".join(T); return f.getlength(s) / len(s) / 200
css, data = "", []
for id, name, p, line in F:
    f = TTFont(p); f.flavor = "woff2"; b = io.BytesIO(); f.save(b)
    css += f"@font-face{{font-family:{id};src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()})}}\n"
    data.append(dict(id=id, name=name, line=line, em=em(p)))
h = open("versus_template.html").read()
for a, b in (("/*FONTS*/", css), ("/*DATA*/", json.dumps(data)), ("/*TEXTS*/", json.dumps(T))): assert h.count(a) == 1; h = h.replace(a, b)
open("same-space.html", "w").write(h); print(len(h) // 1000, "KB")
