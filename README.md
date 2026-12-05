[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Usogakie/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Usogakie/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

# THE WORLD IN ONE DAY — Saturday 5 December 2026: 30 stories, 6 drawn scenes, 12 regions — F-16 down in Hormuz, Fujian tunnel fire kills 26, Bitcoin below $43K

A single 1024×1024 newspaper front page summing up the world news of
Saturday 5 December 2026, drawn with pure Python standard library, no
network, fully deterministic.

## The 6 featured stories

1. **F-16 down near Strait of Hormuz** (Middle East) — US jet crashes,
   pilot rescued. Drawn scene: fighter jet over sea waves.
2. **Tunnel fire kills 26 in China** (Asia) — truck blaze spreads in a
   Fujian tunnel. Drawn scene: tunnel arch with flames and smoke.
3. **Bitcoin below $43K, down 16% in a day** (Markets) — post-quantum
   fears rattle crypto markets. Drawn scene: gold coin with a red
   down arrow.
4. **Bolton jailed for six months** (Americas) — ex-Trump adviser
   sentenced over classified files. Drawn scene: figure behind prison bars.
5. **Grenade attack in Lebanon wounds 3** (Middle East) — three soldiers
   hurt amid Hezbollah protests. Drawn scene: grenade with blast lines.
6. **Kim ends China state visit** (Asia) — North Korea leader meets
   Xi Jinping in Beijing. Drawn scene: two flags and a handshake.

## The day in brief — 24 more stories

Russia, Pakistan, Ukraine, Europe, Sport, Americas, Africa, Middle East,
Asia, Tech, Oceania and Space: a nuclear centre blast, 30 hostages seized
at the Reko Diq mine, a Russian strike on Kyiv, Germany summoning the
Russian envoy, Gukesh v Sindarov drawn in game 9, the Fort Hood execution,
UN aid for the Horn of Africa, 23 migrants dead off Tunisia, Gambia voting,
US jobs data, Gaza hospitals running out of fuel, a missile stopped over
Riyadh, a Chinese satellite weapon test, NVIDIA delaying its filing, Papua
unrest, Russian bases near Finland, Japanese jets scrambled, a Cuba leaflet
drop, Argentina's growth cut, Sydney's 40C heat, storms in KwaZulu-Natal,
Meloni at the Atreju rally, Mike Waltz named White House spokesman, and
SpaceX targeting the Falcon 9 NROL-132 launch.

**30 stories in total, 6 drawn scenes, 12 regions** (Middle East, Asia,
Europe, Americas, Africa, Oceania, Markets, Tech, Sport, Space, Russia,
US). The bottom strip carries the day's markets (S&P 500 −1.47%, NASDAQ
−2.37%, Nikkei −2.70%, gold +0.33%, Brent $91.63), World Soil Day and
International Volunteer Day, and the sources: Al Jazeera, BBC and The Wall
Street Journal.

## How it works

`main.py` builds the whole page from scratch: its own PNG encoder
(IHDR / IDAT / IEND chunks, zlib, CRC32), its own 5×7 bitmap font
(capitals, digits and basic punctuation), canvas primitives (rectangles,
lines, circles, triangles) and six pictograms drawn from those shapes.
No Pillow, no network, no image files — run it twice and the output bytes
are identical.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024×1024, under 1 MiB).

## License

MIT — see [LICENSE](LICENSE).

---

Optional: earn referral rewards, a second way to make money —
[make.fun](https://make.fun/?ref=nc97zkkt)
