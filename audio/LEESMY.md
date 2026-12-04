# Klankgrepies / Audio clips

Drop short `.m4a` (iPhone Voice Memos) or `.mp3` files in this folder and the app plays them. There are no built-in sounds: only the clips in this folder play, and the app is silent where a clip is missing. Grown-ups can mute everything under the gear (Klank → Stil).

Clips are stored on the iPad at the first visit, so they play instantly and work offline. `clips.json` lists the clips; a GitHub Action updates it automatically whenever a clip is added here, so you never need to edit it.

## After drawing (in this folder)
| File | When it plays |
|---|---|
| `sterre-1.m4a` … `sterre-5.m4a` | After 1 to 5 stars, e.g. "Mooi so!" or "Fantasties!". `sterre-5` also plays for full marks on Maklik (which scores out of 3). |
| `probeer-weer.m4a` | After 0 stars, e.g. "Probeer weer!" |
| `reeks.m4a` | Streak: full stars 10 times in a row (with fireworks). The current clip is the opening of Vivaldi's *Spring* (The Four Seasons), synthesised from the public-domain score by `tools/vivaldi-spring-clip.py`, so there are no recording rights involved. |

## When a letter, number or picture opens (in `audio/items/`)
Also plays when the child taps the top bar.

| Item | File name |
|---|---|
| Letter A (capital or small) | `items/letter-A.m4a` |
| Number 7 | `items/getal-7.m4a` |
| Word "kat" | `items/woord-kat.m4a` |
| Picture | `items/prent-son.m4a`, `prent-huis`, `prent-hart`, `prent-ster`, `prent-bal`, `prent-glimlag`, `prent-boom`, `prent-blom`, `prent-vis`, `prent-kat`, `prent-motor`, `prent-maan`, `prent-ballon`, `prent-boot`, `prent-wolk`, `prent-sirkel`, `prent-vierkant`, `prent-driehoek`, `prent-kruis`, `prent-golf`, `prent-skoenlapper`, `prent-vuurpyl`, `prent-slak`, `prent-sambreel`, `prent-huis-met-skoorsteen` |

Words in Moeilik: ma, pa, ek, ja, nee, kat, son, bal, vis, hond, boom, huis, maan, sop.

Upload on github.com: open this folder, **Add file → Upload files**, drag the clips in, **Commit changes**. The app picks them up the next time it's opened after a few minutes (sometimes it takes two launches).
