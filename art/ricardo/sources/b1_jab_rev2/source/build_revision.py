from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np, zipfile, io, json, hashlib, shutil, math
root=Path('/mnt/data'); out=root/'ricardo_v7_batch_b1_jab_rev2'; out.mkdir(exist_ok=True)
for d in ['frames_176x168','source','palette','preview','validation']: (out/d).mkdir(exist_ok=True)
a1=zipfile.ZipFile(root/'ricardo_v7_batch_a1_rev2_final_handoff.zip'); orig=zipfile.ZipFile(root/'RICARDO_V7_BATCH_B1_JAB.zip')
get=lambda z,n: Image.open(io.BytesIO(z.read(n))).convert('RGBA')
canonical=a1.read('frames_176x168/ricardo_idle_01.png'); guard=np.array(Image.open(io.BytesIO(canonical)).convert('RGBA')); original=[np.array(get(orig,f'frames_176x168/ricardo_punch_{i:02}.png')) for i in range(1,6)]
assert np.array_equal(guard,original[0]); assert np.array_equal(guard[:46],original[3][:46]); assert np.array_equal(guard[92:],original[3][92:])
# Shift only the existing illustrated arm. Rigid displacement of distal fist, gradual displacement toward shoulder. No new colors.
def lower(src,tip,start,end):
    dst=src.copy(); lost=0
    for x in range(107,176):
        dy=round(tip*min(1,max(0,(x-start)/(end-start))))
        if dy:
            lost+=int(np.count_nonzero(src[92-dy:92,x,3])); dst[46:92,x]=0; dst[46+dy:92,x]=src[46:92-dy,x]
    return dst,lost
partial,l1=lower(original[2],15,109,132); contact,l2=lower(original[3],22,108,134)
print('discarded opaque arm-region pixels',l1,l2)
assert l1==l2==0
arrays=[guard,partial,contact]; frames=[Image.fromarray(a) for a in arrays]
(out/'frames_176x168/ricardo_punch_01.png').write_bytes(canonical)
for i in [1,2]:frames[i].save(out/f'frames_176x168/ricardo_punch_{i+1:02}.png')
# Preserve originals for provenance, not a second complete B1 library.
for n in ['source/ricardo_v7_jab_original_3x2.png','source/ricardo_v7_master_reference.png','composited_hr/ricardo_punch_03_source.png','composited_hr/ricardo_punch_04_source.png','palette/v7_palette_v1.json']:
    (out/('source/'+Path(n).name if n.startswith('composited_hr') else n)).write_bytes(orig.read(n))
# exact source PNGs on which the localized transformation acts
for i in [3,4]: (out/f'source/b1_v1_punch_{i:02}_input.png').write_bytes(orig.read(f'frames_176x168/ricardo_punch_{i:02}.png'))
shutil.copy2(root/'jab_rev2_work/build.py',out/'source/build_revision.py')
# Authoritative timing from P6, including contact-based mapping supported by runtime.
seq=[1,2,3,2,1]; ms=[20,20,70,45,45]; assert sum(ms)==200
manifest={'image':'ricardo_v7_jab_sheet_176x168.png','frameW':176,'frameH':168,'density':2,'anchor':[80,160],'height':67,'facing':1,'anims':{'punch':{'sync':'attack','loop':False,'contact':[2,2],'syncWeights':[v/1000 for v in ms],'durations':[v/1000 for v in ms],'frames':[{'i':i-1} for i in seq]}}}
timing={'punch':{'distinct_frames':3,'sequence':seq,'durations':[v/1000 for v in ms],'loop':False,'sync':'attack','contact':[2,2],'contact_frames':[3]},'asset':{'size':[176,168],'density':2,'anchor':[80,160],'facing':'right','palette':'v7_palette_v1','binary_alpha':True}}
for n,v in [('animation_manifest.json',manifest),('timing.json',timing)]: (out/n).write_text(json.dumps(v,indent=2)+'\n')
atlas=Image.new('RGBA',(528,168)); [atlas.paste(im,(176*i,0)) for i,im in enumerate(frames)]; atlas.save(out/'ricardo_v7_jab_sheet_176x168.png')
# GIF quantization is exact by explicit indexed palette; GIF centiseconds cannot encode 45ms; use 40/50ms for preview only? exact 45 ms unsupported. Instead set 40+50 but engine contact mapping equal 45/45. Document.
pal=json.loads((out/'palette/v7_palette_v1.json').read_text()); colors=[tuple(c) for c in pal['colors']]; lookup={c:i+1 for i,c in enumerate(colors)}; p=[0,0,0]+[c for rgb in colors for c in rgb];p+= [0]*(768-len(p));
def indexed(a,scale):
    idx=np.zeros(a.shape[:2],np.uint8)
    for rgb,i in lookup.items():idx[(a[:,:,3]==255)&np.all(a[:,:,:3]==rgb,axis=2)]=i
    assert np.array_equal(idx!=0,a[:,:,3]==255)
    im=Image.fromarray(idx,'P'); im.putpalette(p); return im.resize((176*scale,168*scale),Image.Resampling.NEAREST)
