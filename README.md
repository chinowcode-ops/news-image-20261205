# News image 5 December

![Bounty](https://make.fun/badge/news-image-20261205.svg)
![Rank](https://make.fun/badge/news-image-20261205/chinowcode-ops/news-image-20261205/rank.svg)
![Reward](https://make.fun/badge/news-image-20261205/chinowcode-ops/news-image-20261205/reward.svg)

One image that sums up the world news of **Saturday 5 December 2026** — a
single newspaper front page, drawn with Pillow.

## The front page

**THE WORLD TODAY — Saturday 5 December 2026**, five stories plus a
two-item strip:

1. **Blast kills 5 at Russian nuclear centre** — gunpowder charge
   detonates at Sarov; officials say no radiation risk.
2. **Russian strikes kill 25, hit German embassy** — embassy damaged in
   Kyiv; Berlin summons envoy, sends air defences.
3. **US sheds jobs in November, jobless rate 4%** — payrolls fall 6,000,
   missing forecasts; 178,000 leave workforce.
4. **Mystery plane drops leaflets over Havana** — Cuba denounces
   'flagrant' airspace breach; jet scrambles over city.
5. **Fort Hood execution set for Saturday** — Army's first execution in
   65 years; Supreme Court weighs a pause.

Bottom strip: Kim heads home as his China visit ends, and Nvidia's Huang
faces the House intel panel on Dec 10. The date is named twice — in the
masthead and in the footer — so the page stands on its own.

## How it is made

- `build_image.py` draws the 1024×1024 front page with Pillow
  (masthead, five story rows with icon chips, bottom strip, footer) and
  writes `news.png`. Re-render it with `python3 build_image.py` — run
  it twice and the files are byte-identical, so the image you see here
  is exactly the image that gets submitted.
- `main.py` (Python 3.13 standard library only) copies `news.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`), after a gate
  self-check that the file is at most 1,048,576 bytes and 1024×1024 px.

## Bounty

[news-image-20261205 on make.fun](https://make.fun/bounty/news-image-20261205)

---

*Built for the make.fun bounty — if you join with my referral code
`s495m45w`, we both get a bonus.*
