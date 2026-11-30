# RICARDO: BATATAS DE PLOMO
*Un hombre. Dos batatas. Cero consecuencias.*

A retro 2D beat 'em up set in Altamira and Chacao, Caracas. Ricardo is shirtless, invincible, and has the largest calves in Venezuela.

## Run
No dependencies. Build the single-file game and open it:
```
python3 build.py        # src/*.js + shell.html -> dist/index.html
open dist/index.html    # or serve the folder statically (Vercel, GitHub Pages...)
```
## Test (Playwright + Chrome)
```
pip install playwright && python3 -m playwright install chromium
python3 test/run.py       # boot, intro, combat, interiors, night/rain, menus
python3 test/mission.py   # Tequeño mission, Jefecito + Temu bosses, specials, weapons
python3 test/mobile.py    # touch layouts + FPS
```
(Tests use `executable_path='/usr/bin/google-chrome'`; drop that argument to use Playwright's Chromium.)

## Controls
WASD/arrows move (double-tap = run) · J punch · K kick · L Batatazo · Space jump · E enter/talk/grab · Q throw · Shift run · M map · Esc pause. Up/Down + J/K/L for variants. Gamepad and touch supported.

## Layout
`src/01_core` font+input · `02_audio` synth+sequencer+tracks · `03_text` ES/EN strings & comedy pools · `04_sprites` characters/weapons/props · `05_world` Caracas backgrounds & interiors · `06_entities` combat & AI · `07_game` scenes, missions, events, render, menus · `08_touch` mobile layout. See CLAUDE.md, PROGRESS.md, TODO.md.
