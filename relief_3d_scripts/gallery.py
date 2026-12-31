"""Shared engine for the Map Gallery relief and 3D editions (Progress Peter Akpan).
Relief comes only from the Copernicus GLO-30 DEM (dem_240m.tif = 30 m tiles averaged to 240 m)."""
import os; os.environ['SHAPE_RESTORE_SHX']='YES'
import numpy as np, geopandas as gpd, pandas as pd, rasterio, cv2, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle, Polygon as MP
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_bounds
from rasterio.features import rasterize
from pyproj import Transformer
from numba import njit, prange
for f in fm.findSystemFonts():
    if '/inter/' in f.lower() or 'firasans' in f.lower(): fm.fontManager.addfont(f)
plt.rcParams['font.family']='Inter'
D=os.environ.get('DATA_DIR','data')+'/'; REPO=os.environ.get('REPO_DIR','..')+'/'; OUT=os.environ.get('OUT_DIR','out')+'/'; os.makedirs(OUT,exist_ok=True)
AEA='+proj=aea +lat_1=6 +lat_2=12 +lat_0=9 +lon_0=8.5 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs'
INK,GREY,LIGHT='#1f2a33','#5a6570','#7d8790'
SEA,NEIGH='#D6E4EC','#ECE9E2'
AUTH='Map: Progress Peter Akpan · December 2026'
rgb=lambda c:np.array(to_rgb(c),'f4')
def rd(n,crs=AEA):
    g=gpd.read_file(D+n+'.shp').set_crs(4326,allow_override=True); g['geometry']=g.geometry.make_valid(); return g.to_crs(crs)
def halo(w=2.4,c='white'): return [pe.withStroke(linewidth=w,foreground=c)]

class Frame:
    """Projected map frame: extent in metres, w x h inches at 300 dpi."""
    def __init__(s,cx,cy,width,wi,hi,crs=AEA,k=1):
        s.wi,s.hi,s.crs=wi,hi,crs; s.W,s.H=int(round(wi*300*k)),int(round(hi*300*k)); s.px=width/s.W
        s.ext=(cx-width/2,cy-s.px*s.H/2,cx+width/2,cy+s.px*s.H/2); s.tr=from_bounds(*s.ext,s.W,s.H)
        s.f=Transformer.from_crs(4326,crs,always_xy=True).transform; s.inv=Transformer.from_crs(crs,4326,always_xy=True).transform
    def warp(s,path,how='bilinear',nod=None,src=None,valid=None):
        with rasterio.open(path) as r:
            a=r.read(1); 
            if valid is not None: a=np.where(valid(a),a,np.nan).astype('f4'); nod=np.nan
            o=np.full((s.H,s.W),np.nan,'f4')
            reproject(a.astype('f4'),o,src_transform=r.transform,src_crs=r.crs,dst_transform=s.tr,dst_crs=s.crs,src_nodata=nod,dst_nodata=np.nan,resampling=getattr(Resampling,how))
        return o
    def mask(s,g,val=None,touch=False):
        gs=list(g.geometry); it=[(q,1) for q in gs] if val is None else [(q,int(v)) for q,v in zip(gs,val)]
        return rasterize(it,(s.H,s.W),transform=s.tr,all_touched=touch,dtype='int32')

# ------------------------------------------------------------------ relief
def hs(E,px,sig,ex,az,alt=45):
    gy,gx=np.gradient(cv2.GaussianBlur(E,(0,0),sig)*ex/px) if sig else np.gradient(E*ex/px)
    a,b=np.radians(450-az),np.radians(alt)
    return (-gx*np.cos(a)*np.cos(b)+gy*np.sin(a)*np.cos(b)+np.sin(b))/np.sqrt(1+gx**2+gy**2)-np.sin(b)
@njit
def cast(h,step):          # shadow height carried from the north-west (azimuth 315)
    H,W=h.shape; S=np.full((H,W),-1e9,np.float32)
    for i in range(1,H):
        for j in range(1,W): S[i,j]=max(S[i-1,j-1],h[i-1,j-1])-step
    return S
def shadow(h,px,alts):
    t=np.zeros(h.shape,'f4')
    for a in alts: t+=np.clip((cast(h.astype('f4'),px*2**.5*np.tan(np.radians(a)))-h)/(px*.8),0,1)
    return t/len(alts)
