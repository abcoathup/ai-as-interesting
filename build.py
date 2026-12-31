#!/usr/bin/env python3
"""Builds every page of the site from the lists below.

To add a video: put it in videos/<slug>.mp4 and a thumbnail in thumbs/<slug>.jpg,
add an entry to a theme, then run: python3 build.py && python3 share.py
To add a theme: add a block to THEMES. It gets its own page and a link in the menu.
Tags get a page each as soon as a video uses them.
podcast.xml, the video podcast, gets every video too. podcast-dates.json remembers
when each one was published, so commit it with the rest.
"""
import hashlib
import json
import re
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://abcoathup.github.io/ai-as-interesting/"
FEATURED = "history-of-the-world-101"
HAI = '<a href="https://www.youtube.com/@halfasinteresting">Half as Interesting</a>'


# The stylesheet's address changes whenever its content does, so a phone
# never shows a new page with an old, cached stylesheet.
CSS = "style.css?v=" + hashlib.sha256((ROOT / "style.css").read_bytes()).hexdigest()[:10]


def V(slug, title, secs, desc, *tags):
    return dict(slug=slug, title=title, secs=secs, desc=desc, tags=tags)


# The theme with home=True is shown in full on the home page. The others get a page each.
THEMES = [
    dict(slug="history", title="History", bg="sky", home=True,
         line="Everything that has ever happened, abridged.", videos=[
        V("history-of-the-world-101", "History of the World", 600,
          "Three hundred thousand years in ten minutes, including the oldest known customer complaint.",
          "Ancient world", "Revolutions", "Space"),
        V("history-of-money", "History of Money", 668,
          "Shells, chocolate, and a stone at the bottom of the sea. Whatever we use for money, somebody fakes it.",
          "Economics", "Ancient world", "Australia"),
        V("history-of-maths", "History of Maths", 776,
          "Somebody finds a new kind of number, and everybody says it isn’t a number. Repeat for two and a half thousand years.",
          "Maths", "Ancient world"),
        V("history-of-ai", "History of AI", 922,
          "The thinking machine has been due any day now since 1956. It’s basically a train.",
          "Maths", "Philosophy"),
        V("history-of-yoga", "History of Yoga", 704,
          "Downward dog used to be an elephant, the mat is carpet underlay, and the ancient text was eaten by ants.",
          "Ancient world", "Philosophy", "Animals"),
        V("sanskrit-101", "Sanskrit", 594,
          "Four thousand rules, a form for exactly two lions, and a king who misheard his wife and ordered sweets.",
          "Language", "Ancient world", "Animals"),
        V("history-of-recorded-music", "History of Recorded Music", 601,
          "Soot, tinfoil, insects, rust, and the same album bought eight times. MiniDisc gets a fair hearing.",
          "Music and film", "Space", "Animals"),
        V("history-of-recorded-video", "History of Recorded Video", 531,
          "Betamax, VHS, films played with a needle, and the time somebody taped over the moon landing.",
          "Music and film", "Space", "Britain"),
        V("great-emu-war", "The Great Emu War", 456,
          "In 1932, the Australian Army took machine guns to twenty thousand birds. The birds won.",
          "Australia", "Animals"),
        V("obscure-countries", "Obscure Countries", 624,
          "Liberland, Westarctica and Floptropica. One has a fallen shower, one has a fake embassy, and one doesn’t exist.",
          "Australia", "Philosophy", "Slang"),
        V("history-of-cricket", "History of Cricket", 635,
          "Somebody does something ridiculous, everybody is furious, and then there’s a Law. Repeat until tea.",
          "Australia", "Britain"),
        V("melbourne-transport-101", "Melbourne Transport", 582,
          "The world’s largest tram network, an airport with no train, and a bridge that eats trucks.",
          "Australia"),
    ]),
    dict(slug="religion", title="Religion", bg="sand",
         line="The big ones, plus a calendar that needed its own video.", videos=[
        V("christianity-101", "Christianity", 271,
          "About 2.3 billion followers, and a founder who didn’t write down a single word of it.",
          "Holidays", "Ancient world"),
        V("judaism-101", "Judaism", 300,
          "Three thousand years of history, and one argument about an oven that God lost.",
          "Judaism", "Food", "Animals"),
        V("jewish-holidays", "Jewish Holidays", 404,
          "The major ones, in order. The new year is in month seven, so it starts well.",
          "Judaism", "Holidays", "Animals"),
        V("islam-101", "Islam", 280,
          "Five pillars, two billion people, and how to face Mecca from orbit.",
          "Holidays", "Space", "Maths"),
        V("buddhism-101", "Buddhism", 297,
          "The big smiling one next to the till isn’t the Buddha. We’ve been waving at the wrong guy.",
          "Philosophy"),
        V("hinduism-101", "Hinduism", 369,
          "No founder, no single rule book, and somewhere between one god and 330 million of them.",
          "Holidays", "Animals", "Ancient world"),
        V("sikhism-101", "Sikhism", 374,
          "Ten teachers, one very well looked after book, and free lunch for up to a hundred thousand people a day.",
          "Food"),
        V("taoism-101", "Taoism", 359,
          "The way that can be explained isn’t the way. Here’s six minutes explaining it.",
          "Philosophy", "Animals", "Ancient world"),
        V("shinto-101", "Shinto", 358,
          "Eight million kami, a sun that had to be lured out of a cave, and a blessing for your laptop.",
          "Animals"),
        V("jainism-101", "Jainism", 428,
          "Hurt nothing, own little, and look at a potato the way a detective would.",
          "Food", "Animals", "Ancient world"),
        V("hare-krishna-101", "Hare Krishna", 437,
          "A man of nearly 70 gets on a cargo ship with seven dollars and an umbrella. Within two years, he’s on stage with the Grateful Dead.",
          "Food", "Music and film"),
    ]),
    dict(slug="politics", title="Politics", bg="lav",
         line="Ideologies: what each one says, what supporters like, and what critics don’t.", videos=[
        V("capitalism-101", "Capitalism", 244,
          "Nobody told these companies to cooperate. And yet, here you are, in trousers.",
          "Economics"),
        V("socialism-101", "Socialism", 260,
          "Ask ten people what it is and you’ll get eleven answers. One of them will be Sweden.",
          "Economics", "Britain", "Animals"),
        V("marxism-101", "Marxism", 263,
          "Marx argued against private property. Visiting his grave costs money.",
          "Karl Marx", "Economics"),
        V("communism-101", "Communism", 278,
          "Due to be finished by 1980. Moscow got the Olympics instead.",
          "Karl Marx", "Economics", "Revolutions"),
        V("liberalism-101", "Liberalism", 231,
          "Left wing in America, right wing in Australia, and a very tidy website in Europe.",
          "Philosophy", "Britain"),
        V("conservatism-101", "Conservatism", 241,
          "There’s a switch on the wall that does nothing. Do you rip it out?",
          "Philosophy", "Britain", "Revolutions"),
        V("fascism-101", "Fascism", 275,
          "People use the word for almost anything. It has a real meaning, and it’s worth knowing.",
          "Ancient world", "Food"),
        V("anarchism-101", "Anarchism", 284,
          "It isn’t chaos. They have rotas, reading groups, and so many meetings.",
          "Karl Marx", "Philosophy"),
    ]),
    dict(slug="everyday-life", title="Everyday life", bg="mint",
         line="Queues, clocks, libraries, tides, slang, and who gets to laugh at whom.", videos=[
        V("how-to-queue", "How to Queue", 283,
          "Find a stranger, stand behind them, wait. Includes the final boss: Pokémon card drops.",
          "Britain", "Maths"),
        V("time-zones-101", "Time Zones", 620,
          "Why Bristol’s clock has two minute hands, how Samoa deleted a Friday, and who to blame for daylight saving.",
          "Australia", "Britain"),
        V("dewey-decimal-system-101", "Dewey Decimal System", 575,
          "A wolf is science, a dog is technology, and the Loch Ness Monster lives next door to the printer.",
          "Books", "Animals"),
        V("tides-101", "Tides", 194,
          "Why the sea keeps leaving, what Galileo got wrong, and the best time to go boogie boarding.",
          "Australia", "Space"),
        V("bogans-101", "Bogans", 325,
          "An Australian insult that some people wear with pride. There’s a six-metre statue of one, with a fishing rod.",
          "Australia", "Slang"),
        V("chavs-101", "Chavs", 341,
          "Not really about chavs. It’s about a British insult, and the country that got obsessed with it.",
          "Britain", "Slang"),
    ]),
]
ALL = [(t, v) for t in THEMES for v in t["videos"]]
TAGS = {}
for _, v in ALL:
    for name in v["tags"]:
        TAGS.setdefault(name, []).append(v)
