# AI as Interesting

Short, dry explainer videos, made by AI. Watch them at https://abcoathup.github.io/ai-as-interesting/

The site is plain HTML with no dependencies. To add a video:

1. Put the video in `videos/<slug>.mp4` (under 100 MB, GitHub's file limit) and a thumbnail in `thumbs/<slug>.jpg` (960x486).
2. Add it to the list at the top of `build.py`.
3. Run `python3 build.py`, then commit and push. GitHub Pages publishes `main`.
