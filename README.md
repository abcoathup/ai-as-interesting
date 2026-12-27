# AI as Interesting

Short, dry explainer videos, made by AI. Watch them at https://abcoathup.github.io/ai-as-interesting/

The site is plain HTML with no dependencies. To add a video:

1. Put the video in `videos/<slug>.mp4` (under 100 MB, GitHub's file limit) and a thumbnail in `thumbs/<slug>.jpg` (960x486).
2. Add it to a theme at the top of `build.py`, with any tags. A new theme is one more block in the same list.
3. Run `python3 build.py` for the pages and `python3 share.py` for the preview images and podcast covers (needs Chrome and Pillow), then commit and push. GitHub Pages publishes `main`.

`build.py` also writes `podcast.xml`, a video podcast of everything on the site. New videos join it by themselves. `podcast-dates.json` holds each video's publish date, so commit it too.