TAGS = dict(sorted(TAGS.items()))


def tag_url(name):
    return "tag/" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".html"


def theme_url(t):
    return "index.html#" + t["slug"] if t.get("home") else t["slug"] + ".html"


def clock(s):
    return f"{s // 60}:{s % 60:02d}"


def head(title, desc, image, url, alt, up=""):
    e = escape
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AI as Interesting">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{image}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(alt)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="AI as Interesting, the video podcast" href="{SITE}podcast.xml">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;900&amp;display=swap">
<link rel="stylesheet" href="{up}{CSS}">
</head>
"""


def tags(names, up=""):
    links = "".join(f'<a href="{up}{tag_url(n)}">{escape(n)}</a>' for n in names)
    return f'<p class="tags">{links}</p>'


def card(v, up=""):
    return f"""<li><a class="card" href="{up}watch/{v['slug']}.html">
<img src="{up}thumbs/{v['slug']}.jpg" alt="" width="960" height="486" loading="lazy">
<h3>{escape(v['title'])} <small>{clock(v['secs'])}</small></h3>
<p>{escape(v['desc'])}</p></a>
{tags(v['tags'], up)}</li>"""


def grid(videos, up=""):
    cards = "\n".join(card(v, up) for v in videos)
    return f'<ul class="grid n{len(videos)}">\n{cards}\n</ul>'


def menu(up="", here=""):
    links = "".join(
        f'<a href="{up}{theme_url(t)}"{" aria-current=page" if t["slug"] == here else ""}>{escape(t["title"])}</a>'
        for t in THEMES)
    links += f'<a class="wide" href="{up}about.html"{" aria-current=page" if here == "about" else ""}>About</a>'
    return f'<nav aria-label="Themes">{links}</nav>'


def bar(up="", here="", home=False):
    name = "" if home else "<span>AI as Interesting</span>"
    return (f'<div class="bar"><a class="logo" href="{up}index.html" aria-label="AI as Interesting, home">'
            f'<img src="{up}icon.svg" alt="" width="40" height="40">{name}</a>{menu(up, here)}</div>\n')


def tag_band(up=""):
    return f"""<section class="band yel">
