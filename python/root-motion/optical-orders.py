#!/usr/bin/env python3
"""FAB Atlas 03 original optical-orders motion study.
Ideal scalar 1D coherent on-axis binary amplitude grating, 50% fill. No source footage,
no commercial scanner prediction, no arbitrary physical dimensions. Pupil spatial
cutoff q=p NA/λ, cm=sin(πm/2)/(πm), c0=.5; I=|Σ cm exp(2πimx/p)|².
Sources: MIT OCW 2.71 Optics Lecture 22 and Problem Set 8 (coherent imaging);
https://ocw.mit.edu/courses/2-71-optics-spring-2009/resources/mit2_71s09_lec22/
https://www.asml.com/en/technology/lithography-principles/rayleigh-criterion
Harvard CNS Nanofabrication Summer School, Photolithography p36; simplified DOF.
https://cns1.rc.fas.harvard.edu/facilities/docs/2014%20Nanofabrication%20Summer%20School%20-%20Photolithography.pdf#page=36
Run with Vazirmatn ttf, Python numpy/Pillow and ffmpeg. Silent VP9, no external media.
"""
import math, sys, subprocess, json, hashlib
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;W=1280;H=720;FONT=sys.argv[1];LATIN='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
@lru_cache(maxsize=60)
def f(s,w=550):
 a=ImageFont.truetype(FONT,s)
 try:a.set_variation_by_axes([w])
 except Exception:pass
 return a
@lru_cache(maxsize=20)
def en(s):return ImageFont.truetype(LATIN,s)
INK='#213D5D';MUTED='#456782';BLUE='#2E61A6';TEAL='#176F82';PURP='#674997';GOLD='#90621F';PANEL='#F8FBFF';BORDER='#BCCEE2';PALE='#E5ECF9';RED='#9A4835'
PH=[(0,5,'الگو، مجموعه‌ای از بسامدهاست','MASK → DIFFRACTION ORDERS',BLUE,['ماسک دامنه‌ای تناوبی، پرتو ورودی را به مرتبه‌های پراش تبدیل می‌کند.','جزئیات تناوبی تصویر در ضرایب فضایی حمل می‌شوند.'],'مدل همدوس تک‌بعدی با تناوب p و نسبت باز ۵۰٪.'),(5,12,'اگر فقط مرتبه صفر عبور کند','NARROW PUPIL · DC ONLY',PURP,['دهانهٔ محدود فقط مرتبهٔ صفر را عبور می‌دهد؛ تصویر همگن می‌شود.','بدون مرتبه‌های بالاتر، اطلاعات خط و فاصله در تصویر بازسازی نمی‌شود.'],'در این مدل شدت نسبی ۰٫۲۵ و مدولاسیون صفر است.'),(12,19,'بازگشت مرتبه‌های اول؛ ظهور کنتراست','PASSING ±1',BLUE,['با پذیرش مرتبه‌های مثبت و منفی یک، میدان‌ها در صفحه تصویر جمع می‌شوند.','شدت، مربع قدرمطلق میدان است؛ نوارهای روشن و تاریک پدید می‌آیند.'],'تصویر شدت ایده‌آل است، نه آستانهٔ شیمیایی رزین.'),(19,26,'مرتبه‌های بالاتر، جزئیات بیشتری می‌آورند','PASSING ±1 AND ±3',TEAL,['عبور مرتبه‌های مثبت و منفی سه شکل فضایی را به ماسک نزدیک‌تر می‌کند.','حذف بسامدهای بالاتر همچنان لبه‌ها را محدود می‌کند و نوسان موضعی ممکن است.'],'بسامدهای زوج این ماسک ایده‌آل صفرند.'),(26,33,'بهبود تفکیک، هزینهٔ فوکوس دارد','RESOLUTION ↔ DEPTH OF FOCUS',GOLD,['افزایش NA جمع‌آوری بسامد فضایی را بیشتر می‌کند.','با طول موج و ضرایب فرایندی ثابت، CD با معکوس NA و DOF با معکوس مربع NA متناسب‌اند.'],'افزایش NA از ۰٫۳۳ به ۰٫۵۵؛ مثال نسبی است، نه اندازهٔ قطعه.')]

