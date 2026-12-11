# usage: python3 -I flipreel.py <card_dir> <out.mp4> [hold_sec=2.6]
import sys,os,glob,base64,shutil,subprocess
from playwright.sync_api import sync_playwright
D,OUT=sys.argv[1],sys.argv[2]; HOLD=float(sys.argv[3]) if len(sys.argv)>3 else 2.6
FPS=30; TF=16  # transition frames (~0.53s)
cards=sorted(glob.glob(os.path.join(D,'0[0-9].jpg'))); N=len(cards)
uri=[ 'data:image/jpeg;base64,'+base64.b64encode(open(c,'rb').read()).decode() for c in cards]
TPL='''<html><head><style>*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;background:radial-gradient(circle at 50% 40%,#23262E,#0D0E11 70%);overflow:hidden;font-family:'Noto Sans CJK KR',sans-serif}
.top{position:absolute;top:150px;left:0;right:0;text-align:center;color:#fff;font-size:46px;font-weight:800}.top i{color:#FFD400;font-style:normal}
.stage{position:absolute;left:0;top:285px;width:1080px;height:1350px;perspective:2600px}
.c{position:absolute;inset:0;background-size:cover;box-shadow:0 30px 80px rgba(0,0,0,.6)}
.cur{transform-origin:left center;backface-visibility:hidden}
.sh{position:absolute;inset:0;background:#000;pointer-events:none}
.dots{position:absolute;top:1690px;left:0;right:0;display:flex;justify-content:center;gap:18px}.dots b{width:18px;height:18px;border-radius:50%;background:#555}.dots b.on{background:#FFD400;width:48px;border-radius:9px}
.hint{position:absolute;top:1760px;left:0;right:0;text-align:center;color:#aaa;font-size:34px}
</style></head><body><div class="top">sporters<i>•</i></div>
<div class="stage"><div class="c" id="nx"></div><div class="sh" id="sh"></div><div class="c cur" id="cu"></div></div>
<div class="dots" id="dots"></div><div class="hint" id="hint"></div></body></html>'''
tmp=OUT+'_frames'; shutil.rmtree(tmp,ignore_errors=True); os.makedirs(tmp)
fi=0
def save(src):
    global fi; shutil.copy(src,f'{tmp}/{fi:05d}.jpg'); fi+=1
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1080,'height':1920}); pg.set_content(TPL)
    def frame(i,t):  # i=current card, t=0..1 flip progress to i+1
        ease=t*t*(3-2*t)
        pg.evaluate('''([cu,nx,ang,sh,i,n,last])=>{document.getElementById('cu').style.backgroundImage=`url(${cu})`;
        const x=document.getElementById('nx');x.style.backgroundImage=nx?`url(${nx})`:'none';x.style.visibility=nx?'visible':'hidden';
        document.getElementById('cu').style.transform=`rotateY(${ang}deg)`;document.getElementById('sh').style.opacity=sh;
        document.getElementById('dots').innerHTML=Array.from({length:n},(_,k)=>`<b class="${k==i?'on':''}"></b>`).join('');
        document.getElementById('hint').textContent=last?'댓글로 A / B 남겨주세요 👇':'다음 장으로 →';}''',
        [uri[i], uri[i+1] if i+1<N else None, -100*ease, 0.55*(1-ease) if t>0 else 0, i+(1 if t>0.5 else 0), N, i==N-1])
        pg.wait_for_timeout(30); path=f'{tmp}/_f.jpg'; pg.screenshot(path=path,type='jpeg',quality=90); return path
    for i in range(N):
        hold=frame(i,0); 
        for _ in range(int(HOLD*FPS)*(1 if i<N-1 else 2)): save(hold)
        if i<N-1:
            for k in range(1,TF+1): save(frame(i,k/TF))
    b.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{tmp}/%05d.jpg','-f','lavfi','-i','anullsrc=r=48000:cl=stereo',
 '-shortest','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],check=True)
shutil.rmtree(tmp); print('ok',OUT)
