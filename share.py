#!/usr/bin/env python3
"""Draws the preview images people see when a link is shared (1200x630).

python3 share.py        draws the missing ones
python3 share.py --all  redraws everything
Needs Google Chrome or Chromium, and Pillow.
"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path

from PIL import Image

from build import ALL, ROBOT, ROOT, THEMES

CHROME = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser"))), None)
CSS = """*{box-sizing:border-box}body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;color:#1F2430;
background:linear-gradient(#F2B632 0 548px,#D9A32B 548px);font-family:Inter,sans-serif}
h1{position:absolute;left:52px;top:34px;margin:0;font-size:82px;line-height:1;font-weight:900;letter-spacing:-.04em;white-space:nowrap}
p{position:absolute;right:52px;top:62px;margin:0;font-size:27px;font-weight:700}
svg{position:absolute;left:40px;top:256px;width:232px}
.s{position:absolute;right:52px;top:142px;width:872px;border:12px solid #1F2430;border-radius:16px;box-shadow:0 14px 0 #1f243026;overflow:hidden;background:#1F2430}
.s img{display:block;width:100%;border-radius:4px}"""


def draw(job):
    out, title, image, side = job
    html = f"""<!DOCTYPE html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@700;900&display=block">
<style>{CSS}</style><h1>{escape(title)}</h1><p>{escape(side)}</p>{ROBOT}
<div class="s"><img src="{(ROOT / image).as_uri()}"></div>"""
    with tempfile.TemporaryDirectory() as d:
        page, shot = Path(d, "p.html"), Path(d, "p.png")
        page.write_text(html, encoding="utf-8")
        # a taller window than needed, because Chrome can cut off the bottom edge
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--hide-scrollbars", f"--user-data-dir={d}/u",
                        "--allow-file-access-from-files", "--window-size=1200,800", "--virtual-time-budget=5000",
                        f"--screenshot={shot}", page.as_uri()], check=True, capture_output=True, timeout=60)
        out.parent.mkdir(exist_ok=True)
        Image.open(shot).convert("RGB").crop((0, 0, 1200, 630)).save(out, quality=88)


if __name__ == "__main__":
    name = "AI as Interesting"
    jobs = [(ROOT / "share.jpg", name, "hero.jpg", "Real facts, dry jokes")]
    jobs += [(ROOT / f"share/{t['slug']}.jpg", t["title"], f"thumbs/{t['videos'][0]['slug']}.jpg", name)
             for t in THEMES if not t.get("home")]
    jobs += [(ROOT / f"share/{v['slug']}.jpg", v["title"], f"thumbs/{v['slug']}.jpg", name) for _, v in ALL]
    if "--all" not in sys.argv:
        jobs = [j for j in jobs if not j[0].exists()]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(draw, jobs))
    print(f"drew {len(jobs)} preview images")