def text(d,x,y,t,size=21,c=INK,a='ra',rtl=True,w=600):d.text((x,y),t,fill=c,font=f(size,w) if rtl else en(size),anchor=a,direction='rtl' if rtl else 'ltr',language='fa' if rtl else 'en')
def wrap(d,x,y,t,size=22,width=324,c=INK,w=550):
 lines=[];cur=''
 for k in t.split():
  s=(cur+' '+k).strip()
  if cur and d.textlength(s,font=f(size,w),direction='rtl',language='fa')>width:lines.append(cur);cur=k
  else:cur=s
 if cur:lines.append(cur)
 for line in lines:text(d,x,y,line,size,c,w=w);y+=int(size*1.65)
 return y

def rect(d,xy,fill=PANEL,outline=BORDER,r=12,w=2):d.rounded_rectangle(xy,r,fill,outline,width=w)
def arrow(d,a,b,c=BLUE,w=3):
 d.line((a,b),fill=c,width=w);ang=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-11*math.cos(ang-.45),b[1]-11*math.sin(ang-.45)),(b[0]-11*math.cos(ang+.45),b[1]-11*math.sin(ang+.45))],fill=c)
def cl(t):return float(np.clip(t,0,1))
def ease(t):t=cl(t);return t*t*(3-2*t)
M=np.arange(-15,16);X=np.linspace(-1.5,1.5,1201);C=.5*np.sinc(M/2)
def spectrum(q,x=X):
 keep=np.abs(M)<=q+1e-10;Ea=np.sum(C[keep,None]*np.exp(2j*np.pi*M[keep,None]*x[None,:]),axis=0);return np.abs(Ea)**2

def plot(d,x,y,w,h,q,mask=True):
 # Absolute common normalized intensity axis avoids exaggerating contrast as aperture changes.
 Ymax=1.5; x0=x+49;x1=x+w-21;y0=y+20;y1=y+h-38
 d.line((x0,y0,x0,y1),fill=MUTED,width=2);d.line((x0,y1,x1,y1),fill=MUTED,width=2)
 for tick in [0,.5,1,1.5]:
  yy=y1-(y1-y0)*tick/Ymax;d.line((x0,yy,x1,yy),fill='#DCE6EF',width=1);text(d,x0-8,yy-8,str(tick).rstrip('0').rstrip('.') if tick!=0 else '0',15,MUTED,'ra',False)
 for tick in [-1,0,1]:
  xx=x0+(x1-x0)*(tick+1.5)/3;d.line((xx,y0,xx,y1),fill='#DFE7F2',width=1);text(d,xx,y1+9,str(tick),15,MUTED,'ma',False)
 if mask:
  # true mask amplitude transmission squared, periodic binary pattern; dashed guide.
  for j in [-1,0,1]:
   xa=x0+(x1-x0)*(j-.25+1.5)/3;xb=x0+(x1-x0)*(j+.25+1.5)/3;yy=y1-(y1-y0)/Ymax
   d.line((xa,y1,xa,yy,xb,yy,xb,y1),fill='#826CAD',width=2)
 I=spectrum(q);px=x0+(x1-x0)*(X+1.5)/3;py=y1-(y1-y0)*I/Ymax;pts=list(zip(px,py));d.polygon([(px[0],y1)]+pts+[(px[-1],y1)],fill='#D8ECEF');d.line(pts,fill=TEAL,width=4)
 # dashed binary outline above fill (not claimed actual data)
 if mask:
  for j in [-1,0,1]:
   xa=x0+(x1-x0)*(j-.25+1.5)/3;xb=x0+(x1-x0)*(j+.25+1.5)/3;yy=y1-(y1-y0)/Ymax
   for v in np.arange(xa,xb,10):d.line((v,yy,min(v+4,xb),yy),fill=PURP,width=2)
 text(d,x1,y+1,'I / I₀',16,MUTED,'ra',False);text(d,x1,y1+18,'x / p',16,MUTED,'ra',False)
 text(d,x0+4,y0-17,'تصویر شدت محاسبه‌شده',16,TEAL,'la',True,700);text(d,x1-45,y0-17,'خط‌چین: ماسک',16,PURP,'ra',True,650)