<h2>Browse by tag</h2>
{tags(TAGS, up)}
</section>
"""


def footer(up=""):
    return f"""<footer class="band">
<p class="logo"><a href="{up}index.html">AI as Interesting</a></p>
<p>Written, narrated and drawn by AI. The facts are meant to be real, but if one matters to you, look it up.</p>
<p>Not affiliated with {HAI}, who are the inspiration for the name.</p>
<p class="links"><a href="{up}about.html">About this site</a></p>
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


def write(path, html):
    (ROOT / path).parent.mkdir(exist_ok=True)
    (ROOT / path).write_text(html, encoding="utf-8")


def index():
    f = next(v for _, v in ALL if v["slug"] == FEATURED)
    desc = "Short, dry explainer videos about history, religion, politics and queueing. Real facts, made by AI."
    out = [head("AI as Interesting", desc, "share.jpg", SITE, "A cartoon robot giving a lecture"), f"""<body>
{bar(home=True)}<header class="hero" id="history">
<div class="top">
<h1>AI as Interesting</h1>
<p>Short explainers with real facts, dry jokes, and a presenter who has never queued for anything.</p>
</div>
<div class="stage">
{ROBOT}
<a class="screen" href="watch/{f['slug']}.html" aria-label="Watch {escape(f['title'])}, {clock(f['secs'])}">
<img src="hero.jpg" alt="Cartoon Mongol riders crossing green hills" width="960" height="486">
<span class="play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>{escape(f['title'])}<i>{clock(f['secs'])}</i></span>
</a>
</div>
<svg class="crowd" viewBox="0 0 1700 190" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{crowd()}</svg>
</header>
<main>
"""]
    for t in THEMES:
        # the featured video is already at the top of the page
        rest = [v for v in t["videos"] if v["slug"] != FEATURED]
        if t.get("home") and rest:
            out.append(f"""<section class="band {t['bg']}">
<h2>{escape(t['title'])}</h2>
<p class="line">{escape(t['line'])}</p>
{grid(rest)}
</section>
""")
    tiles = "\n".join(f"""<li class="{t['bg']}"><a href="{theme_url(t)}">
<img src="thumbs/{t['videos'][0]['slug']}.jpg" alt="" width="960" height="486" loading="lazy">
<h3>{escape(t['title'])}</h3>
<p>{escape(', '.join(v['title'] for v in t['videos']))}</p></a></li>""" for t in THEMES if not t.get("home"))
    out.append(f"""<section class="band white">
<h2>Pick a theme</h2>
<ul class="grid themes">
{tiles}
</ul>
</section>
""")
    write("index.html", "".join(out) + tag_band() + "</main>\n" + footer())