def relief(E,px,z=1.,faint=False,sk=1.):
    """Broad + medium + fine shading, sun NW 315. z scales the exaggeration, sk the smoothing distance."""
    E=E.astype('f4'); c=lambda a,k:np.sign(a)*np.abs(a)**k; q=515/px*sk
    multi=lambda s,e:.5*hs(E,px,s,e,315)+.2*hs(E,px,s,e,270)+.2*hs(E,px,s,e,0)+.1*hs(E,px,s,e,225)
    big=.6*hs(E,px,9*q,55*z,315)+.4*multi(9*q,55*z); mid=.7*hs(E,px,3*q,20*z,315)+.3*multi(3*q,20*z); fine=c(hs(E,px,.7*q,9*z,315,35),.9)
    t=.50*big+.72*mid+.42*fine
    t=np.where(t<0,-.56*np.tanh(-t/.56*1.1),.17*np.tanh(t/.17*.9))
    if faint: lum=(.93+t*.42).clip(.45,1)
    else:
        sh=shadow(cv2.GaussianBlur(E,(0,0),2*q)*18*z,px,(30,35,40)); sh=cv2.GaussianBlur(sh,(0,0),1.5*q)
        lum=(.84+t-.13*sh).clip(.24,1)
    k=((.84-lum)/.6).clip(0,1)[...,None]
    return (lum[...,None]*(1-k*np.array([.02,.12,.0]))).clip(0,1)

# ------------------------------------------------------------------ page
class Page:
    def __init__(s,title,sub,font='Inter',W=14,H=9.6):
        plt.rcParams['font.family']=font; s.W,s.H=W,H
        s.fig=plt.figure(figsize=(W,H),facecolor='white'); s.fx=lambda v:v/W; s.fy=lambda v:v/H
        s.fig.add_artist(Rectangle((.012,.014),.976,.972,transform=s.fig.transFigure,fill=False,lw=1.1,ec='#33393e'))
        s.T(.42,9.06,title,fontsize=25,weight='bold',color=INK); s.T(.42,8.60,sub,fontsize=12.2,color=GREY)
        s.fig.add_artist(Line2D([.42/W,(W-.42)/W],[8.33/H]*2,color='#33393e',lw=.9))
    def T(s,x,y,t,**k): k.setdefault('va','center'); return s.fig.text(x/s.W,y/s.H,t,**k)
    def axes(s,x,y,w,h,**k): return s.fig.add_axes([x/s.W,y/s.H,w/s.W,h/s.H],**k)
    def head(s,x,y,t,**k): s.T(x,y,t,fontsize=11.2,weight='bold',color=INK,**k)
    def sw(s,x,y,c,t,patch=None,fs=9.8,w=.34,h=.2):
        if patch is not None:
            a=s.axes(x,y-h/2,w,h); a.imshow(np.clip(rgb(c)*patch,0,1),aspect='auto'); a.set_xticks([]);a.set_yticks([])
            for q in a.spines.values(): q.set(color='#8a949c',lw=.6)
        else: s.fig.add_artist(Rectangle((x/s.W,(y-h/2)/s.H),w/s.W,h/s.H,transform=s.fig.transFigure,fc=c,ec='#8a949c',lw=.6))
        s.T(x+w+.13,y,t,fontsize=fs,color='#22282d')
    def line(s,x,y,c,lw,t,fs=9.8): s.fig.add_artist(Line2D([x/s.W,(x+.4)/s.W],[y/s.H]*2,color=c,lw=lw,solid_capstyle='round')); s.T(x+.53,y,t,fontsize=fs,color='#22282d')
    def para(s,x,y,t,fs=9.6): s.T(x,y,t,fontsize=fs,color='#333c44',va='top',linespacing=1.62)
    def cred(s,x,y,t): s.T(x,y,t,fontsize=7.4,color=GREY,va='bottom',linespacing=1.6)
    def save(s,name):
        for e in ('png','pdf'): s.fig.savefig(OUT+name+'.'+e,dpi=300,facecolor='white')
        plt.close(s.fig); print('saved',name,flush=True)
def mapax(p,F,img,x,y,ticks=(2,2),interp='nearest'):
    a=p.axes(x,y,F.wi,F.hi); e=F.ext
    a.imshow((np.clip(img,0,1)*255+.5).astype('u1'),extent=(e[0],e[2],e[1],e[3]),interpolation=interp,zorder=0); a.set_xlim(e[0],e[2]); a.set_ylim(e[1],e[3]); a.set_xticks([]);a.set_yticks([])
    for q in a.spines.values(): q.set(color='#33393e',lw=.9)
    if ticks:
        xs=np.linspace(e[0],e[2],3000); ys=np.linspace(e[1],e[3],3000); t=(e[3]-e[1])*.006
        for yy,s,va in ((e[1],-1,'top'),(e[3],1,'bottom')):
            lo=F.inv(xs,np.full_like(xs,yy))[0]
            for L in np.arange(np.ceil(lo[0]/ticks[0])*ticks[0],lo[-1],ticks[0]):
                v=np.interp(L,lo,xs); a.plot([v,v],[yy,yy+s*t],c='#33393e',lw=.7,clip_on=False); a.text(v,yy+s*2.2*t,f'{L:g}°E',fontsize=7.4,color=GREY,ha='center',va=va)
        for xx,s,ha in ((e[0],-1,'right'),(e[2],1,'left')):
            la=F.inv(np.full_like(ys,xx),ys)[1]
            for L in np.arange(np.ceil(la[0]/ticks[1])*ticks[1],la[-1],ticks[1]):
                v=np.interp(L,la,ys); a.plot([xx,xx+s*t],[v,v],c='#33393e',lw=.7,clip_on=False); a.text(xx+s*2.0*t,v,f'{L:g}°N',fontsize=7.4,color=GREY,ha=ha,va='center')
        a.set_xlim(e[0],e[2]); a.set_ylim(e[1],e[3])
    return a