def mask_icon(d,cx,y,s=1):
 # Perspective transparent glass plate carrying dark opaque stripes, all drawn originally.
 x0=cx-66*s;x1=cx+66*s;dep=24*s
 d.polygon([(x0,y),(x1,y),(x1+dep,y+19*s),(x0+dep,y+19*s)],fill='#C2D9F0',outline='#5A8DBD');d.polygon([(x0+dep,y+19*s),(x1+dep,y+19*s),(x1+dep,y+31*s),(x0+dep,y+31*s)],fill='#8CACCF')
 for j in range(6):
  xx=x0+j*22*s;d.polygon([(xx,y),(xx+11*s,y),(xx+11*s+dep,y+19*s),(xx+dep,y+19*s)],fill='#425A79')

def optics(d,q,u):
 # Schematic visual of spatial frequency filtering, not actual ray engineering.
 mask_icon(d,144,228);text(d,160,207,'ماسک تناوبی',18,INK,'ma')
 for k in [-1,0,1]:arrow(d,(65,267+k*11),(120,267+k*11),BLUE,3)
 p0=(220,260);p1=(433,260);p2=(686,260)
 # Draw pupil plane behind sticks, with proportional pass window.
 rect(d,(375,209,492,339),'#DDE6F6','#7F9CC1',12,2);ap=q*12;d.ellipse((433-ap,273-ap,433+ap,273+ap),fill='#FFFFFF',outline=PURP,width=3)
 text(d,433,188,'دهانهٔ اپتیک',20,PURP,'ma');text(d,433,349,f'q = p·NA/λ = {q:.2f}',18,PURP,'ma',False)
 for m in [-5,-3,-1,0,1,3,5]:
  cy=273+m*12;c=TEAL if abs(m)<=q else '#A7B4C7';d.line((220,260,363,cy,433,cy),fill=c,width=2 if abs(m)>1 else 4)
  if abs(m)<=q:arrow(d,(433,cy),(650,260+m*3),TEAL,2 if abs(m)>1 else 4)
 # Output intensity stripe patch sampled from exact mathematical model, not sketch.
 n=135;xx=np.linspace(-1.1,1.1,n);ii=spectrum(q,xx);blue=np.array([35,68,105]);light=np.array([225,245,244]);
 for j,val in enumerate(ii):
  c=tuple((blue+(light-blue)*min(1,float(val)/1.35)).astype(int));d.line((653+j*.80,228,653+j*.80,316),fill=c,width=2)
 d.rectangle((653,228,761,316),outline='#46779C',width=2);text(d,707,207,'تصویر شدت',18,INK,'ma');text(d,707,329,'خروجی مدل',16,MUTED,'ma')