def theme(t):
    url = t["slug"] + ".html"
    write(url, head(f"{t['title']} | AI as Interesting", t["line"], f"share/{t['slug']}.jpg", SITE + url,
                    f"{t['title']}, from AI as Interesting") + f"""<body>
{bar(here=t['slug'])}<main>
<section class="band {t['bg']}">
<h1>{escape(t['title'])}</h1>
<p class="line">{escape(t['line'])}</p>
{grid(t['videos'])}
</section>
{tag_band()}</main>
""" + footer())


def about():
    write("about.html", head("About | AI as Interesting", "Who makes these videos, how, and whether to believe them.",
                             "share.jpg", SITE + "about.html", "A cartoon robot giving a lecture") + f"""<body>
{bar(here='about')}<main>
<section class="band white about">
<div class="who">{ROBOT}</div>
<div class="prose">
<h1>About</h1>
<p class="lead">AI as Interesting makes short, dry explainers about big subjects, and also queueing.</p>
<h2>Who makes them</h2>
<p>A human picks the topics and asks for changes. Claude, an AI made by Anthropic, does the rest: it writes the scripts and the jokes, then writes the code that draws every scene. The voice is computer-generated, and so is the plinky music. The robot in the pictures is a dramatisation.</p>
<h2>Are the facts real?</h2>
<p>They’re meant to be. But AI can be wrong in a very confident voice, and a five-minute video leaves almost everything out. Treat these as a starting point, not a source. If something matters to you, look it up.</p>
<h2>Religion and politics</h2>
<p>The aim is to explain what people believe, not to tell you what to believe. The politics videos give supporters and critics a turn each. The jokes stop when the subject is an atrocity.</p>
<h2>The name</h2>
<p>It’s a nod to {HAI}, a YouTube channel that has been making short, funny, well-researched videos for years, using people. This site isn’t affiliated with it. If you like this sort of thing, go and watch theirs.</p>
<h2 id="tv">Watch on a TV</h2>
<p>Every video is also in a free video podcast, which works in Apple Podcasts, including on Apple TV. On an iPhone, copy the address below. In the Podcasts app, tap Library, then the More button (three dots), then Follow a Show by URL, and paste it in. The show then appears on an Apple TV signed in to the same Apple Account.</p>
<p class="copy"><code>{SITE}podcast.xml</code><button type="button" id="copy">Copy address</button></p>
<h2>The code</h2>
<p>This website and all the video files are <a href="https://github.com/abcoathup/ai-as-interesting">on GitHub</a>.</p>
</div>
</section>
{tag_band()}</main>
<script>
document.getElementById("copy").onclick = async e => {{
  const code = e.target.previousElementSibling;
  try {{ await navigator.clipboard.writeText(code.textContent); e.target.textContent = "Copied"; }}
  catch {{ getSelection().selectAllChildren(code); }}
}};
</script>
""" + footer())


