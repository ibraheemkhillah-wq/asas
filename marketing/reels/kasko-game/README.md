# «درع اسطنبول» — kasko reel 2 (top-down game look, ~21 s)

- `world.py`: the scrolling Istanbul street strip and all sprites (original flat art).
- `game.py`: timeline, HUD (hearts + shield), hits, power-up, texts, iris wipe, end card. `python3 game.py --preview` writes a contact sheet.
- `audio.py`: Epidemic retro music/effects in `snd/` + synthesized blips; -14 LUFS.

Rebuild: `python3 audio.py && python3 game.py`, then mux `final/_video.mp4` + `final/_audio.wav`.
