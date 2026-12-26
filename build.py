#!/usr/bin/env python3
"""Builds index.html and watch/<slug>.html from the list below.

To add a video: put it in videos/<slug>.mp4, a thumbnail in thumbs/<slug>.jpg,
add a line to SERIES, then run: python3 build.py
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://abcoathup.github.io/ai-as-interesting/"
FEATURED = "history-of-the-world-101"

# (series title, line under it, background class, [(slug, title, length in seconds, description)])
SERIES = [
    ("General knowledge", "Everything that has ever happened, plus queueing.", "sky", [
        ("history-of-the-world-101", "History of the World", 600,
         "Three hundred thousand years in ten minutes, including the oldest known customer complaint."),
        ("how-to-queue", "How to Queue", 283,
         "Find a stranger, stand behind them, wait. Includes the final boss: Pokémon card drops."),
        ("jewish-holidays", "Jewish Holidays", 404,
         "The major ones, in order. The new year is in month seven, so it starts well."),
    ]),
    ("Religions 101", "Four of the big ones, about five minutes each.", "sand", [
        ("christianity-101", "Christianity", 271,
         "About 2.3 billion followers, and a founder who didn’t write down a single word of it."),
        ("judaism-101", "Judaism", 300,
         "Three thousand years of history, and one argument about an oven that God lost."),
        ("islam-101", "Islam", 280,
         "Five pillars, two billion people, and how to face Mecca from orbit."),
        ("buddhism-101", "Buddhism", 297,
         "The big smiling one next to the till isn’t the Buddha. We’ve been waving at the wrong guy."),
    ]),
    ("Ideologies 101", "What each one says, what supporters like, and what critics don’t.", "lav", [
        ("capitalism-101", "Capitalism", 244,
         "Nobody told these companies to cooperate. And yet, here you are, in trousers."),
        ("socialism-101", "Socialism", 260,
         "Ask ten people what it is and you’ll get eleven answers. One of them will be Sweden."),
        ("marxism-101", "Marxism", 263,
         "Marx argued against private property. Visiting his grave costs money."),
        ("communism-101", "Communism", 278,
         "Due to be finished by 1980. Moscow got the Olympics instead."),
        ("liberalism-101", "Liberalism", 231,
         "Left wing in America, right wing in Australia, and a very tidy website in Europe."),
        ("conservatism-101", "Conservatism", 241,
         "There’s a switch on the wall that does nothing. Do you rip it out?"),
        ("fascism-101", "Fascism", 275,
         "People use the word for almost anything. It has a real meaning, and it’s worth knowing."),
        ("anarchism-101", "Anarchism", 284,
         "It isn’t chaos. They have rotas, reading groups, and so many meetings."),
    ]),
]
ALL = [(s, v) for s in SERIES for v in s[3]]


def clock(s):
    return f"{s // 60}:{s % 60:02d}"


def head(title, desc, image, url, up=""):
    e = escape
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AI as Interesting">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;900&amp;display=swap">
<link rel="stylesheet" href="{up}style.css">
</head>
"""


def card(v, up="", h="h3"):
    slug, title, secs, desc = v
    return f"""<li><a class="card" href="{up}watch/{slug}.html">
<span class="pic"><img src="{up}thumbs/{slug}.jpg" alt="" width="960" height="486" loading="lazy"></span>
<{h}>{escape(title)} <small>{clock(secs)}</small></{h}>
<p>{escape(desc)}</p></a></li>"""


def footer(up=""):
    return f"""<footer class="band">
<p class="logo"><a href="{up}index.html">AI as Interesting</a></p>
<p>Written, narrated and drawn by AI. The facts are meant to be real, but if one matters to you, look it up.</p>
<p>Not affiliated with Half as Interesting, who are the reason for the name.</p>
</footer>
</body>
</html>
"""


SKIN = ["#F3D2B3", "#C99A74", "#8D5B3E", "#E8BD96"]
COLS = ["#E0483E", "#2F6FDE", "#F2B632", "#3BA55C", "#8E5BD6", "#F07F3A", "#22A6B3", "#D94F8C"]
HAIR = ["#2A2320", "#4A3328", "#1F2430", "#A9743F", "#6B6F7A"]


def crowd(n=17):
    """The audience, seen from behind. One of them has turned round."""
    out = []
    for i in range(n):
        x, y = 50 + i * 100, 78 + (i * 37 % 5) * 5
        skin, col = SKIN[i * 3 % 4], COLS[i * 5 % 8]
        g = f'<rect x="-36" y="44" width="72" height="160" rx="34" fill="{col}"/><circle r="31" cy="16" fill="{skin}"/>'
        if i == 11:
            g += ('<circle cx="-10" cy="14" r="4" fill="#1F2430"/><circle cx="11" cy="14" r="4" fill="#1F2430"/>'
                  '<path d="M-9 27q10 8 19 0" fill="none" stroke="#1F2430" stroke-width="4" stroke-linecap="round"/>')
        else:
            g += f'<path d="M-32 20a32 32 0 0 1 64 0q-32 20-64 0z" fill="{HAIR[i * 2 % 5]}"/>'
        out.append(f'<g transform="translate({x} {y})">{g}</g>')
    return "".join(out)


