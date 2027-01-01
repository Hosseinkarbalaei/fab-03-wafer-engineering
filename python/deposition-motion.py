"""Original silent, source-grounded conceptual thin-film motion graphics.
Sources: ASM ALD and Lam Deposition Essentials / Applied Materials PVD,CVD.
No copied vendor footage, exact process settings, or real industrial geometry.
Python/Pillow RAQM + NumPy + FFmpeg. 1280x720 VP9, 24 fps.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,subprocess,numpy as np,sys
R=Path(__file__).resolve().parents[1];A=R/'assets';W,H,FPS=1280,720,24
C={'ink':'#173954','muted':'#4d687e','paper':'#fcfdff','line':'#bfd0de','blue':'#2669ae','teal':'#167d80','violet':'#6d489e','gold':'#a86a24','warm':'#d88c51','amber':'#f1c276','mint':'#c9e8e3','pale':'#e5ecf9','steel':'#8baec8','dark':'#31536b','white':'#fff','coral':'#a94937'}
fontp=A/'fonts/Vazirmatn.ttf';fonte=A/'fonts/BarlowCondensed-Bold.ttf'
fonts={}
def F(sz,fa=True,w=600):
 k=sz,fa,w
 if k not in fonts:
  f=ImageFont.truetype(str(fontp if fa else fonte),sz)
  if fa:
   try:f.set_variation_by_axes([w])
   except:pass
  fonts[k]=f
 return fonts[k]
def text(d,xy,s,size=26,fill=None,anchor='ra',fa=True,w=600):
 d.text(xy,s,font=F(size,fa,w),fill=fill or C['ink'],anchor=anchor,direction='rtl' if fa else 'ltr',language='fa' if fa else 'en')
def rr(d,b,r=13,fill='#fff',stroke=None,w=2):d.rounded_rectangle(tuple(round(x)for x in b),r,fill=fill,outline=stroke,width=w)
def line(d,a,b,c=None,w=3):d.line([tuple(a),tuple(b)],fill=c or C['ink'],width=w)
def poly(d,p,c,stroke=None,w=2):
 d.polygon(p,fill=c)
 if stroke:d.line(p+[p[0]],fill=stroke,width=w,joint='curve')
def ell(d,b,c,stroke=None,w=2):d.ellipse(tuple(round(x)for x in b),fill=c,outline=stroke,width=w)
def dot(d,x,y,r,c,stroke=None):ell(d,(x-r,y-r,x+r,y+r),c,stroke)
def arrow(d,a,b,c=C['blue'],w=4):
 line(d,a,b,c,w);v=math.atan2(b[1]-a[1],b[0]-a[0]);poly(d,[b,(b[0]-13*math.cos(v-.5),b[1]-13*math.sin(v-.5)),(b[0]-13*math.cos(v+.5),b[1]-13*math.sin(v+.5))],c)
def lerp(a,b,t):return a+(b-a)*t
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
# Original softly graded technical background. 
Y,X=np.mgrid[0:H,0:W];r=np.clip(np.hypot((X-1000)/1100,(Y-180)/800),0,1)
bg=np.empty((H,W,3),np.uint8)
for i,(a,b) in enumerate(zip((250,253,255),(228,236,249))):bg[:,:,i]=a+(b-a)*r
BASE=Image.fromarray(bg)
d=ImageDraw.Draw(BASE)
for xx in range(0,W,48):line(d,(xx,128),(xx,625),'#e8edf5',1)
for yy in range(128,625,48):line(d,(0,yy),(W,yy),'#e8edf5',1)
# All model geometry and particle count are illustrative.
STAGES=[
('تبخیر فیزیکی','THERMAL EVAPORATION',['انرژی، بخشی از مادهٔ منبع را به بخار تبدیل می‌کند.','انتقال غالباً جهت‌دار؛ چگالش روی سطح سردتر.'],'شار، هندسه و شرایط واقعی تابع ابزار است.',C['blue']),
('کندُوپاش','SPUTTERING',['یون‌های پلاسما به هدف تکانه می‌دهند.','اتم‌های جداشده از هدف روی ویفر می‌نشینند.'],'مسیرهای ذره نمادین؛ نه انرژی یا نرخ واقعی.',C['teal']),
('واکنش شیمیایی سطح','CHEMICAL VAPOR DEPOSITION',['پیش‌مادهٔ گازی به سطح می‌رسد و واکنش رخ می‌دهد.','محصول جانبی از محفظه خارج می‌شود.'],'مدل شماتیک؛ بدون ماده یا دستور فرایند.',C['violet']),
('رشد خودمحدودشونده','ATOMIC LAYER DEPOSITION',['سطح با دو واکنش مجزا و پالایش بین آن‌ها پوشش می‌گیرد.','در حالت ایده‌آل هر واکنش با اشغال جایگاه‌ها اشباع می‌شود.'],'هم‌زمانی گونه‌ها یا رشد یک لایه کامل در هر چرخه تضمین نیست.',C['gold']),
('هندسه و پوشش پله','STEP COVERAGE',['پوشش کف، دیواره و سطح بالا ممکن است متفاوت باشد.','رشد هم‌شکل، ضرورتاً پرشدن بدون حفره نیست.'],'سه مقطع مفهومی‌اند؛ درصدها آزمایشگاهی نیستند.',C['teal']),
('انتخاب روش و کنترل فیلم','FILM ENGINEERING',['خواص فیلم، شکل ساختار و بودجه حرارتی تعیین‌کننده‌اند.','متروژی ضخامت و کیفیت، حلقه بازخورد فرایند است.'],'هیچ روش واحدی برای تمام ساختارها بهترین نیست.',C['blue'])]
ALD=[
('ورود پیش‌مادهٔ A','A · EXPOSURE',['مولکول A به جایگاه‌های واکنش‌پذیر سطح نزدیک می‌شود.','اشباع سطح در مدل ایده‌آل، مستقل از ورود بیشتر A است.'],'نقاط سبز جایگاه‌های فعال؛ شمارش صرفاً نمادین.',C['blue']),
('پالایش اول','PURGE A',['گونه‌های واکنش‌نداده و محصولات جانبی دور می‌شوند.','گونه‌های متصل به سطح باقی می‌مانند.'],'پالایش کافی وابسته به ماده و هندسه واقعی است.',C['teal']),
('ورود پیش‌مادهٔ B','B · EXPOSURE',['واکنش B با گروه‌های سطحی، ترکیب لایه را کامل می‌کند.','واکنش دوم نیز در مدل ایده‌آل خودمحدودشونده است.'],'هندسه و رنگ نماد کنترل سطح، نه ترکیب واقعی.',C['violet']),
('پالایش دوم و تکرار','PURGE B · CYCLE',['محصولات جانبی و B اضافی خارج می‌شوند.','چرخه تکرار می‌شود؛ ضخامت به رشد مؤثر هر چرخه وابسته است.'],'گام‌ها مفهومی؛ نه زمان و دبی دستگاه.',C['gold']),
('منحنی اشباعِ مفهومی','SATURATION MODEL',['در مدل ساده، با افزایش مواجهه، پوشش جایگاه‌های سطح به اشباع نزدیک می‌شود.','این منحنی دادهٔ واقعیِ هیچ ماده یا فرایند مشخصی نیست.'],'E پارامتر بی‌بُعد فرضی است؛ GPC واقعی می‌تواند متفاوت باشد.',C['blue'])]
D1=[6,7,7,7,7,6];D2=[5,5,5,5,7]
def wrap(d,s,sz,width):
 words=s.split();out=[];ln=''
 for word in words:
  t=(ln+' '+word).strip()
  if d.textlength(t,font=F(sz),direction='rtl',language='fa')>width and ln:out.append(ln);ln=word
  else:ln=t
 if ln:out.append(ln)
 return out
def base(stages,i,p,t,durs,series):
 im=BASE.copy();d=ImageDraw.Draw(im);title,en,bul,bottom,accent=stages[i]
 rr(d,(28,20,1252,117),18,'#fff',C['line'])
 rr(d,(45,36,139,100),10,accent);text(d,(92,68),f'{i+1:02}',35,'white','mm',False)
 text(d,(1222,28),title,38,C['ink'],w=780);text(d,(1220,88),en,24,accent,'ra',False)
 rr(d,(28,132,846,625),17,'#f9fcff',C['line']);rr(d,(860,132,1252,625),17,'#fff',C['line'])
 text(d,(1222,153),'منطق مهندسی',24,accent,w=780)
 yy=208
 for b in bul:
  rr(d,(1227,yy-1,1238,yy+64),5,accent)
  for ln in wrap(d,b,23,325):text(d,(1210,yy),ln,23,C['ink']);yy+=34
  yy+=27
 rr(d,(882,500,1234,609),11,'#edf3fb','#c0d0e1')
 y=516
 for ln in wrap(d,bottom,18,320):text(d,(1218,y),ln,18,C['muted']);y+=26
 n=len(durs);width=1214/n
 for j,dur in enumerate(durs):
  xx=32+j*width;rr(d,(xx,646,xx+width-8,655),4,'#d1dce8')
  if j<i:rr(d,(xx,646,xx+width-8,655),4,stages[j][-1])
  elif j==i and p>0:rr(d,(xx,646,xx+max(2,(width-8)*p),655),4,accent)
  text(d,(xx+8,669),str(j+1),18,accent,'la',False)
 text(d,(32,701),f'{t:04.1f} / {sum(durs):.0f}s',17,C['muted'],'ls',False)
 text(d,(1248,700),f'FAB ATLAS 03 • {series} • ORIGINAL EDUCATIONAL MOTION',17,C['muted'],'rs',False)
 return im,d
def label(d,x,y,s,c=C['blue'],width=140):
 rr(d,(x-width/2,y-15,x+width/2,y+15),7,'#fff',c,2);text(d,(x,y),s,17,c,'mm')
def chamber(d,kind):
 rr(d,(95,190,780,580),33,'#edf4f8','#849fb5',3)
 # cutaway chamber walls & instrument flange
 rr(d,(95,190,780,213),10,'#809eb4','#57758e')
 rr(d,(95,562,780,581),8,'#91adc2','#57758e')
 # lower pedestal & wafer
 rr(d,(305,518,572,559),7,C['dark']);ell(d,(210,472,670,547),'#7da4ca','#466987',3);ell(d,(214,471,666,530),'#aecde4','#507c9b',2)
 for x in range(290,600,48):line(d,(x,489),(x+17,509),'#7da8c5',1)
 return 440
def particle(d,x,y,c,r=6):dot(d,x,y,r,c,'#fff')
def evaporation(d,p,t):
 # Typical upward thermal evaporation schematic: source crucible below, wafer holder above.
 rr(d,(95,190,780,580),33,'#edf4f8','#849fb5',3)
 rr(d,(95,190,780,213),10,'#809eb4','#57758e');rr(d,(95,562,780,581),8,'#91adc2','#57758e')
 rr(d,(310,215,568,242),7,C['dark']);ell(d,(210,230,670,299),'#7da4ca','#466987',3);ell(d,(214,239,666,296),'#b4d0e5','#507c9b',2)
 # Condensation on the underside of the wafer; heated crucible and glowing source.
 poly(d,[(340,478),(548,478),(514,535),(374,535)],'#567a92','#36566b',3)
 ell(d,(340,467,548,493),'#e5a665','#a66928',2);rr(d,(363,521,525,542),7,C['dark'])
 for j in range(9):line(d,(371+j*17,532),(383+j*17,531),C['warm'],3)
 label(d,439,556,'منبع گرم',C['gold'],135);label(d,437,221,'ویفر',C['blue'],83)
 for j in range(38):
  x0=367+(j%9)*17;f=(p*2.4+j*.079)%1;x=lerp(x0,lerp(240,655,(j*71%100)/100),f);y=lerp(476,289,f)
  particle(d,x,y,C['gold'],5)
 for j in range(int(p*34)):
  x=251+j*11.1;line(d,(x,289),(x+7,291),C['gold'],3)
 label(d,682,374,'شار بخار',C['gold'],120);arrow(d,(623,411),(592,343),C['gold'])
def sputter(d,p,t):
 chamber(d,'sputter');rr(d,(247,234,632,269),9,C['dark']);rr(d,(270,243,610,264),5,C['warm'])
 label(d,441,219,'هدف جامد',C['teal'],125);label(d,439,548,'ویفر',C['blue'],85)
 # ascending plasma ions and descending ejected material
 for j in range(23):
  f=(p*2.3+j*.09)%1;x=288+(j*53%306)+10*math.sin(j+f*5);y=lerp(385,265,f);particle(d,x,y,C['blue'],6)
 for j in range(29):
  f=(p*2.1+j*.073)%1;x=lerp(295+(j*67%290),235+(j*79%410),f);y=lerp(270,492,f);particle(d,x,y,C['gold'],5)
 label(d,687,315,'یون به هدف',C['blue'],140);label(d,679,425,'اتم هدف',C['gold'],120)
 arrow(d,(632,378),(615,303),C['blue']);arrow(d,(620,335),(649,393),C['gold'])
def cvd(d,p,t):
 chamber(d,'cvd');rr(d,(190,235,690,259),7,'#7798b4');label(d,440,222,'ورود پیش‌ماده',C['violet'],155)
 for i in range(10):dot(d,218+i*49,258,5,C['dark'])
 for j in range(42):
  f=(p*1.7+j*.061)%1;x=224+(j*89%430)+15*math.sin(6*f+j);y=lerp(265,493,f);particle(d,x,y,C['violet'],6)
  if j%3==0:line(d,(x-4,y+2),(x+4,y-4),C['gold'],2)
 for j in range(int(44*p)):line(d,(230+j*9.4,494),(237+j*9.4,497),C['teal'],5)
 for j in range(16):
  f=(p*2+j*.10)%1;x=lerp(480+(j*37%160),774,f);y=lerp(478-(j*19%30),371+(j%3)*22,f);particle(d,x,y,C['warm'],4)
 label(d,672,380,'محصول جانبی',C['gold'],154);arrow(d,(685,429),(760,400),C['gold'])
 label(d,435,548,'رشد سطحی',C['teal'],125)
def trench(d,x,y,w=220,h=170,kind=0,growth=1):
 # cross-section; arrows/film are qualitative.
 # U trench inner cavity; top caps separate from sidewalls and bottom.
 l=x+w*.25;r=x+w*.75;floor=y+h*.76;top=y+h*.22
 poly(d,[(x,top),(l,top),(l,floor),(r,floor),(r,top),(x+w,top),(x+w,y+h),(x,y+h)],'#a9c2db','#496f91',2)
 thick=max(1,12*growth)
 if kind==0:
  line(d,(x,top-thick*.5),(l,top-thick*.5),C['gold'],round(thick));line(d,(r,top-thick*.5),(x+w,top-thick*.5),C['gold'],round(thick));line(d,(l+6,floor-3),(r-6,floor-3),C['gold'],max(1,int(thick*.32)))
 elif kind==1:
  line(d,(x,top-thick*.5),(l,top-thick*.5),C['violet'],round(thick));line(d,(r,top-thick*.5),(x+w,top-thick*.5),C['violet'],round(thick))
  line(d,(l+3,top),(l+3,floor),C['violet'],max(1,int(thick*.65)));line(d,(r-3,top),(r-3,floor),C['violet'],max(1,int(thick*.65)));line(d,(l+3,floor-3),(r-3,floor-3),C['violet'],max(1,int(thick*.55)))
 else:
  path=[(x,top-thick*.5),(l+thick*.35,top-thick*.5),(l+thick*.35,floor-thick*.35),(r-thick*.35,floor-thick*.35),(r-thick*.35,top-thick*.5),(x+w,top-thick*.5)]
  d.line(path,fill=C['teal'],width=round(thick),joint='curve')
def ald_surface(d,p,t,stage):
 rr(d,(92,190,780,570),22,'#edf3f9','#91adc3',3)
 # an explicitly planar unit patch, not atomic scale CAD.
 rr(d,(141,465,732,521),8,'#8baec8','#476c8d',2)
 sites=[176+44*j for j in range(13)]
 for x in sites:dot(d,x,450,10,C['teal'],'#fff')
 if stage in (0,1):
  n=min(len(sites),int((len(sites)+1)*ease(p))) if stage==0 else len(sites)
  for x in sites[:n]:line(d,(x,439),(x,414),C['ink'],3);dot(d,x,405,12,C['violet'],'#fff')
  for j in range(22):
   f=(p*1.7+j*.097)%1;x=sites[j%len(sites)]+(j%3-1)*8
   if stage==0:yy=lerp(226,409,f)
   else: yy=lerp(372,210,f);x=lerp(x,770,f)
   if stage==0 or j<22*(1-p):particle(d,x,yy,C['violet'],7)
 elif stage in (2,3):
  n=min(len(sites),int((len(sites)+1)*ease(p))) if stage==2 else len(sites)
  for j,x in enumerate(sites):
   line(d,(x,440),(x,412),C['dark'],3);dot(d,x,403,12,C['teal'] if j<n else C['violet'],'#fff')
   if j<n:line(d,(x,391),(x,373),C['dark'],3);dot(d,x,367,8,C['gold'],'#fff')
  for j in range(23):
   f=(p*1.8+j*.09)%1;x=sites[j%len(sites)]
   if stage==2:yy=lerp(229,371,f)
   else:yy=lerp(360,208,f);x=lerp(x,770,f)
   if stage==2 or j<23*(1-p):particle(d,x,yy,C['gold'],7)
 label(d,440,538,'سطح و جایگاه‌های واکنش‌پذیر',C['teal'],270)
 label(d,440,211,['ورود A','پالایش A','ورود B','پالایش B'][stage],C['blue'],145)
def compare(d,p,t):
 for i,k in enumerate([0,1,2]):
  x=54+i*261;rr(d,(x,188,x+247,570),13,'#fff','#c0d1df')
  text(d,(x+123,214),['PVD','CVD','ALD'][i],33,[C['gold'],C['violet'],C['teal']][i],'mm',False)
  for j in range(8):
   f=(p*1.7+j*.14)%1;xx=x+35+(j*27)%175;arrow(d,(xx,265),(xx+3,316),[C['gold'],C['violet'],C['teal']][i],2)
  trench(d,x+17,320,213,202,k,ease(p))
  text(d,(x+123,548),['جهت‌دارِ معمول','واکنش و انتقال','سطح‌محدودِ ایده‌آل'][i],17,C['ink'],'mm')
def select(d,p,t):
 q=[('هندسه','GEOMETRY',C['blue']),('مواد','MATERIAL',C['teal']),('تنش و کیفیت','FILM QUALITY',C['violet']),('متروژی','MEASUREMENT',C['gold'])]
 for i,(s,e,c) in enumerate(q):
  x=64+(i%2)*389;y=189+(i//2)*203
  rr(d,(x,y,x+360,y+179),15,'#fff',c,2)
  text(d,(x+180,y+35),s,28,c,'mm');text(d,(x+180,y+65),e,17,c,'mm',False)
  if i==0:trench(d,x+102,y+70,155,92,2,.8)
  elif i==1:
   for j in range(12):dot(d,x+114+(j%6)*28,y+105+(j//6)*30,10,[C['blue'],C['teal'],C['gold']][j%3])
  elif i==2:
   line(d,(x+72,y+137),(x+286,y+137),C['steel'],8)
   pts=[(x+72+j*2.4,y+122-24*math.sin(j/90*math.pi)*ease(p))for j in range(91)]
   d.line(pts,fill=C['violet'],width=6)
  else:
   for j in range(5):rr(d,(x+91+j*36,y+138-j*10,x+112+j*36,y+153),3,C['teal'])
 text(d,(437,600),'انتخاب روش = نیاز فیلم + هندسه + اعتبارسنجی',26,C['ink'],'mm')
def aldc(d,p,t):
 # 4-cycle schematic; during film comparison show each distinct phase, not exact durations.
 u=min(3,int(p*4));q=(p*4)%1;ald_surface(d,q,t,u)
def saturation(d,p,t):
 rr(d,(64,177,814,579),16,'#fff','#c4d5e0')
 x0,y0=122,520;ww,hh=625,280
 for j in range(6):
  x=x0+j*ww/5;line(d,(x,y0),(x,y0-hh),'#e1ebf2',1);text(d,(x,y0+18),str(j),17,C['muted'],'ma',False)
 for j in range(5):
  y=y0-j*hh/4;line(d,(x0,y),(x0+ww,y),'#e1ebf2',1);text(d,(x0-10,y),f'{j/4:.2f}',17,C['muted'],'rm',False)
 line(d,(x0,y0),(x0+ww,y0),C['ink'],3);line(d,(x0,y0),(x0,y0-hh),C['ink'],3)
 text(d,(438,198),'Coverage = 1 - exp(-E)',30,C['ink'],'mm',False)
 P=5*ease(p);points=[(x0+ww*(e/5),y0-hh*(1-math.exp(-e))) for e in np.linspace(0,P,140)]
 if len(points)>1:d.line(points,fill=C['teal'],width=5)
 x,y=points[-1];dot(d,x,y,8,C['gold'],'#fff');text(d,(x+13,y+15),f'Coverage={1-math.exp(-P):.2f}',20,C['gold'],'la',False)
 text(d,(440,568),'Normalized exposure E · synthetic',21,C['muted'],'mm',False)
def render(stages,durs,kind,t):
 t=min(t,sum(durs)-1e-6);q=t;i=0
 while i<len(durs)-1 and q>=durs[i]:q-=durs[i];i+=1
 p=q/durs[i];im,d=base(stages,i,p,t,durs,kind)
 if kind=='DEPOSITION':
  [evaporation,sputter,cvd,aldc,compare,select][i](d,p,t)
 else:
  if i<4:ald_surface(d,p,t,i)
  else:saturation(d,p,t)
 return im
def main():
 preview='--preview' in sys.argv
 for name,stages,durs,kind in [('deposition-process',STAGES,D1,'DEPOSITION'),('ald-cycle',ALD,D2,'ATOMIC LAYER GROWTH')]:
  if '--ald-only' in sys.argv and name!='ald-cycle':continue
  out=A/(name+'.webm');poster=A/(name+'-poster.jpg');render(stages,durs,kind,durs[0]*.65).save(poster,quality=94)
  if preview:
   q=0
   for i,dur in enumerate(durs):render(stages,durs,kind,q+dur*.62).save(R/'python'/(name+'-preview-'+str(i+1)+'.jpg'),quality=90);q+=dur
   continue
  pr=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libvpx-vp9','-pix_fmt','yuv420p','-crf','26','-b:v','0','-deadline','good','-cpu-used','5','-row-mt','1',str(out)],stdin=subprocess.PIPE)
  for j in range(sum(durs)*FPS):
   pr.stdin.write(render(stages,durs,kind,j/FPS).tobytes())
   if j%144==0:print(name,j,flush=True)
  pr.stdin.close()
  if pr.wait():raise RuntimeError('encode failed')
  print('complete',name,out.stat().st_size,flush=True)
if __name__=='__main__':main()
