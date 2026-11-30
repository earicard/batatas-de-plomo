import time
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1300,'height':700})
    pg.goto('file:///home/claude/batatas/dist/index.html'); time.sleep(1)
    pg.evaluate("""()=>{ const poses=[{},{armF:'belly',armB:'belly'},{armF:'pat',armB:'belly',ex:'laugh',jig:1,bel:1},{armF:'flex',armB:'flex',cf:2,chest:1,bel:1},{lf:3,lb:-3,lfl:1,lean:3,armF:'guard',armB:'back',ex:'serious'},{armF:'punch',lean:2,ex:'shout',bel:1},{kick:1,lean:-2,cf:2,armF:'guard',armB:'back',ex:'serious',bel:2},{lean:-1,bel:6,jig:1,armF:'back',armB:'back',ex:'shout',lf:3,lb:-2},{armF:'up',armB:'up',bel:4,lf:3,lfl:5,lb:-3,lbl:5,ex:'shout'},{armF:'flex',armB:'flex',chest:2,bel:5,jig:1,cf:3,ex:'shout'}];
      const cv=document.createElement('canvas'); cv.width=1300; cv.height=700; cv.style.cssText='position:fixed;left:0;top:0;z-index:9;background:#6a8aa8'; document.body.appendChild(cv);
      const c=cv.getContext('2d'); c.imageSmoothingEnabled=false; c.fillStyle='#b0a694'; c.fillRect(0,0,1300,700);
      poses.forEach((o,i)=>__B.blitSprite(c,__B.ricardoSprite(o),80+(i%5)*250,300+Math.floor(i/5)*330,1,false,3));
      ['smirk','serious','laugh','sad','hungry','shout'].forEach((e,i)=>__B.drawPortrait(c,1100,10+i*0,e,1));
      ['smirk','serious','laugh','sad','hungry','shout'].forEach((e,i)=>__B.drawPortrait(c,1180,10+i*112,e,5)); }""")
    pg.screenshot(path='/home/claude/batatas/test/shots/50_ricardo_sheet.png'); b.close()
