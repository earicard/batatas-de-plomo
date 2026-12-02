from PIL import Image,ImageDraw
import numpy as np,zipfile,io
from pathlib import Path
r=Path('/mnt/data');z=zipfile.ZipFile(r/'RICARDO_V7_BATCH_B2_CROSS.zip'); a1=zipfile.ZipFile(r/'ricardo_v7_batch_a1_rev2_final_handoff.zip')
def read(z,n):return np.array(Image.open(io.BytesIO(z.read(n))).convert('RGBA'))
g=read(a1,'frames_176x168/ricardo_idle_01.png'); a=[read(z,f'frames_176x168/ricardo_cross_{i:02}.png') for i in range(1,7)]
def segments(row):
 x=np.where(row[:,3]>0)[0];return [(int(t[0]),int(t[-1])+1) for t in np.split(x,np.where(np.diff(x)>1)[0]+1) if len(t)]
def align_lower(s):
 d=s.copy()
 # Keep turned hip and upper thigh; smoothly match leg positions to guard in rows 100..119, then reuse canonical calves and boots.
 for y in range(100,120):
  f=(y-99)/21; ss=segments(s[y]); gg=segments(g[y]);
  if len(ss)!=len(gg):
   # use outer bounds, preserve gap with affine transform
   ss=[(ss[0][0],ss[-1][1])] if ss else []; gg=[(gg[0][0],gg[-1][1])] if gg else []
  if not ss or not gg:continue
  d[y]=0
  for (l,h),(gl,gh) in zip(ss,gg):
   nl=round(l*(1-f)+gl*f);nh=round(h*(1-f)+gh*f)
   if nh>nl:d[y,nl:nh]=s[y,np.rint(np.linspace(l,h-1,nh-nl)).astype(int)]
 d[120:]=g[120:]
 return d
# move free arm only, with tapered displacement of the distal pixels. start after chest; keep lower torso and legs intact
s=a[3].copy(); c=s.copy()
for x in range(101,176):
 dy=round(31*min(1,max(0,(x-100)/43)))
 if dy:
  c[:94,x]=0
  # head not in this x band, preserve whole skin shape where arm is free
  c[dy:94,x]=s[:94-dy,x]
  # where x intersects belly (x101-104), preserve untouched below arm; avoid shift of belly
  if x<=104:c[70:,x]=s[70:,x]
# align lower body
arr=[g,align_lower(a[1]),align_lower(c),align_lower(a[4])]
b=Image.new('RGBA',(176*4,168),(60,60,60,255));
for i,v in enumerate(arr):b.alpha_composite(Image.fromarray(v),(i*176,0));
b.resize((176*4*3,168*3),Image.Resampling.NEAREST).save(r/'cross_rev2_work/candidate.png')
for i,v in enumerate(arr):Image.fromarray(v).save(r/f'cross_rev2_work/candidate{i}.png')