def north(a,fx=.955,fy=.115,h=.055):
    x0,x1=a.get_xlim();y0,y1=a.get_ylim(); X=x0+fx*(x1-x0);Y=y0+fy*(y1-y0);h=h*(y1-y0);w=h*.33
    a.add_patch(MP([[X,Y+h/2],[X-w,Y-h/2],[X,Y-h*.22]],fc=INK,ec=INK,lw=.7,zorder=20)); a.add_patch(MP([[X,Y+h/2],[X+w,Y-h/2],[X,Y-h*.22]],fc='white',ec=INK,lw=.7,zorder=20))
    a.text(X,Y+h*.62,'N',ha='center',va='bottom',fontsize=11,weight='bold',color=INK,zorder=20)
def scale(a,km,n,fx=.03,fy=.032):
    x0,x1=a.get_xlim();y0,y1=a.get_ylim(); X=x0+fx*(x1-x0);Y=y0+fy*(y1-y0);h=.008*(y1-y0);s=km*1000/n
    for i in range(n): a.add_patch(Rectangle((X+i*s,Y),s,h,fc=INK if i%2==0 else 'white',ec=INK,lw=.7,zorder=20))
    for i in range(n+1): a.text(X+i*s,Y+h*1.7,f'{km*i/n:g}',ha='center',va='bottom',fontsize=7.8,color=INK,zorder=20,path_effects=halo(2))
    a.text(X+km*1000+.01*(x1-x0),Y+h/2,'km',fontsize=7.8,va='center',color=INK,zorder=20,path_effects=halo(2))
def lab(a,F,lon,lat,t,fs=10,c='#1F4E79',st='italic',w='semibold',rot=0,h=2.6,**k):
    x,y=F.f(lon,lat); a.text(x,y,t,fontsize=fs,color=c,style=st,weight=w,rotation=rot,ha='center',va='center',linespacing=1.05,path_effects=halo(h) if h else None,zorder=15,**k)
def context_labels(a,F):
    for t,x,y,r in [('NIGER',8.6,13.72,0),('CHAD',14.55,12.95,90),('CAMEROON',13.35,6.6,0),('BENIN',2.72,9.6,90)]: lab(a,F,x,y,t,9.5,c='#8a857a',st='normal',w='medium',rot=r,h=0)
    lab(a,F,3.9,5.35,'Gulf of Guinea',10.5,c='#5b8aa8',w='medium',h=0); lab(a,F,3.55,6.13,'Bight of Benin',8.6,c='#5b8aa8',w='medium',h=0)
def compose(F,fill,shade,ng,nb,faint_out=.25,drop=True,top=None):
    """fill x shade inside Nigeria, pale neighbours and sea outside, soft drop shadow so the country lifts off the page."""
    m=F.mask(ng)>0; n=F.mask(nb)>0
    out=np.where(n[...,None],rgb(NEIGH),rgb(SEA)); out=np.where((n&~m)[...,None],out*(1-faint_out*(1-shade/.9)).clip(.6,1.03),out)
    if drop:
        k=max(4,int(F.H*.004)); s=np.zeros_like(m,'f4'); s[k:,k:]=m[:-k,:-k]; out=out*(1-.42*cv2.GaussianBlur(s,(0,0),k)[...,None])
    a=cv2.GaussianBlur(m.astype('f4'),(0,0),.7)[...,None]
    body=fill*shade
    if top is not None: body=np.where(top[0][...,None],top[1]*(.35+.65*(shade/.84).clip(0,1.05)) if len(top)>2 else top[1],body)
    return out*(1-a)+body.clip(0,1)*a,m
ng=rd('ng'); nb=rd('nb')
def national(k=1):
    x0,y0,x1,y1=ng.total_bounds; return Frame((x0+x1)/2,(y0+y1)/2,(x1-x0)*1.07,9.15,7.28,k=k)
def _patch():   # quiet textured swatch at the map's average brightness
    y,x=np.mgrid[0:60,0:110]; return np.repeat((.86+.07*np.sin((x+y)/13)*np.cos((x-y)/19))[...,None],3,2)
PATCH=lambda s,F:_patch()