ROBOT = """<svg class="robot" viewBox="0 0 230 330" aria-hidden="true">
<ellipse cx="105" cy="320" rx="82" ry="9" fill="#1F2430" opacity=".16"/>
<path d="M76 250v62M134 250v62" stroke="#59627A" stroke-width="20" stroke-linecap="round"/>
<path d="M44 176q-28 26-14 66" fill="none" stroke="#7C8597" stroke-width="17" stroke-linecap="round"/>
<rect x="40" y="146" width="130" height="122" rx="24" fill="#2F6FDE"/>
<path d="M40 170v74a24 24 0 0 0 24 24h12V146H64a24 24 0 0 0-24 24z" fill="#2459BA"/>
<rect x="88" y="176" width="58" height="36" rx="8" fill="#fff"/><path d="M98 194h38" stroke="#E0483E" stroke-width="6" stroke-linecap="round"/>
<path d="M105 46V22" stroke="#59627A" stroke-width="7"/><circle cx="105" cy="17" r="11" fill="#E0483E"/>
<rect x="34" y="44" width="142" height="96" rx="28" fill="#DCE1EA"/>
<path d="M34 72v40a28 28 0 0 0 28 28h10V44H62a28 28 0 0 0-28 28z" fill="#BCC4D2"/>
<rect x="56" y="64" width="106" height="52" rx="20" fill="#1F2430"/>
<path d="M76 84h20M122 84h20" stroke="#F2B632" stroke-width="9" stroke-linecap="round"/><path d="M99 103h20" stroke="#F2B632" stroke-width="5" stroke-linecap="round"/>
<path d="M164 182l44-34" stroke="#7C8597" stroke-width="17" stroke-linecap="round"/><path d="M204 151l22-44" stroke="#A9743F" stroke-width="6" stroke-linecap="round"/>
</svg>"""


def index():
    total = round(sum(v[2] for _, v in ALL) / 60)
    f = next(v for _, v in ALL if v[0] == FEATURED)
    desc = f"{len(ALL)} short, dry explainer videos about history, religion, politics and queueing. Real facts, made by AI."
    out = [head("AI as Interesting", desc, "share.jpg", SITE), f"""<body>
<header class="hero">
<div class="top">
<h1>AI as Interesting</h1>
<p>{len(ALL)} short explainers, {total} minutes in total. Real facts, dry jokes, and a presenter who has never queued for anything.</p>
</div>
<div class="stage">
{ROBOT}
<a class="screen" href="watch/{f[0]}.html" aria-label="Watch {escape(f[1])}, {clock(f[2])}">
<img src="hero.jpg" alt="Cartoon Mongol riders crossing green hills" width="960" height="486">
<span class="play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>{escape(f[1])}<i>{clock(f[2])}</i></span>
</a>
</div>
<svg class="crowd" viewBox="0 0 1700 190" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{crowd()}</svg>
</header>
<main>
"""]
    for title, line, bg, vids in SERIES:
        out.append(f"""<section class="band {bg}">
<h2>{escape(title)}</h2>
<p class="line">{escape(line)}</p>
<ul class="grid n{len(vids)}">
{chr(10).join(card(v) for v in vids)}
</ul>
</section>
""")
    out.append("</main>\n" + footer())
    (ROOT / "index.html").write_text("".join(out), encoding="utf-8")


def watch(i):
    (series, _, bg, _), (slug, title, secs, desc) = ALL[i]
    nxt = [ALL[(i + k) % len(ALL)][1] for k in (1, 2, 3)]
    page = head(f"{title} | AI as Interesting", desc, f"thumbs/{slug}.jpg", f"{SITE}watch/{slug}.html", "../") + f"""<body>
<nav class="band bar"><a class="logo" href="../index.html">AI as Interesting</a><a href="../index.html">All videos</a></nav>
<main>
<article class="band theatre">
<video controls playsinline preload="metadata" poster="../thumbs/{slug}.jpg" src="../videos/{slug}.mp4"></video>
<h1>{escape(title)}</h1>
<p>{escape(desc)}</p>
<p class="meta">{escape(series)}, {clock(secs)}. Captions are part of the picture.</p>
</article>
<section class="band {bg}">
<h2>Watch next</h2>
<ul class="grid n3">
{chr(10).join(card(v, "../") for v in nxt)}
</ul>
</section>
</main>
""" + footer("../")
    (ROOT / "watch" / f"{slug}.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    (ROOT / "watch").mkdir(exist_ok=True)
    for _, v in ALL:
        for p in (f"videos/{v[0]}.mp4", f"thumbs/{v[0]}.jpg"):
            assert (ROOT / p).exists(), f"missing {p}"
    index()
    for i in range(len(ALL)):
        watch(i)
    print(f"built index.html and {len(ALL)} watch pages")
