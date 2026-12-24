# Excalidraw kit

Makes real `.excalidraw` files in a hand-drawn, coloured style. Plain Python, nothing to install.

- `kit.py`: the drawing library
- `check.py`: finds arrows crossing cards, text or each other, overflowing text, text half over a card, touching cards and cards outside their zone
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
- `lanes(y, lanes, steps, columns)` returns the bottom y. `l` is the lane and `c` the column, both from 0. `to` holds the targets as positions in the steps list, also from 0: `2`, or `(2, "label")`, or `(2, "label", 20)` to shift the arrow sideways, or `(2, "label", 0, True)` for one dashed arrow. Up to 6 columns read well. An arrow to another lane **and** column leaves sideways and then turns, so keep the cell beside its start free, or put the next step straight above or below. With `dash=True` an arrow from or to a dashed card is dashed too; `row` and `zrow` take `dash=True` for all their arrows. A tag `k` sits at the top left there, so arrows from above miss it.
- Shorthand: `K(colour, icon, title, body, gap, tag)` makes a card dict. `mid(c)`, `bot(c)`, `right(c)` give points on a placed card.
- `d.table(x, y, [("Column", width)], rows, title)`: clean table, returns its bottom y. `d.key(y)`: colour legend, or `d.key(y, "Dashed: suggested, not agreed yet")` when dashed means that. `d.down(last, first, colour, ygap)`: arrow from the end of one row to the start of the next.
- `d.link(a, b, colour, "label", at)`: straight arrow between two cards, up, down or sideways. `at` moves it along the side. `d.zone(..., off=300)` moves a zone's title right, so an arrow can enter the first card.
- `top, low, y = d.gates(y, colour, title, steps, fails, words, icon)`: numbered steps with a card under each for when it fails, or `None`. `d.turn(top[-1], next_top[0], colour, ygap)` leads from it to the next zone.
- `d.card(x, y, w, card, h)` returns the placed card. `d.row(cards, x, y, w, gap)` returns a list of them. `d.ch(card, w)[3]` is the height a card needs, to make a few equal.
- Lower level: `d.card`, `d.row`, `d.zone`, `d.label`, `d.text`, `d.arrow`, `icon`.
- Colours: blue, purple, orange, yellow, green, red, grey.
- Icons: firewall server db cloud globe person people phone chat mail lock key shield bolt battery clock laptop doc check cross warn bug usb money cart box tag wrench wifi undo calendar search plug gear router fire branch chart play code rocket.
