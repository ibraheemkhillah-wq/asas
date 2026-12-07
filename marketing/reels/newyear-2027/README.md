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

## v3 (current): everything at our office, sunny winter, frosted pale-blue ice on the dark pavement in front of the black facade
Frames `src/office-2026|2027|27|usd27|clio-usd27|10plus.png` (Canva media 2026 MAHdEF49YHw, 2027 MAHdEAmvZl8, 27 MAHdELRzMyk, $27 MAHdEIRlWxs, Clio+$27 MAHdEEPDY7E, 10+ MAHdEFDbcl8). `sb.py` -> `storyboard-v3.jpg`. v2 (Galata terrace, very clear ice) was replaced: the user wants one place (the office) and more readable ice.

## Kling transitions (start + end frame, 1080p, 5 s; used sped up)
1. `office-2026` -> `office-2027`:
```
Static camera in front of the CALL RENT office on a sunny winter morning. The last ice digit 6 cracks with fine glittering frost lines, small ice crystals sparkle and fall away, and it reshapes into a frosted ice 7; a soft flash of sunlight glints across the new digit. The other ice digits 2, 0, 2, the office facade with the CALL RENT sign, the Turkish flag, the skyline and the pavement stay exactly the same. Light snowflakes drift. Photorealistic, sharp, no blur. Avoid: camera shake, people, other text, melting into water, changing the other digits or the sign.
```
2. `office-2027` -> `office-27`:
```
Static camera in front of the CALL RENT office on a sunny winter morning. The two left ice digits 2 and 0 tip over and fall onto the pavement, breaking into big chunks with a small burst of powder snow and sparkling ice shards; the ice digits 2 and 7 stay standing. The office facade, the CALL RENT sign, the flag and the skyline stay exactly the same. Photorealistic, sharp, no blur. Avoid: camera shake, people, extra digits, text changes.
```
3. `office-27` -> `office-usd27`:
```
Static camera in front of the CALL RENT office on a sunny winter morning. Glittering ice crystals swirl up from the pavement on the left and freeze into a big ice dollar sign beside the 27, which then lights up from inside with a warm soft orange glow. The office, sign, flag and skyline stay exactly the same. Photorealistic, sharp, no blur. Avoid: camera shake, people, extra digits, text changes.
```
4. `office-clio-usd27` (start only): very slow push-in toward the white Clio, light snow drifting, the sun glints on the ice 27 and the orange $ glows softly; the car, its emblem and the CALL RENT plate stay unchanged; no people, no blur.
5. `office-10plus` (start only): very slow push-in, snowflakes drifting, the orange plus sign glows softly; no people, no blur.
6. Shot 7, `clio-office-winter` (start only): prompt above.

## v4 sequence (user, 2026-12-07) — the 10+ ice shot is dropped
1. `office-2026` (hook).
2. Kling: `office-2026` -> `office-2027` (prompt 1 above).
3. Kling: `office-2027` -> `office-usd27`, the "20" disappears and the $ appears:
```
Static camera in front of the CALL RENT office on a sunny winter morning. The two left ice digits 2 and 0 shatter into glittering ice dust that swirls in the sunlight, and from that sparkling swirl a new ice dollar sign forms on the left of the 27 and lights up from inside with a warm orange glow. The ice digits 2 and 7, the office facade, the CALL RENT sign, the flag and the skyline stay exactly the same. Photorealistic, sharp, no blur. Avoid: camera shake, people, extra digits, text changes.
```
4. Kling: `office-usd27` -> `office-clio24-grey-sunny` (or the white `office-clio-sunny`), the Clio drives in and smashes through the ice $27:
```
Cinematic shot in front of the CALL RENT office on a sunny winter morning. The Renault Clio from the end frame drives in from the right side of the frame at moderate speed and bursts straight through the ice sculpture "$27"; the ice explodes into big glittering chunks and sparkling shards that fly through the sunlight in slow motion, with a puff of powder snow. The car brakes smoothly and stops in front of the office exactly as in the end frame, while the last small ice pieces settle on the snow. The camera slowly pulls back a little to frame the car. The office facade, the CALL RENT sign, the Turkish flag and the skyline stay the same. The car keeps its exact shape and color, one Renault emblem and the same white front plate with the CALL RENT logo. Photorealistic, sharp, no blur. Avoid: damage to the car, people, the car crashing into the building, garbled plate or sign text, a second emblem, camera shake.
```
5. The Clio stands in front of the office (very slow push-in, Kling start only), then the offer texts appear in code: «رينو كليو» · «من $27 لليوم» · «لعقود 10 أيام أو أكثر» · «باقي السيارات بأسعار حسب الفئة».
6. Light end card (dates, logo, contacts, terms).

## Decisions (2026-12-07)
- Car: **grey Clio 2024** (`src/office-clio24-grey-sunny.png`, Canva MAHdEGZhVSo). Title at the smash: **«حطّمنا الأسعار!» style A** (clean, two lines: «حطّمنا» orange, «الأسعار!» white, house outline), slams in with a small shake (`smash_text.py` has the look).
- When the Clio stops: headlights flash in code (like `carseat-night/lamps.py`), synced to a sound. So Kling must keep the lights unchanged.
- Sound: ice smash (big glass/ice crash + shards tinkling), tyres crunching to a stop on snow (no screech), then the light-flash sound. Quiet mix.

### Kling prompt ④ (start only, `office-clio24-grey-sunny`)
```
Bright sunny winter morning in front of the CALL RENT office in Istanbul. The grey Renault Clio from the start frame is parked and completely still on the snowy street, engine idling. A few light snowflakes glitter in the sun, the Turkish flag moves gently, the office facade with the CALL RENT sign and the skyline stay exactly the same. Very slow, smooth dolly push-in toward the front of the car, slightly low angle. Crisp, sharp, no blur, 24fps film look. The car keeps its exact shape, grey color, one Renault emblem, the same white front plate with the CALL RENT logo, and its headlights stay exactly as in the start frame the whole time. Avoid: people, the car moving, headlights turning on or flickering, rain, night, garbled sign or plate text, a second emblem, camera shake, blur.
```

## Update: «10+ DAYS» in ice under the $27 (user)
New frame `src/office-usd27-10days.png` (Canva MAHdEI9yzLk) replaces `office-usd27` as the END of Kling ② and the START of Kling ③.
Kling ② prompt (start `office-2027`, end `office-usd27-10days`):
```
Static camera in front of the CALL RENT office on a sunny winter morning. The two left ice digits 2 and 0 shatter into glittering ice dust that swirls in the sunlight, and from that sparkling swirl a new ice dollar sign forms on the left of the 27 and lights up from inside with a warm orange glow. Then, just below, smaller frosted ice letters "10+ DAYS" grow up out of the pavement one by one with crackling frost. The ice digits 2 and 7, the office facade, the CALL RENT sign, the flag and the skyline stay exactly the same. Photorealistic, sharp, no blur. Avoid: camera shake, people, extra or misspelled letters, text changes.
```
Kling ③: start `office-usd27-10days`, end `office-clio24-grey-sunny`, same prompt as before but "bursts straight through the ice sculptures "$27" and "10+ DAYS"".

## Update: «PER DAY» instead of «10+ DAYS» (user: «27$ باليوم بدون +10»)
`src/office-usd27-perday-v2.png` (Canva MAHdEL2qV-s, smaller, centred under the 27; v1 `office-usd27-perday.png` was too big) replaces `office-usd27-10days` as the END of Kling ② and the START of Kling ③. In the prompts read "PER DAY" wherever "10+ DAYS" is written. The 10+ days condition is shown only as text later / on the end card.