# Preview at 10ms GIF precision: first recovery 40ms, guard 50ms (5ms difference each).
gifms=[20,20,70,40,50]; gifreports={}
for scale in [1,4]:
    path=out/f'preview/ricardo_v7_jab_preview_{176*scale}x{168*scale}.gif'; imgs=[indexed(arrays[i-1],scale) for i in seq]; imgs[0].save(path,save_all=True,append_images=imgs[1:],duration=gifms,loop=0,disposal=2,transparency=0,optimize=False)
    gif=Image.open(path); decoded=[]
    for j,i in enumerate(seq):
        gif.seek(j); actual=np.array(gif.convert('RGBA')); expected=np.array(frames[i-1].resize((176*scale,168*scale),Image.Resampling.NEAREST)); assert np.array_equal(actual[:,:,3],expected[:,:,3]); assert np.array_equal(actual[expected[:,:,3]>0],expected[expected[:,:,3]>0]);decoded.append(gif.info['duration'])
    assert decoded==gifms and gif.n_frames==len(seq); gifreports[str(scale)]={'decoded_ms':decoded,'pixels_exact':True}
# Validate contact and both facings using exact render transform, using pixel centers relative to anchor.
y,x=np.where((contact[:,:,3]==255)&(np.indices(contact.shape[:2])[0]<92)); xx=int(x.max()); ytip=y[x==xx]; band=y[x>=xx-3]; c_h=(160-float(band.mean()))/2
checks=[]
for i,a in enumerate(arrays):
    ys,xs=np.where(a[:,:,3]>0); used=set(map(tuple,a[a[:,:,3]==255,:3])); b=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)];
    assert used<=set(colors) and set(np.unique(a[:,:,3]))<={0,255}; assert np.array_equal(a[:46],guard[:46]) and np.array_equal(a[92:],guard[92:]) and np.array_equal(a[:,:100],guard[:,:100]);assert min(b[0],b[1],176-b[2],168-b[3])>0
    assert np.array_equal(np.array(atlas.crop((i*176,0,(i+1)*176,168))),a)
    checks.append({'frame':i+1,'bbox':b,'palette_ok':True,'alpha_ok':True,'static_head_rows_0_45':True,'lower_body_rows_92_167_identical':True,'non_striking_side_x_lt_100_identical':True,'ground_last_opaque_row':b[3]-1,'changed_pixels_vs_guard':int(np.count_nonzero(np.any(a!=guard,axis=2)))})
assert 38<=c_h<=42 and 52<=xx-80<=64
# Simulate actual P6 contactFrame algorithm for every millisecond with normalized window.
def pos(t):
    s=t/200;w0=.2;w1=.55
    if s<w0:return min(1,math.floor(s/w0*2))
    if s<w1:return 2
    return min(4,3+math.floor((s-w1)/(1-w1)*2))
