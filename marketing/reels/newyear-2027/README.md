# New Year 2027 offer reel «الرقم المخبّى بـ2027» (light winter Istanbul, 9:16, ~17 s)

Offer: Renault Clio from **$27/day** (USD only), contracts of **10 days or more**, other cars priced by category, valid **1 Jan – 1 Feb 2027**.

- **v2 (current): ice-sculpture style.** Canva AI photos in `src/`, all on one snowy terrace above Galata: `ice-2026`, `ice-2027`, `ice-27` (the 2 and 0 fallen in the snow), `ice-usd27` (glowing orange $), `ice-clio` (our white Clio in front of an ice $27), `ice-10plus`. Canva media: 2026 MAHdEE3i4LE, 2027 MAHdENhWYPk, 27 MAHdEDVQ-1U, $27 MAHdEHXNXww, 10+ MAHdEL7-h3A, Clio MAHdEJNrNqg. v1 (code-drawn flip cards) was rejected as too basic.
- `frames.py`: text style (white + navy outline + shadow), chips, navy logo/contacts (v1 drawing helpers still in it).
- `sb.py`: builds `storyboard-v2.jpg` (+ single frames in `sb/`). Write `$27` inside Arabic text as `\u2066$27\u2069` or the bidi puts the $ after the number.
- `src/clio-office-winter.png`: Canva AI winter version of our white Clio at the CALL RENT office (from `fleet/ai/clio5-white-v3-scene.png`, Canva media MAHdD-Voi-o). Start frame for the one Kling clip (shot 7).

## Kling prompt, shot 7 (start frame `src/clio-office-winter.png`, 1080p, 5 s, start frame only)
```
Bright winter morning in Istanbul in front of the CALL RENT car rental office. The white Renault Clio from the start frame is parked and completely still on the snowy street. Light, soft snowflakes drift slowly down through the air; the snow-covered hedges, the black office facade with the CALL RENT sign and the Turkish flag stay exactly as in the start frame, the flag moves gently in the wind. In the far background the mosque domes and minarets and the Bosphorus bridge stay soft and still. Very slow, smooth dolly push-in toward the front of the car, slightly low angle. Clean, bright, airy winter light, white and soft blue tones, crisp and sharp details, no blur, 24fps film look. The car keeps its exact shape, white color, one Renault emblem and the same white front plate with the CALL RENT logo, sharp and unchanged. Avoid: people, the car moving, rain, dark or night lighting, heavy blizzard, changing or garbled sign or plate text, a second emblem, camera shake, blur.
```

## Optional Kling transitions (start + end frame, 1080p, 5 s; used sped up)
1. `ice-2026` -> `ice-2027`:
```
Static camera, the same snowy terrace above Istanbul in bright morning sun. The last ice digit 6 slowly cracks with fine glittering frost lines, small ice crystals sparkle and fall away, and it reshapes into a crystal-clear ice 7, a soft flash of sunlight glints across the new digit. The other ice digits 2, 0, 2, Galata Tower, the Bosphorus and the snow stay exactly the same. Light snowflakes drift. Photorealistic, sharp, no blur. Avoid: camera shake, people, other text, melting into water, changing the other digits.
```
2. `ice-2027` -> `ice-27`:
```
Static camera, the same snowy terrace above Istanbul in bright morning sun. The two left ice digits 2 and 0 tip over and fall forward into the fresh snow, cracking into big pieces with a small burst of powder snow and sparkling ice shards; the remaining ice digits 2 and 7 glide smoothly to the centre and stand still. Galata Tower, the Bosphorus and the balustrade stay exactly the same. Photorealistic, sharp, no blur. Avoid: camera shake, people, extra digits, text changes.
```
3. `ice-27` -> `ice-usd27`:
```
Static camera, the same snowy terrace above Istanbul in bright morning sun. Glittering ice crystals swirl up from the snow on the left and freeze into a big ice dollar sign beside the 27, which then lights up from inside with a warm soft orange glow. Galata Tower and the Bosphorus stay exactly the same. Photorealistic, sharp, no blur. Avoid: camera shake, people, extra digits, text changes.
```
4. `ice-clio` (start only): very slow push-in toward the white Clio, light snow drifting, sun glints on the ice $27; the car, its emblem and the CALL RENT plate stay unchanged; no people, no blur.
