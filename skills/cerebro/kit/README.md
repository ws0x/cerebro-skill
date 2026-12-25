# Excalidraw kit

Makes real `.excalidraw` files in a hand-drawn, coloured style. Plain Python, nothing to install.

- `kit.py`: the drawing library
- `check.py`: finds arrows crossing cards, text or each other, arrows that end in the air, overflowing text, text half over a card, touching cards, cards outside their zone or the page, and zones over each other. It hints at rows of numbered steps without an arrow
- `render.py`: PNG preview with the real Excalidraw engine, for checking only. It uses the Edge, Chrome or Chromium on the computer

## Use

```python
import sys; sys.path.insert(0, r"KIT")              # not needed when scripts/draw.py runs it
from kit import *
d = D(1)                                            # any seed number
d.head("server", "blue", "Title", "Grey subtitle", [("green", "Label", "Value")])
card = dict(c="blue", i="db", t="Title", b="Body text", gap=False, k="optional tag")
row, y = d.zrow(0, "blue", "Zone title", [card, card], "blue", "server", "grey note")
y = d.tree(y + 24, "purple", "Zone title", "Question?", [("branch label", card, card)])
y = d.lanes(y + 24, [("Lane", "blue", "person")], [dict(l=0, c=0, card=card, to=[(1, "label", 0)]), dict(l=0, c=1, card=card)], 6)
d.save("out.excalidraw")
```

- `gap=True` draws a dashed card: missing, planned or not proven.
- `lanes(y, lanes, steps, columns)` returns the bottom y. `l` is the lane and `c` the column, both from 0. `to` holds the targets as positions in the steps list, also from 0: `2`, or `(2, "label")`, or `(2, "label", 20)` to shift the arrow sideways, or `(2, "label", 0, True)` for one dashed arrow. Up to 6 columns read well. Going back, or past a card in the same lane, runs under the row by itself. Two arrows from one card stand apart, so "yes" and "no" stay readable. `d.placed` holds the placed cards afterwards, for a `d.route` of your own. A skip to a lower lane needs its column free on the way. With `dash=True` an arrow from or to a dashed card is dashed too; `row` and `zrow` take `dash=True` for all their arrows. A tag `k` sits at the top left, so arrows from above miss it.
- Shorthand: `K(colour, icon, title, body, gap, tag)` makes a card dict. `mid(c)`, `bot(c)`, `right(c)` give points on a placed card.
- `d.table(x, y, [("Column", width)], rows, title)`: clean table, returns its bottom y. `d.key(y)`: colour legend, `d.key(y, "Dashed: suggested, not agreed yet")` when dashed means that, `d.key(y, judge=True)` when colours mean how urgent it is, `d.key(y, means={"green": "Protected"})` for your own meanings. `d.down(last, first, colour, ygap)`: arrow from the end of one row to the start of the next.
- `d.link(a, b, colour, "label", at)`: arrow between two cards. Straight when they share a side, else with one bend. `at` moves it along the side.
- `d.route(a, b, colour, "label", side=("right", "top"), via=x_or_y, at=(0, 0))`: an arrow with bends when you want to choose the way: the sides it leaves and enters, and where the long piece runs. `d.loop(card, colour, "label")`: from a card back to itself. All of them, and `down` and `turn`, take `dash=True`.
- `d.zone(..., off=300)` moves a zone's title right, so an arrow can enter the first card.
- `top, low, y = d.gates(y, colour, title, steps, fails, words, icon)`: numbered steps with a card under each for when it fails, or `None`. `words` holds what each failure arrow says, else "no". `join="blue"` also draws the arrows between the steps, `join=["paid", None]` with labels. `d.turn(top[-1], next_top[0], colour, ygap)` leads from it to the next zone.
- `y = d.bars(y, colour, title, [("Search query", 120, 340, "red"), ("Wait for bank", 460, 900, "orange", "wait")], "ms")`: a timeline to scale, each bar with name, start and length. Waiting is white and dashed. Each bar needs its proof line `- Bar: Search query => ...`.
- `y = d.tree(y, colour, title, "Question?", [("answer", card, card)])`: one question and what follows from each answer.
- `d.card(x, y, w, card, h)` returns the placed card. `d.row(cards, x, y, w, gap)` returns a list of them. `d.ch(card, w)[3]` is the height a card needs, to make a few equal.
- Text in any script fits its card, and long file names break at `/`, `.` and `_`. Arabic and Hebrew sit on the right of their card. The order of the page stays left to right.
- Lower level: `d.card`, `d.row`, `d.zone`, `d.label`, `d.text`, `d.arrow`, `icon`.
- Colours: blue, purple, orange, yellow, green, red, grey.
- Icons: firewall server db cloud globe person people phone chat mail lock key shield bolt battery clock laptop doc check cross warn bug usb money cart box tag wrench wifi undo calendar search plug gear router fire branch chart play code rocket.