assert all(seq[pos(t)]==3 for t in range(40,110)); assert seq[pos(0)]==seq[pos(199)]==1
# Native gameplay-size contact proof, with same anchors and density; show actual choro (C1) at nominal 26 logical anchor separation. Sprite overlap illustrates visual contact only.
choro=zipfile.ZipFile(root/'CHORO_01_V7_FIRST_FIGHT_SET.zip'); enemy=get(choro,'frames_176x128/choro_idle_01.png')
# Full backbuffer 768x432; actual display scale x1 source; corresponding 384x216 logical nearest preview.
font=ImageFont.load_default(); bg=(52,58,69,255)
def place(im,can,anchor,xy,face):
    if face==1:can.alpha_composite(im,(xy[0]-anchor[0],xy[1]-anchor[1]))
    else:can.alpha_composite(im.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(xy[0]-(im.width-anchor[0]),xy[1]-anchor[1]))
proof=Image.new('RGBA',(768,432),bg); d=ImageDraw.Draw(proof)
for row,face in enumerate([1,-1]):
    x0=384; base=194+row*210; ex=x0+face*52
    d.line((25,base,743,base),fill=(151,157,168,255));d.rectangle((20,base-84,748,base-76),fill=(63,87,75,255))
    place(enemy,proof,[80,120],(ex,base),-face);place(frames[2],proof,[80,160],(x0,base),face)
    d=ImageDraw.Draw(proof);d.line((x0,base+2,x0,base+10),fill='white',width=2);d.line((ex,base+2,ex,base+10),fill='white',width=2)
    fx=x0+face*(xx-80+0.5); fy=base-160+float(band.mean());d.ellipse((fx-3,fy-3,fx+3,fy+3),outline=(255,210,64),width=1)
    d.text((24,12+row*210),f'{"RIGHT" if face==1 else "LEFT"} | 26 logical px anchor gap | green = HQ target height | yellow = fist tip',font=font,fill='white')
proof.save(out/'validation/contact_both_facings_768x432.png');proof.resize((384,216),Image.Resampling.NEAREST).save(out/'validation/contact_both_facings_384x216.png')
# Combo strip: original B2 and B4 poses only as visual comparison, not bundled as importable assets.
cross=zipfile.ZipFile(root/'RICARDO_V7_BATCH_B2_CROSS.zip'); slap=zipfile.ZipFile(root/'jab_rev2_work/RICARDO_V7_BATCH_B4_SLAP_v1.zip')
combo=[('A1 guard',frames[0]),('B1 Rev2 contact',frames[2]),('B1 recovery',frames[0]),('B2 v1 contact',get(cross,'frames_176x168/ricardo_cross_04.png')),('B4 v1 contact',get(slap,'frames_176x168/ricardo_slap_02.png'))]
strip=Image.new('RGBA',(880,192),bg);d=ImageDraw.Draw(strip)
for i,(label,im) in enumerate(combo):
    strip.alpha_composite(im,(i*176,18)); d.text((i*176+4,3),label,fill='white',font=font); d.line((i*176+8,178,i*176+168,178),fill=(120,128,140,255))
