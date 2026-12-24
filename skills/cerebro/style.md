# Style

The look is hand-drawn, coloured and calm. The kit already sets the font, line and fills, so use it for everything. Its [README](kit/README.md) lists all helpers and icons.

## Start from this

```python
from kit import *                                # nothing else but math. draw.py finds the kit
d = D(5)                                         # any seed
d.head("lock", "blue", "ABC-05: Project Name, login journey", "One grey sentence with the main idea.",
       [("blue", "Fact", "Value"), ("red", "Fact", "Value")])
row1, y = d.zrow(0, "blue", "In the browser", [K("blue", "laptop", "Login page", "Asks for email and password.", k="1"),
                                               K("blue", "chat", "Press Sign in", "POST /api/login.", k="2")], "blue", "laptop")
gap = y + 28
row2, y = d.zrow(y + 56, "purple", "On the server", [K("purple", "code", "Check password", "lib/auth.ts", k="3")], None, "server")
d.down(row1[-1], row2[0], "blue", gap)           # end of one row to the start of the next
y = d.table(0, y + 34, [("Column", 300), ("Column", 500)], [("a", "b")], "Table title")
d.key(y + 30)                                    # colour legend
d.save("ABC-05.excalidraw")
```

- The page is 1560 wide. `zrow` is a titled zone with a row of equal cards. Its arrow colour is `None` when the cards aren't steps.
- Steps that can fail: `d.gates` puts a red card under each step, as in the kit's README.
- For a free layout place cards with `d.card(x, y, w, K(...), h)`, then draw the zone behind them: `at = len(d.e)` before the cards, `d.zone(x, y, w, h, colour, title, at, icon)` after.
- `d.link(a, b, colour, "label", at)` joins two cards with a straight arrow. `at` is its x, or its y when they are side by side. For bends use `d.arrow([(x, y), ...], colour, a["id"], b["id"])` and stop 4 px before a card.
- `d.link(..., dash=True)` and `d.arrow(..., dash=True)` draw a connection that is planned or not confirmed. So do `d.zrow(..., dash=True)`, and `d.lanes(..., dash=True)` for the arrows from or to a dashed card. Give every `d.arrow` between cards both ids, or its proof can't be checked.
- `K(..., gap=True)` is dashed: missing, planned, switched off or not confirmed. Say which in the card.
- Missing icon? Take the closest one. Changes inside the kit are lost at the next update.

## Colours, the same in every diagram

blue = people and clients, purple = logic, green = data and files, orange = outside services, yellow = decisions and deployment, red = errors and risks, grey = notes. In a journey, green may also mean "it is good again".

`audit` and `security` judge, so their colours do too: red = fix now, orange = plan it, grey = small or a neutral part, green = solid. End those with this key instead of `d.key`:

```python
for x, c, t in [(0, "red", "Fix now"), (150, "orange", "Plan it"), (300, "grey", "Small, or just a part"), (530, "green", "Solid")]:
    d.rect(x, y + 30, 30, 20, C[c][0], C[c][1]); d.text(x + 38, y + 30, t, 15, "#757575")
```

## Words

- Short and simple. A card has a title and at most 3 short lines. Use the project's real names.
- Titles inside one diagram are unique, because the proof is looked up by title.
- The subtitle says the main idea in one sentence. The chips hold 2 or 3 facts a manager would ask about.

## Layout

- Read from top to bottom and left to right. Number the steps of a journey.
- Label an arrow only when its meaning isn't obvious. Between two cards in a row there is room for one short word. Arrows never cross a card, a text or each other.
- Keep at least 28 px between zones. When it gets crowded, cut content before shrinking space.
- An arrow entering a zone from above can hit its title. Move the title with `d.zone(..., off=300)`.
- Tables are straight and plain, never hand-drawn.