def podcast():
    """The video podcast feed. A guid must never change, or the episode shows up twice."""
    file = ROOT / "podcast-dates.json"
    dates = json.loads(file.read_text()) if file.exists() else {}
    for _, v in ALL:
        dates.setdefault(v["slug"], datetime.now(timezone.utc).isoformat(timespec="seconds"))
    file.write_text(json.dumps(dates, indent=1) + "\n")
    when = {k: datetime.fromisoformat(d) for k, d in dates.items()}

    def x(text):  # XML knows only a few named entities, so escape no quotes in text
        return escape(text, quote=False)

    items = []
    for t, v in sorted(ALL, key=lambda p: when[p[1]["slug"]], reverse=True):
        slug, page = v["slug"], f"{SITE}watch/{v['slug']}.html"
        items.append(f"""<item>
<title>{x(v['title'])}</title>
<description>{x(v['desc'])}</description>
<link>{page}</link>
<guid isPermaLink="false">ai-as-interesting/{slug}</guid>
<pubDate>{format_datetime(when[slug])}</pubDate>
<enclosure url="{SITE}videos/{slug}.mp4" length="{(ROOT / 'videos' / (slug + '.mp4')).stat().st_size}" type="video/mp4"/>
<itunes:duration>{v['secs']}</itunes:duration>
<itunes:image href="{SITE}podcast/{slug}.jpg"/>
<itunes:explicit>false</itunes:explicit>
</item>""")
    write("podcast.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>AI as Interesting</title>
<link>{SITE}</link>
<atom:link href="{SITE}podcast.xml" rel="self" type="application/rss+xml"/>
<language>en</language>
<description>Short, dry explainer videos about history, religion, politics and everyday life. Real facts, dry jokes. Written, narrated and drawn by AI, so if a fact matters to you, look it up. Not affiliated with Half as Interesting, who are the inspiration for the name.</description>
<itunes:author>AI as Interesting</itunes:author>
<itunes:image href="{SITE}podcast/cover.jpg"/>
<itunes:category text="Education"/>
<itunes:explicit>false</itunes:explicit>
<itunes:type>episodic</itunes:type>
{chr(10).join(items)}
</channel>
</rss>
""")


def tag(name, videos):
    url = tag_url(name)
    desc = f"Explainers that touch on {name}: " + ", ".join(v["title"] for v in videos) + "."
    write(url, head(f"{name} | AI as Interesting", desc, "share.jpg", SITE + url,
                    "A cartoon robot giving a lecture", "../") + f"""<body>
{bar('../')}<main>
<section class="band white">
<h1>{escape(name)}</h1>
<p class="line">Every video with this tag.</p>
{grid(videos, '../')}
</section>
{tag_band('../')}</main>
""" + footer("../"))


def watch(i):
    t, v = ALL[i]
    slug = v["slug"]
    # the rest of the theme first, then anything else
    later = ALL[i + 1:] + ALL[:i]
    nxt = [w for u, w in sorted(later, key=lambda p: p[0] is not t)][:3]
    write(f"watch/{slug}.html", head(f"{v['title']} | AI as Interesting", v["desc"], f"share/{slug}.jpg",
                                     f"{SITE}watch/{slug}.html", f"{v['title']}, from AI as Interesting", "../") + f"""<body>
{bar('../', t['slug'])}<main>
<article class="band theatre"><div>
<video controls playsinline preload="metadata" poster="../thumbs/{slug}.jpg" src="../videos/{slug}.mp4"></video>
<h1>{escape(v['title'])} <small>{clock(v['secs'])}</small></h1>
<p>{escape(v['desc'])}</p>
{tags(v['tags'], '../')}
</div></article>
<section class="band {t['bg']}">
<h2>Watch next</h2>
{grid(nxt, '../')}
</section>
</main>
""" + footer("../"))


if __name__ == "__main__":
    for _, v in ALL:
        for p in (f"videos/{v['slug']}.mp4", f"thumbs/{v['slug']}.jpg"):
            assert (ROOT / p).exists(), f"missing {p}"
    for old in ROOT.glob("tag/*.html"):
        old.unlink()
    index()
    about()
    podcast()
    for t in THEMES:
        if not t.get("home"):
            theme(t)
    for item in TAGS.items():
        tag(*item)
    for i in range(len(ALL)):
        watch(i)
    print(f"built {len(ALL)} videos, {len(THEMES)} themes, {len(TAGS)} tags")
