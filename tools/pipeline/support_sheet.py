#!/usr/bin/env python3
"""Validate V7 supporting artwork in a manifest: enemy / civilian / boss sprite sheets, speaker & HUD portraits and
background layers (spec: art/ART_SPEC_SUPPORTING_V7.md, scale: art/scale/v7_character_scale.json).

  python3 tools/pipeline/support_sheet.py --manifest assets/preview/<name>/manifest.json [--report out.json]

Checks only; never edits art. Ricardo sheets (characters.ricardo*) are validated by sheet.py.
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SCALE = json.load(open(os.path.join(ROOT, 'art', 'scale', 'v7_character_scale.json'), encoding='utf-8'))
# animation names the engine asks for (npcAnim + raw states); missing ones fall back along ANIM_FALLBACK, then to procedural art
REQUIRED = {'dog': ['stand'], 'enemy': ['idle', 'walk', 'hurt', 'ko'], 'boss': ['idle', 'walk', 'hurt', 'ko'], 'civilian': ['idle', 'walk', 'flee', 'ko']}
RECOMMENDED = {'dog': ['walk', 'rest'], 'enemy': ['windup', 'strike', 'getup', 'flee', 'dizzy', 'surrender', 'down'], 'boss': ['windup', 'strike', 'charge', 'getup', 'down', 'nego'],
               'civilian': ['hurt', 'scared', 'getup', 'down']}
LYING = {'ko', 'down', 'kod', 'fall'}
ETYPES = ['choro', 'malandro', 'motorizado', 'buscapleitos', 'pavosaurio', 'gymbro']
BOSSES = ['jefecito', 'temu', 'mototaxi', 'trafico', 'dolar']
SCENE_W = {'street': 3840, 'castellana': 1920}


def klass(key):
    key = key[:-3] if key.endswith('_v7') else key   # experimental V7 sheet of the same character
    if key in BOSSES: return 'boss'
    if key in ETYPES: return 'enemy'
    if key.startswith('civ_'): return 'civilian'
    if key == 'dog' or key.startswith('dog_'): return 'dog'   # art/ART_SPEC_DOGS_V7.md (stand / walk / rest, keys dog, dog_v7 + variants)
    return None


def band_for(key):
    key = key[:-3] if key.endswith('_v7') else key
    for name, c in SCALE['classes'].items():
        if key in c['keys']: return name, c['band']
    return None, None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--manifest', required=True); ap.add_argument('--report'); a = ap.parse_args()
    mp = os.path.join(ROOT, a.manifest) if not os.path.isabs(a.manifest) else a.manifest
    m = json.load(open(mp, encoding='utf-8')); base = os.path.dirname(mp)
    rep = {'characters': {}, 'portraits': {}, 'backgrounds': {}, 'errors': [], 'warnings': []}
    E, Wn = rep['errors'], rep['warnings']
    def img(ref, tag):
        f = os.path.join(base, ref)
        if not os.path.exists(f): E.append(f'{tag}: missing image {ref}'); return None
        return np.array(Image.open(f).convert('RGBA'))
    # ---- character sheets
    for key, d in (m.get('characters') or {}).items():
        if key.startswith('ricardo'): continue
        k = klass(key); tag = f'characters.{key}'; info = {'class': k}
        if not k: Wn.append(f'{tag}: key not used by the engine (enemy types {ETYPES}, bosses {BOSSES}, civilians civ_<role>)')
        im = img(d.get('image', ''), tag)
        if im is None: continue
        fw, fh, den = d.get('frameW'), d.get('frameH'), d.get('density', 1)
        if not fw or not fh: E.append(f'{tag}: frameW / frameH required'); continue
        if den != 2: Wn.append(f'{tag}: density {den} (V7 art is drawn at density 2)')
        ax, ay = d.get('anchor', [fw / 2, fh]); cols = im.shape[1] // fw; n = cols * (im.shape[0] // fh)
        alpha = im[..., 3]; partial = int(((alpha > 0) & (alpha < 255)).sum())
        if partial: E.append(f'{tag}: {partial} semi-transparent pixels (binary alpha required)')
        anims = d.get('anims') or {}
        for r in REQUIRED.get(k, []):
            if r not in anims: E.append(f'{tag}: required animation "{r}" missing (the character would fall back to procedural art in that state)')
        miss = [r for r in RECOMMENDED.get(k, []) if r not in anims]
        if miss: Wn.append(f'{tag}: recommended animations missing {miss} (engine falls back to related animations)')
        heights = []
        for an, A in anims.items():
            for j, fr in enumerate(A.get('frames', [])):
                i = fr if isinstance(fr, int) else fr.get('i')
                if i is None or i >= n: E.append(f'{tag}.{an}[{j}]: frame index {i} outside the sheet ({n} cells)'); continue
                c = alpha[(i // cols) * fh:(i // cols + 1) * fh, (i % cols) * fw:(i % cols + 1) * fw] > 127
                if not c.any(): E.append(f'{tag}.{an}[{j}]: empty cell'); continue
                ys, xs = np.nonzero(c)
                if xs.min() == 0 or xs.max() == fw - 1 or ys.min() == 0: E.append(f'{tag}.{an}[{j}]: touches the cell edge (clipped?)')
                lift = ay - (ys.max() + 1)
                if an in ('flee', 'run') and 2 < lift <= 8: Wn.append(f'{tag}.{an}[{j}]: airborne flight frame, {lift} sheet px above the ground (intentional, max 8)')
                elif an not in LYING and abs(ys.max() + 1 - ay) > 2: E.append(f'{tag}.{an}[{j}]: feet at y={ys.max() + 1}, anchor y={ay}')
                if an == 'idle': heights.append((ay - ys.min()) / den)
        if heights:
            h = round(sum(heights) / len(heights), 1); info['height_game_px'] = h
            cname, band = band_for(key); info['scale_class'] = cname
            if band and not (band[0] - 1 <= h <= band[1] + 1): Wn.append(f'{tag}: standing height {h} game px outside the {cname} target {band} (art/scale/v7_character_scale.json)')
            if d.get('height') and abs(d['height'] - h) > 2: Wn.append(f'{tag}: manifest height {d["height"]} != measured {h} (used for speech bubbles / effects)')
            if not d.get('height'): Wn.append(f'{tag}: add "height": {h} (game px) so bubbles and effects sit on the art')
        if k == 'dog':   # ART_SPEC_DOGS_V7: head top 18-22, body length 26-32 game px, <= 24 colours, walk "speed" for gait sync
            cols_used = len({tuple(px) for px in im[alpha > 0][:, :3].tolist()}); info['colors'] = cols_used
            if cols_used > 24: Wn.append(f'{tag}: {cols_used} colours > 24 (dog spec)')
            for an in ('stand', 'walk'):
                for fr in (anims.get(an) or {}).get('frames', []):
                    i = fr if isinstance(fr, int) else fr.get('i'); c = alpha[(i // cols) * fh:(i // cols + 1) * fh, (i % cols) * fw:(i % cols + 1) * fw] > 127
                    ys, xs = np.nonzero(c); top, ln = (ay - ys.min()) / den, (xs.max() - xs.min() + 1) / den
                    info.setdefault(an + '_head_top', []).append(round(top, 1)); info.setdefault(an + '_length', []).append(round(ln, 1))
                    if not 17 <= top <= 23: Wn.append(f'{tag}.{an} cell {i}: head top {top:.1f} game px (spec 18-22)')
            if 'walk' in anims and not anims['walk'].get('speed'): Wn.append(f'{tag}: walk without "speed" — gait would follow the clock, not the distance walked')
            if d.get('variants'):
                missing = [v for v in d['variants'] if v not in (m.get('characters') or {})]
                if missing: E.append(f'{tag}: variants without a sheet {missing}')
        info['anims'] = sorted(anims); rep['characters'][key] = info
    # ---- portraits
    for key, d in (m.get('portraits') or {}).items():
        tag = f'portraits.{key}'; im = img(d.get('image', ''), tag)
        if im is None: continue
        fw, fh = d.get('frameW'), d.get('frameH')
        if not fw or fw != fh: E.append(f'{tag}: square frameW / frameH required')
        else:
            n = (im.shape[1] // fw) * (im.shape[0] // fh); fr = d.get('frames') or {}
            bad = {e: i for e, i in fr.items() if not isinstance(i, int) or i >= n}
            if bad: E.append(f'{tag}: expression frames outside the sheet {bad}')
            if 'smirk' not in fr and 'neutral' not in fr: Wn.append(f'{tag}: add a "neutral" (or "smirk") expression — used when a line names no expression')
            if fw < 64: Wn.append(f'{tag}: {fw} px cells; 80–96 px recommended (drawn at 34 px HUD / 44 px dialogue)')
        rep['portraits'][key] = {'frames': sorted((d.get('frames') or {}))}
    # ---- background layers
    for sid, layers in (m.get('backgrounds') or {}).items():
        for L in layers:
            tag = f'backgrounds.{sid}.{L.get("id")}'; im = img(L.get('image', ''), tag)
            if im is None: continue
            den = L.get('density', 1); h, w = im.shape[:2]
            if den != 2: Wn.append(f'{tag}: density {den} (V7 backgrounds: density 2 = 432 px tall for the full screen)')
            reserved = L.get('id') in ('sky', 'clouds', 'avila', 'skyline', 'street', 'room') and not L.get('region')
            if not reserved: rep.setdefault('district_layers', []).append({'id': L.get('id'), 'span_x': [L.get('x', 0), L.get('x', 0) + w / den], 'region': L.get('region')})
            if reserved and not L.get('repeat') and sid in SCENE_W and w / den < SCENE_W[sid] * (L.get('parallax', 1)) - 2:
                Wn.append(f'{tag}: {w / den:.0f} game px wide < scene width x parallax ({SCENE_W[sid] * L.get("parallax", 1):.0f}); set "repeat": true or widen')
            rep['backgrounds'].setdefault(sid, []).append({'id': L.get('id'), 'size': [w, h], 'density': den})
    # ---- ¡Contra la pantalla! dog screen-impact art (ART_SPEC_DOG_SCREEN_GAG_V7.md): ART INTAKE ONLY, nothing reads it at runtime
    for key, d in (m.get('screenGag') or {}).items():
        tag = f'screenGag.{key}'; im = img(d.get('image', ''), tag); info = {}
        if im is None: continue
        fw, fh, den = d.get('frameW'), d.get('frameH'), d.get('density', 2)
        if (fw, fh) != (256, 224): Wn.append(f'{tag}: cell {fw}x{fh}; contract default 256x224 (final overlay size is set by the later engineering contract)')
        if den != 2: E.append(f'{tag}: density {den}, contract 2')
        if not fw or not fh or im.shape[1] % fw or im.shape[0] % fh: E.append(f'{tag}: sheet {im.shape[1]}x{im.shape[0]} is not a whole grid of {fw}x{fh}'); continue
        if d.get('anchor') != [fw // 2, fh // 2]: Wn.append(f'{tag}: anchor {d.get("anchor")} (contract: cell centre [{fw // 2}, {fh // 2}])')
        if not key.startswith('gag_'): Wn.append(f'{tag}: key should be gag_<dog engine key>')
        dog = d.get('dog'); info['dog'] = dog
        if not dog: E.append(f'{tag}: missing "dog" (engine key of the ambient coat it belongs to)')
        cols = im.shape[1] // fw; n = cols * (im.shape[0] // fh); al = im[..., 3]
        semi = int(((al > 0) & (al < 255)).sum())
        if semi: E.append(f'{tag}: {semi} semi-transparent px (binary alpha required)')
        ncol = len({tuple(px) for px in im[al > 0][:, :3].tolist()}); info['colors'] = ncol
        if ncol > 32: E.append(f'{tag}: {ncol} colours > 32')
        anims = d.get('anims') or {}; info['anims'] = sorted(anims)
        if 'splat' not in anims: E.append(f'{tag}: missing required "splat"')
        for an in anims:
            if an not in ('splat', 'slide', 'dizzy'): Wn.append(f'{tag}: unknown pose "{an}" (contract: splat, slide, dizzy)')
        for an, sp in anims.items():
            for fr in sp.get('frames', []):
                i = fr if isinstance(fr, int) else fr.get('i')
                if not isinstance(i, int) or i >= n: E.append(f'{tag}.{an}: frame {i} outside the sheet ({n} cells)'); continue
                c = al[(i // cols) * fh:(i // cols + 1) * fh, (i % cols) * fw:(i % cols + 1) * fw] > 0
                if not c.any(): E.append(f'{tag}.{an}: cell {i} empty'); continue
                ys, xs = np.nonzero(c)
                if xs.min() == 0 or ys.min() == 0 or xs.max() == fw - 1 or ys.max() == fh - 1: Wn.append(f'{tag}.{an}: cell {i} touches the cell edge')
                info.setdefault('bbox', []).append([int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1])
        rep.setdefault('screenGag', {})[key] = info
    if m.get('screenGag'): Wn.append('screenGag: validated as artwork only; the ¡Contra la pantalla! feature is not implemented and no runtime uses these sheets')
    print(json.dumps(rep, indent=1, ensure_ascii=False))
    if a.report: json.dump(rep, open(a.report, 'w'), indent=1, ensure_ascii=False)
    sys.exit(1 if E else 0)


if __name__ == '__main__':
    main()
