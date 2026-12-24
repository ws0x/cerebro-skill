"""Draws the banner and the buttons of the README: python -X utf8 docs/art/make.py

Change a text or a colour here and run it again. It needs only Python. The font is Excalifont, inside each file,
because GitHub shows these as pictures and loads nothing from outside.
"""
import base64
import pathlib
import random

HERE = pathlib.Path(__file__).parent
FONT = next((HERE.parent.parent / "skills/cerebro/kit/renderer/fonts/Excalifont").glob("*a88b72a24fb54c9f94e3b5fdaa7481c9.woff2"))
FACE = f"@font-face{{font-family:X;src:url(data:font/woff2;base64,{base64.b64encode(FONT.read_bytes()).decode()})}}"
COLOURS = {"blue": ("#4a9eed", "#dbeeff", "#1d4ed8"), "purple": ("#8b5cf6", "#e9e1ff", "#5b21b6"), "green": ("#22c55e", "#d6fbe9", "#166534"),
           "yellow": ("#f59e0b", "#fff3c9", "#92400e"), "red": ("#ef4444", "#ffdcdc", "#991b1b")}


def box(x, y, w, h, stroke, fill, seed, r=18, width=2.4):
    """A rounded box drawn twice by an unsteady hand."""
    rnd, out = random.Random(seed), []
    for k in range(2):
        j = lambda: rnd.uniform(-1.6, 1.6)  # noqa: E731
        d = (f"M{x+r+j():.1f} {y+j():.1f} Q{x+w/2:.1f} {y+j()*1.5:.1f} {x+w-r+j():.1f} {y+j():.1f} Q{x+w+j():.1f} {y+j():.1f} {x+w+j():.1f} {y+r+j():.1f} "
             f"Q{x+w+j()*1.5:.1f} {y+h/2:.1f} {x+w+j():.1f} {y+h-r+j():.1f} Q{x+w+j():.1f} {y+h+j():.1f} {x+w-r+j():.1f} {y+h+j():.1f} "
             f"Q{x+w/2:.1f} {y+h+j()*1.5:.1f} {x+r+j():.1f} {y+h+j():.1f} Q{x+j():.1f} {y+h+j():.1f} {x+j():.1f} {y+h-r+j():.1f} "
             f"Q{x+j()*1.5:.1f} {y+h/2:.1f} {x+j():.1f} {y+r+j():.1f} Q{x+j():.1f} {y+j():.1f} {x+r+j():.1f} {y+j():.1f}Z")
        out.append(f'<path d="{d}" fill="{fill if not k else "none"}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>')
    return "".join(out)


def text(x, y, t, size, fill, extra=""):
    t = t.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{t}</text>'


def save(name, w, h, body, title, css=""):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title>'
           f"<style>{FACE}text{{font-family:X,'Comic Sans MS',cursive}}.m{{font-family:ui-monospace,Consolas,Menlo,monospace}}{css}</style>{body}</svg>\n")
    (HERE / name).write_text(svg, encoding="utf-8", newline="\n")


# Small drawings, each about 60 wide with its middle at 0,0
ICONS = {
    "idea": '<path d="M-14 12C-26 2-26-26 0-28 26-26 26 2 14 12L12 20H-12Z"/><path d="M-10 27H10M-6 33H6M-7 4L0-8 7 4M0-8V20"/>',
    "look": '<circle cx="-6" cy="-6" r="21"/><path d="M10 10L28 29M-17-9Q-12-19-2-18"/>',
    "judge": '<path d="M0-30L25-20C26 4 18 22 0 32-18 22-26 4-25-20Z"/><path d="M-11 0L-3 9 12-9"/>',
    "decide": '<path d="M0 32V4M0 4C0-10-22-6-22-24M0 4C0-10 22-6 22-24M-30-16L-22-26-13-17M13-17L22-26 30-16"/>',
}


def icon(name, x, y, colour, size=1.0):
    return f'<g transform="translate({x} {y}) scale({size})" fill="#fff" stroke="{colour}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>'


