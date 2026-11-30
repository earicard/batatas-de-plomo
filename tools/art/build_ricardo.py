"""Build assets/sprites/ricardo.png (+ portraits) and write their manifest entries."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from ricardo import render, pose, POSES, ATTACK_SYNC, FPS, WEAPON_ANGLE
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FW, FH, AX, AY, COLS = 176, 168, 80, 160, 8
frames, anims = [], {}
for name, plist in POSES.items():
    ids = []
    for k, p in enumerate(plist):
        c, hand = render(p, FW, FH, AX, AY)
        frames.append(c.image())
        ang = WEAPON_ANGLE.get(name, [-1.0] * 9)[min(k, len(WEAPON_ANGLE.get(name, [-1.0] * 9)) - 1)]
        ids.append({'i': len(frames) - 1, 'hand': [round(hand[0]) + AX, round(hand[1]) + AY, ang]})  # cell coordinates (ASSETS.md contract)
    a = {'frames': ids}
    if name in ATTACK_SYNC: a['sync'] = 'attack'
    else: a['fps'] = FPS.get(name, 6)
    anims[name] = a
rows = math.ceil(len(frames) / COLS)
sheet = Image.new('RGBA', (COLS * FW, rows * FH), (0, 0, 0, 0))
for i, im in enumerate(frames): sheet.alpha_composite(im, ((i % COLS) * FW, (i // COLS) * FH))
os.makedirs(os.path.join(root, 'assets', 'sprites'), exist_ok=True)
sheet.save(os.path.join(root, 'assets', 'sprites', 'ricardo.png'), optimize=True)
# portraits: same model rendered at 2.4x, cropped to head and shoulders
EXS = ['smirk', 'serious', 'laugh', 'sad', 'hungry', 'yawn', 'shout']
PW = 80; port = Image.new('RGBA', (PW * len(EXS), PW), (0, 0, 0, 0))
for i, ex in enumerate(EXS):
    s = 2.2; c, _ = render(pose(ex=ex, chest=1), PW, PW, 36 - 8 * s, 38 + 118 * s, s=s)
    port.alpha_composite(c.image(), (i * PW, 0))
port.save(os.path.join(root, 'assets', 'sprites', 'ricardo_portraits.png'), optimize=True)
man_path = os.path.join(root, 'assets', 'manifest.json')
man = json.load(open(man_path)) if os.path.exists(man_path) else {}
man.setdefault('characters', {})['ricardo'] = {'image': 'sprites/ricardo.png', 'frameW': FW, 'frameH': FH, 'density': 2, 'anchor': [AX, AY], 'facing': 1, 'hand': [AX + 30, AY - 40, -1.0], 'anims': anims}
man.setdefault('portraits', {})['ricardo'] = {'image': 'sprites/ricardo_portraits.png', 'frameW': PW, 'frameH': PW, 'frames': {e: i for i, e in enumerate(EXS)}}
man.setdefault('backgrounds', {})
json.dump(man, open(man_path, 'w'), indent=1, ensure_ascii=False)
print(len(frames), 'frames,', len(anims), 'anims ->', sheet.size)