def trade(d,u):
 # Normalized illustrative scaling comparison, data generated from closed form.
 a=1+(2/3)*ease(u*1.25);xx=np.linspace(1,5/3,120);x0,x1=103,757;y0,y1=245,530;Y=lambda v:y1-(y1-y0)*v/1.1;Xf=lambda v:x0+(x1-x0)*(v-1)/(2/3)
 for val in [0,.25,.5,.75,1.0]:
  yy=Y(val);d.line((x0,yy,x1,yy),fill='#D3DFEA',width=1);text(d,x0-9,yy-8,f'{val:g}',16,MUTED,'ra',False)
 d.line((x0,y0,x0,y1,x1,y1),fill=MUTED,width=2)
 for v in [1,1.2,1.4,1.66]:
  x=Xf(v);d.line((x,y0,x,y1),fill='#ECF1F7',width=1);text(d,x,y1+10,f'{v:.2f}',16,MUTED,'ma',False)
 for powr,col,lab in [(1,TEAL,'CD / CD₀'),(2,PURP,'DOF / DOF₀')]:
  pts=[(Xf(v),Y(v**-powr)) for v in xx];d.line(pts,fill=col,width=4);xx0=Xf(a);yy=Y(a**(-powr));d.ellipse((xx0-6,yy-6,xx0+6,yy+6),fill=col,outline='white',width=2)
  d.line((xx0,yy,xx0,y1),fill=col,width=1)
 d.line((270,215,304,215),fill=TEAL,width=5);text(d,315,207,'CD / CD₀',18,TEAL,'la',False);d.line((500,215,534,215),fill=PURP,width=5);text(d,545,207,'DOF / DOF₀',18,PURP,'la',False)
 rect(d,(108,557,380,603),'#E1EFF0','#BED8DB',10,1);text(d,244,567,f'CD/CD₀ = {1/a:.2f}',21,TEAL,'ma',False);rect(d,(468,557,741,603),'#EDE7F7','#C8BDE0',10,1);text(d,604,567,f'DOF/DOF₀ = {1/a**2:.2f}',21,PURP,'ma',False)
 text(d,751,238,'NA / NA₀',16,MUTED,'ra',False)

def frame(t):
 idx=next((i for i,p in enumerate(PH) if p[0]<=t<p[1]),4);a,b,title,eng,accent,paras,take=PH[idx];u=cl((t-a)/(b-a));im=Image.new('RGB',(W,H),'#F8F9FE');d=ImageDraw.Draw(im)
 for yy in range(H):
  g=yy/H;d.line((0,yy,W,yy),fill=(int(249-8*g),int(250-9*g),int(254-3*g)))
 rect(d,(38,25,376,65),accent,None,20,0);text(d,56,35,'FAB ATLAS / 03 · OPTICAL STUDY',17,'#FFFFFF','la',False)
 text(d,1240,29,'اپتیک تصویر و فضای بسامد',19,accent);text(d,1240,77,title,40,INK,w=800);text(d,39,122,eng,19,MUTED,'la',False);d.line((38,165,1242,165),fill=BORDER,width=2)
 rect(d,(38,179,816,620),'#F8FCFF',BORDER,17,2);rect(d,(837,179,1242,620),'#FFFFFF',BORDER,17,2)
 text(d,1211,205,f'مرحلهٔ {str(idx+1).translate(str.maketrans("12345","۱۲۳۴۵"))} از ۵',17,accent);y=258
 for para in paras:
  y0=y;y=wrap(d,1208,y,para,23,343,INK,560)+20;d.rounded_rectangle((1221,y0,1225,y-20),2,fill=accent)
 d.line((856,520,1212,520),fill='#D9E4EC',width=2);wrap(d,1208,536,take,19,342,accent,690)
 if idx==0:
  # even spatial frequencies vanish for the centered 50%-open rectangular mask.
  mask_icon(d,212,247,1.65);text(d,231,216,'ماسک دامنه‌ای',19,INK,'ma');arrow(d,(348,270),(430,270),BLUE,4);text(d,603,214,'مرتبۀ پراش',19,INK,'ma');basey=371
  d.line((462,basey,783,basey),fill=MUTED,width=2)
  for m in range(-5,6):
   c=.5*np.sinc(m/2);x=622+m*28;h=abs(c)*235*ease(u*1.9);d.line((x,basey,x,basey-h),fill=TEAL if m==0 else PURP,width=11);text(d,x,basey+10,str(m),15,MUTED,'ma',False)
  text(d,471,basey-137,'|cₘ|',16,MUTED,'la',False);text(d,280,425,'m=0, ±1, ±3, ±5, …',20,TEAL,'ma',False);text(d,638,427,'c₀ = 0.5',20,TEAL,'ma',False)
  rect(d,(65,461,790,593),'#E5ECFA','#C6D8E9',10,1);text(d,427,483,'cₘ = sin(πm / 2) / (πm)     ·     m ≠ 0',23,BLUE,'ma',False);text(d,427,535,'پهنای باز ۵۰٪؛ ضرایب دامنه، بدون واحد',20,INK,'ma');
 elif idx in (1,2,3):
  q=.82 if idx==1 else (.82+.58*ease(u*1.35) if idx==2 else 1.4+2*ease(u*1.4));optics(d,q,u)
  plot(d,55,386,741,215,q,True)
 else:trade(d,u)
 # time rail
 names=['ماسک','دهانه','مرتبهٔ اول','جزئیات','تریدآف'];x=38;w=(1204-40)/5
 for i,(aa,bb,_,_,c,_,_) in enumerate(PH):
  xx=x+i*(w+10);d.rounded_rectangle((xx,638,xx+w,647),4,fill='#D3DDEC');p=cl((t-aa)/(bb-aa));
  if p>0:d.rounded_rectangle((xx,638,xx+w*p,647),4,fill=c)
  text(d,xx+w/2,653,names[i],17,accent if idx==i else MUTED,'ma')
 text(d,39,689,f'{int(t):02d} / 33 s',15,MUTED,'la',False);text(d,1241,689,'MIT OCW Optics · ASML Rayleigh · Harvard CNS · Ideal coherent 1-D model',15,MUTED,'ra',False)
 return im

