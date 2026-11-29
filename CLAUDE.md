# Notes for Claude

- **Social captions** (reels/posts for CALL & RENT): always follow `marketing/CAPTION-STYLE.md` exactly. Use that structure and the fixed footer, put the whole caption in one copyable code block, and use 5 hashtags.
- Marketing reel projects live in `marketing/reels/`; see each project's README to rebuild.
- **Airport reel 2 («لوحة الوصول», was «لوحة المغادرة»): in progress.** Old storyboard: `marketing/reels/airport/storyboard-2-departure-board.jpg` (built by `marketing/reels/airport/sb.py idea2`). The user's new brief:
  - Same red Hyundai i20 as the first airport reel. No real people / no talking characters (that earlier plan is dropped).
  - Every board says ARRIVALS · الوصول instead of DEPARTURES · المغادرة.
  - Show Turkey/Istanbul: Turkish flag in the hall; a clear, highlighted ISTANBUL row that has LANDED while the other flights are DELAYED; then it flips to CALL & RENT · READY.
  - Faces are shown this time, but it must be one consistent AI traveller: same outfit from behind in front of the board, walking with the suitcase, and receiving the key.
  - Do NOT reuse «كل شيء قد يتأخر… إلا سيارتك» or «سيارتك جاهزة لحظة وصولك» (also avoid «حقيبتك تأخرت؟ سيارتك لا!» from reel 1). The user picks new lines from options first; only then build the new storyboard.
  - Chosen lines (option 1): hook on the delayed board «رحلات كثيرة… مؤجّلة ⏳»; closing when it flips to READY «إلا رحلتك معنا… تبدأ الآن». End card: «المطار؟ الفندق؟ باب بيتك؟» / «سيارتك جاهزة… على الوقت تماماً» + logo + contacts + «خدمة الاستلام والتسليم برسوم إضافية · وفق الشروط والأحكام».
  - Storyboard v2 (current): `marketing/reels/airport/storyboard-2b-arrivals-board-v2.jpg` (v1 dropped the traveller-in-front-of-board shot; ISTANBUL is row 2; CALL&RENT READY appears under it in glowing orange, 3.5 s), built by `sb2.py` from the bright AI frames in `src2/` (traveller: beige trench coat, white tee, dark jeans, white sneakers, navy cabin suitcase).
- **Saved idea for later: «سباق مع الكابتشينو» ☕ (pick-up/delivery anywhere in Istanbul, 9:16, 20 s, light/daytime).** A takeaway coffee cup with a small timer; the customer books on WhatsApp and takes a first sip; fast montage of the car leaving the shop and driving sunny Istanbul streets; last sip, doorbell, car ready and the coffee is still hot; end line «قبل ما تبرد قهوتك» + logo. Avoid promising a fixed time (e.g. "10 minutes") unless the user confirms it. **Remind the user of this idea the next time they ask for reel ideas.**
