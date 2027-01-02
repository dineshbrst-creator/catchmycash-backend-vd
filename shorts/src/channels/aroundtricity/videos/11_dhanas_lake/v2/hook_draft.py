# lays words and counter over the half-size frames: moving draft of the lightning hook
import glob,os,subprocess,math,sys
from PIL import Image,ImageDraw,ImageFont
D='/home/user/catchmycash-backend-vd/shorts/src/channels/aroundtricity/videos/11_dhanas_lake/'; F=D+'blender/Poppins-Bold.ttf'; fr='/home/user/dhanas/fr/l_draft1/'; out='/home/user/dhanas/sr/hook'; os.makedirs(out,exist_ok=True)
ft=lambda s:ImageFont.truetype(F,s); GOLD,W,INK=(255,182,42),(255,255,255),(8,40,34)
hits=[round(28+44*n/13) for n in range(14)]+[80]
CAP=[(0,90,[[('Is',0),('jheel',7),('ne',14),('15',18),('buildings',28),('ke',39)],[('bijli',43),('bill',52),('ghataye…',56)]]),(90,139,[[('bina',91),('kisi',99)],[('alag',106),('taar',113),('ke!',119)]]),(140,169,[[('Kaise?',141)]])]
def big(im,t,y,size,col,f0,f,rot=0,sub=None):
    u=min(1,(f-f0+1)/6); k=.55+.45*u+.12*math.sin(u*math.pi); s=int(size*k); L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L); d.text((270,y),t,font=ft(s),fill=col,anchor='mm',stroke_width=max(2,s//11),stroke_fill=INK)
    if sub: d.text((270,y+size*.82),sub,font=ft(23),fill=W,anchor='mm',stroke_width=3,stroke_fill=INK)
    im.alpha_composite(L.rotate(rot,center=(270,y),resample=Image.BICUBIC) if rot else L)
for f in range(169):
    im=Image.open(f'{fr}l{f:04d}.png').convert('RGBA'); d=ImageDraw.Draw(im,'RGBA')
    t='AI + 3D VISUAL · symbolic'; w=d.textlength(t,font=ft(11)); d.rounded_rectangle((30,110,46+w,130),10,fill=(6,40,34,190)); d.text((38,120),t,font=ft(11),fill=W,anchor='lm')
    n=sum(f>=h for h in hits)
    if n and f<104: last=[h for h in hits if f>=h][-1]; big(im,str(n),196,104 if n<15 else 124,GOLD,last-2,f,0,'BUILDING' if n==1 else 'BUILDINGS')
    if 108<=f<140: big(im,'TAAR KAHAN HAI?',214,52,W,108,f,-3)
    if f>=140: big(im,'KAISE?',214,104,GOLD,140,f,-4)
    for a,b,R in CAP:
        if a<=f<b:
            fo=ft(25); sp=d.textlength(' ',font=fo); ws=[sum(d.textlength(x,font=fo) for x,_ in r)+sp*(len(r)-1) for r in R]; h=35*len(R)+14; d=ImageDraw.Draw(im,'RGBA'); y=742-h/2; d.rounded_rectangle((270-max(ws)/2-16,y,270+max(ws)/2+16,y+h),11,fill=(6,40,34,225)); al=[s for r in R for _,s in r]
            for j,r in enumerate(R):
                x=270-ws[j]/2
                for q,s in r: nx=min([v for v in al if v>s]+[b]); d.text((x,y+25+35*j),q,font=fo,fill=GOLD if s<=f<nx else W if f>=s else (255,255,255,120),anchor='lm'); x+=d.textlength(q,font=fo)+sp
    im.convert('RGB').save(f'{out}/{f:04d}.jpg',quality=94)
A=D+'audio/'; B=D+'v2/audio/'; I=[(B+'voice_v2c.mp3',0,2.2,5.55),(B+'sfx_charge.mp3',0,.4,.7),(B+'sfx_strike.mp3',.47,.29,4),(B+'sfx_crackle.mp3',.75,.11,2.55),(B+'sfx_night.mp3',3.1,.8,2.5),(A+'sfx_hit_soft.mp3',4.62,.45,1)]+[(A+'sfx_pop_soft.mp3',h/30,.14,.5) for h in hits[:-1]]+[(A+'sfx_ding.wav',hits[-1]/30,.6,1.5)]
c=['ffmpeg','-v','error','-y','-framerate','30','-i',out+'/%04d.jpg']
for p,*_ in I: c+=['-i',p]
g=''.join(f'[{i+1}:a]atrim=0:{l},afade=t=out:st={max(0,l-.25)}:d=0.25,volume={v},aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(t*1000)}:all=1[a{i}];' for i,(p,t,v,l) in enumerate(I))+''.join(f'[a{i}]' for i in range(len(I)))+f'amix=inputs={len(I)}:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]'
o='/home/user/catchmycash-backend-vd/shorts/out/dhanas_short_hook_draft_v1.mp4'; subprocess.run(c+['-filter_complex',g,'-map','0:v','-map','[a]','-t','5.633','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',o],check=True)
s=[0,10,17,24,40,60,84,100,118,136,150,166]; S=Image.new('RGB',(12*200,356))
for i,f in enumerate(s): S.paste(Image.open(f'{out}/{f:04d}.jpg').resize((200,356)),(i*200,0))
S.save('/home/user/dhanas/chk/hookd.jpg'); print('saved',os.path.getsize(o)//1024,'KB')