def verify():
 # Analytic checks independent of Fourier synthesis: DC intensity, first terms,
 # Parseval mean intensity and mirror symmetry over a period, limiting q.
 x=np.linspace(-.5,.5,40001);i0=spectrum(.82,x);assert np.max(abs(i0-.25))<1e-14
 i1=spectrum(1.4,x);f1=(.5+2/math.pi*np.cos(2*math.pi*x))**2;assert np.max(abs(i1-f1))<1e-12
 i3=spectrum(3.4,x);f3=(.5+2/math.pi*np.cos(2*math.pi*x)-2/(3*math.pi)*np.cos(6*math.pi*x))**2;assert np.max(abs(i3-f3))<1e-12
 actual=float(np.trapezoid(i3,x));expect=.25+2/math.pi**2+2/(3*math.pi)**2;assert abs(actual-expect)<1e-10 and actual<.5
 assert np.max(abs(i3-i3[::-1]))<1e-12
 assert abs((.33/.55)-.6)<1e-12 and abs((.33/.55)**2-.36)<1e-12
 return {'independent_grid_samples':len(x),'max_error_dc':float(np.max(abs(i0-.25))),'max_error_first':float(np.max(abs(i1-f1))),'max_error_third':float(np.max(abs(i3-f3))),'mean_intensity_passed_3':actual,'parseval_expected':expect,'CD_ratio':.6,'DOF_ratio':.36,'model_limitations':'1D coherent scalar on-axis hard pupil; mask amplitude centered rect; no off-axis, OPC, partial coherence, resist or process prediction.'}
if __name__=='__main__':
 print(json.dumps(verify(),ensure_ascii=False),flush=True)
 if '--preview' in sys.argv:
  for i,t in enumerate([3.5,9.2,16.9,24.8,31.9]):frame(t).save(D/f'preview-{i+1}.jpg',quality=94)
  sys.exit(0)
 fps=24;out=D/'optical-orders.webm';p=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libvpx-vp9','-b:v','0','-crf','27','-cpu-used','4','-pix_fmt','yuv420p',str(out)],stdin=subprocess.PIPE)
 for j in range(33*fps):
  p.stdin.write(frame(j/fps).tobytes())
  if j%120==0:print(j,'/',33*fps,flush=True)
 p.stdin.close();assert p.wait()==0
 frame(16).save(D/'optical-orders-poster.jpg',quality=94);(D/'verification.json').write_text(json.dumps(verify(),indent=2));print(out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