def hero():
    w, h = 1280, 500
    dots = '<pattern id="d" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.3" fill="#e6e0d2"/></pattern>'
    b = [f"<defs>{dots}</defs>", box(8, 8, w - 16, h - 16, "#cfc7b6", "#fffdf7", 1, 30, 2), f'<rect x="22" y="22" width="{w-44}" height="{h-44}" rx="22" fill="url(#d)"/>']
    b += [icon("look", 92, 112, "#7c3aed", 1.35), text(144, 140, "Cerebro", 92, "#1e1e1e")]
    b += [text(56, 206, "See how your software really works.", 28, "#495057"), text(56, 244, "Decide what to build next.", 28, "#495057")]
    x = 56
    for n, (t, c, wide) in enumerate([("Understand", "blue", 164), ("Judge", "purple", 108), ("Decide", "yellow", 118)]):
        s, f, d = COLOURS[c]
        b.append(f'<g class="chip" style="animation-delay:{0.2+n*0.25}s">' + box(x, 288, wide, 52, s, f, n + 5, 16) + text(x + wide / 2, 322, t, 24, d, 'text-anchor="middle"') + "</g>")
        x += wide + 18
    b += [text(56, 398, "Every box has its proof.", 24, "#166534"), text(56, 432, "12 ways to look at a project, from idea to live.", 21, "#868e96")]
    # The terminal. Every line has a fixed length, so it fits with any font.
    tx, ty, tw, th = 590, 62, 640, 376
    b += [box(tx, ty, tw, th, "#343a40", "#1e1e2e", 9, 22), *(f'<circle cx="{tx+30+i*24}" cy="{ty+28}" r="7" fill="{c}"/>' for i, c in enumerate(("#ff6b6b", "#ffd43b", "#51cf66")))]
    b.append(text(tx + tw / 2, ty + 34, "from one sentence to a plan", 17, "#8b8fa3", 'text-anchor="middle"'))
    unit, at = 11.4, 0.6
    typed = [("> /cerebro blueprint: parents say yes to", "#f8f9fa", 1.6), ("  school trips without paper slips", "#f8f9fa", 1.2)]
    said = [("? 7 questions in one message, with suggestions", "#74c0fc"), ("+ 6 drawings, and each box says where it's from", "#b197fc"), ("+ 24 tasks in 5 steps, each with a check", "#ffd43b"), ("= Ready for you, or any agent, to build", "#69db7c")]
    y, clips = ty + 92, []
    for n, (t, c, took) in enumerate(typed):
        clips.append(f'<clipPath id="c{n}"><rect class="type" style="animation-duration:{took}s;animation-delay:{at}s;animation-timing-function:steps({len(t)})" x="{tx+30}" y="{y-24}" width="{len(t)*unit+4:.0f}" height="34"/></clipPath>')
        b.append(f'<g clip-path="url(#c{n})">' + text(tx + 30, y, t.replace("  ", "\u00a0\u00a0"), 19, c, f'class="m" textLength="{len(t)*unit:.0f}"') + "</g>")
        y, at = y + 32, at + took
    y += 20
    for t, c in said:
        at += 0.7
        b.append(f'<g class="line" style="animation-delay:{at:.1f}s">' + text(tx + 30, y, t, 19, c, f'class="m" textLength="{len(t)*unit:.0f}"') + "</g>")
        y += 42
    b.append(f'<rect class="caret" x="{tx+30}" y="{y-20}" width="11" height="22" fill="#ced4da"/>')
    css = ("@keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}@keyframes blink{50%{opacity:0}}"
           ".chip,.line{animation:in .5s both}.type{transform-box:fill-box;transform-origin:left;animation:grow both}.caret{animation:blink 1.1s steps(1) infinite}"
           "@media (prefers-reduced-motion:reduce){.chip,.line,.type,.caret{animation:none}}")
    save("hero.svg", w, h, "<defs>" + "".join(clips) + "</defs>" + "".join(b), "Cerebro: see how your software really works, and decide what to build next", css)


def buttons():
    for n, (name, ic, c, head, sub) in enumerate([("idea", "idea", "yellow", "I have an idea", "Plan it before any code"), ("code", "look", "blue", "I have code", "See how it really works"),
                                                 ("judge", "judge", "purple", "Is it well built?", "Find what will hurt later"), ("decide", "decide", "green", "What should change?", "Choose, build, check")]):
        s, f, d = COLOURS[c]
        body = box(6, 6, 608, 138, s, f, 20 + n, 24, 3) + icon(ic, 74, 74, s, 1.15) + text(134, 70, head, 38, d) + text(134, 110, sub, 25, "#495057")
        body += f'<path d="M556 58L574 75 556 92" fill="none" stroke="{s}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        save(f"{name}.svg", 620, 150, body, f"{head} {sub}")


hero()
buttons()
print("Drawn:", ", ".join(sorted(p.name for p in HERE.glob("*.svg"))))