strip.save(out/'validation/combo_contact_strip_2x.png');strip.resize((440,96),Image.Resampling.NEAREST).save(out/'validation/combo_contact_strip_logical.png')
atlas.resize((1584,504),Image.Resampling.NEAREST).save(out/'validation/jab_qa_3x.png')
report={'status':'experimental candidate; image and static source checks only','source_engine':'BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_6.html','engine_sha256':hashlib.sha256((root/'civ_f01_work/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_6.html').read_bytes()).hexdigest(),'engine_attack':{'key':'jab','pose':'punch','duration_ms':200,'active_window_ms':[40,110],'range_logical':[2,26],'damage':10,'chain':'cross','chain_threshold':0.1},'canonical_a1_guard_byte_identical':(out/'frames_176x168/ricardo_punch_01.png').read_bytes()==canonical,'contact':{'frame':3,'sequence_position_zero_based':2,'rightmost_x':xx,'tip_y_range':[int(ytip.min()),int(ytip.max())],'outer_4_column_centroid_y':float(band.mean()),'height_above_anchor_logical':c_h,'reach_source_px':xx-80,'reach_logical_px':(xx-80)/2,'target_height_logical':[38,42],'tip_span_height_logical':[(160-int(ytip.max()))/2,(160-int(ytip.min()))/2],'mirror_tip_interval_logical_right':[(xx-80)/2,(xx-79)/2],'mirror_tip_interval_logical_left':[-(xx-79)/2,-(xx-80)/2],'verified_active_window_ms':[40,110]},'frame_checks':checks,'timing_ms':ms,'gif_preview_ms':gifms,'gif_checks':gifreports,'opaque_pixels_discarded_by_transform':[l1,l2],'limitations':['Localized vertical column displacement of original illustrated arm; diagonal shoulder/forearm texture stretch may be visible. No new source illustration.','Nominal engine range 26 logical px; old art reach 31.5 preserved within previous 52–64 source pixel art band; actual enemy width/contact requires runtime check.','GIF quantization changes 45/45 ms recovery to 40/50 ms; total and contact timing exact.','Both facings inspected using the documented anchor transform, not actual runtime.','B2 and B4 shown only as reference in combo strip; B2 continuity not revised. Combo may chain before full recovery.','Preview 8 executable not found; no official validator or runtime tests.']}
(out/'validation/validation_report.json').write_text(json.dumps(report,indent=2)+'\n')
notes='''# B1 Jab Rev2 — Claude import notes

Replace only `punch` in the experimental Ricardo manifest, preserving all existing mechanics. Source reference is the archived Preview 6 HTML, the latest located executable at production time. `ATK.jab`: d=.2, a=[.04,.11], r=[2,26], dmg=10, chain=cross, ch=.1. No changes to these values. `POSE2ANIM.punch = punch`.

Use three unique PNGs, or atlas `ricardo_v7_jab_sheet_176x168.png` (three columns); 176x168, density 2, anchor [80,160], facing 1. Manifest local indices [0,1,2,1,0]; remap to global atlas indices on import. `contact:[2,2]` refers to zero-based SEQUENCE positions, not atlas index; Preview 6 `contactFrame` maps pre-hit frames across 0–40ms, contact 40–110ms, recovery 110–200ms. No loop. `syncWeights` are fallback timings. Preview GIFs represent 45/45ms recovery as 40/50ms because GIF stores centiseconds; hit window and total duration unchanged.

Contact tip x=143 (63 source px from anchor, 31.5 logical); y=76–84 (38–42 logical above ground). Distal fist translated down 22 source pixels, original reach preserved. Two source poses lowered using column shifts; all pixels in head rows 0–45, lower body rows 92–167, and x<100 unchanged. No new palette colors. A1 Rev2 canonical guard PNG exact. No grip point added (unarmed strike). Mirror via existing renderer; no separate left-facing sprites required. Reference original B1 source illustrations and input cells included; original packages unchanged.

Visual proof: `validation/contact_both_facings_384x216.png` is a static mock at actual logical size with CHORO_01 C1 guard and 26px anchor separation, not runtime evidence. `combo_contact_strip_logical.png` includes old cross/slap reference poses for comparison only. Chain can enter cross before full jab recovery, so test chain and interruption separately. Verify at actual target range, both facings, Choro/civilian body contact, combo recovery, hitstop and sprite flash. Do not import QA art. Preview 8 runtime and official validator pending. Minor localized diagonal stretching may remain; candidate only.
'''
(out/'CLAUDE_IMPORT_NOTES.md').write_text(notes)
zipname=root/'RICARDO_V7_BATCH_B1_JAB_REV2.zip'
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(out.rglob('*')):
        if f.is_file():z.write(f,f.relative_to(out))
with zipfile.ZipFile(zipname) as z:assert z.testzip() is None;print('ZIP',zipname,zipname.stat().st_size,len(z.namelist()))
print('contact',report['contact'])
