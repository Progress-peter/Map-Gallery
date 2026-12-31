"""Oblique 3D scene: prisms on a flat ground, camera 40 deg from vertical looking north, low sun from the NW with real cast shadows."""
from gallery import *
TILT=np.radians(40); C,Sn=np.cos(TILT),np.sin(TILT)
@njit(parallel=True)
def project(h,top,wall,H2,off,g,C,S):
    H,W=h.shape; out=np.full((H2,W,3),-1.,np.float32)
    for j in prange(W):
        mx=0                                   # next empty screen row, counted from the bottom
        prev=0.
        for i in range(H-1,-1,-1):
            y=(H-1-i); z=h[i,j]/g
            if z>prev+1e-6:                     # wall facing the camera
                a=y*C+prev*S+off; b=y*C+z*S+off
                for r in range(max(mx,int(np.floor(a))),min(H2,int(np.floor(b))+1)):
                    f=min(1.,max(0.,(r-(y*C+off))/max(1.,z*S)))*.16+.84
                    for c in range(3): out[H2-1-r,j,c]=wall[i,j,c]*f
                    mx=r+1
            b=(y+1)*C+z*S+off
            for r in range(mx,min(H2,int(np.floor(b))+1)):
                for c in range(3): out[H2-1-r,j,c]=top[i,j,c]
                mx=r+1
            prev=z
    return out
class Scene:
    """Ground frame F is drawn at k x 300 dpi, then reduced for smooth edges."""
    def __init__(s,cx,cy,width,wi,hi,crs=AEA,k=1.5,shift=0.):
        s.wi,s.hi,s.k=wi,hi,k; s.W=int(wi*300*k); s.g=width/s.W; s.H2=int(hi*300*k); depth=s.H2/C*1.16      # extra ground behind the scene
        s.F=Frame.__new__(Frame); F=s.F; F.crs=crs; F.W,F.H=s.W,int(depth); F.px=s.g; F.wi,F.hi=wi,hi
        s.y0=cy-s.H2*s.g/C/2+shift; F.ext=(cx-width/2,s.y0,cx+width/2,s.y0+F.H*s.g); F.tr=from_bounds(*F.ext,F.W,F.H)
        F.f=Transformer.from_crs(4326,crs,always_xy=True).transform; F.inv=Transformer.from_crs(crs,4326,always_xy=True).transform
    def to_page(s,x,y,z=0): return x,((y-s.y0)*C+z*Sn)          # metres on the drawing plane
    def render(s,h,col,ids,hexc=None):
        g=s.g; h=h.astype('f4')
        sh=np.zeros(h.shape,'f4')
        for a in np.linspace(33,40,14): sh+=np.clip((cast(h,g*2**.5*np.tan(np.radians(a)))-h)/(g*2),0,1)/14
        sh=cv2.GaussianBlur(sh,(0,0),1.5*s.k)
        top=col*(1-.40*sh)[...,None]
        # edges: bright on the lit side, darker on the shaded side
        e=np.zeros(h.shape,'f4'); n=2
        lit=np.zeros_like(e,bool); lit[n:,n:]=(ids[n:,n:]!=ids[:-n,:-n])&(h[n:,n:]>h[:-n,:-n]); drk=np.zeros_like(lit); drk[:-n,:-n]=(ids[:-n,:-n]!=ids[n:,n:])&(h[:-n,:-n]>0)
        top[lit]+=.20*(1-top[lit]); top[drk&~lit]*=.83; del e,lit,drk,sh
        b=cv2.GaussianBlur(h,(0,0),3.*s.k); nx=-cv2.Sobel(b,cv2.CV_32F,1,0); ny=cv2.Sobel(b,cv2.CV_32F,0,1)*-1      # outward horizontal normal (x east, y down)
        if hexc is not None: nx=hexc
        else:
            m=np.sqrt(nx**2+ny**2)+1e-6; nx=nx/m
        br=(.60-.20*np.clip(nx,-1,1)).astype('f4')                         # west-facing sides lighter, east-facing darker
        wall=(col*br[...,None]).astype('f4')
        o=project(h,top.astype('f4'),wall,s.H2,0.,g,C,Sn); o[o<0]=1; np.clip(o,0,1,out=o); return cv2.resize(o,(int(s.wi*300),int(s.hi*300)),interpolation=cv2.INTER_AREA)
    def spots(s,h,ids,n):
        """Best label position on the visible part of each prism top (drawing-plane metres)."""
        t=np.repeat(ids[...,None].astype('f4'),3,2); o=project(h.astype('f4'),t,np.full_like(t,-5.),s.H2,0.,s.g,C,Sn)[...,0]; v=np.where(o>.5,np.round(o),0).astype('i4'); r={}
        for i in range(1,n+1):
            m=v==i
            if m.sum()<30: continue
            ys,xs=np.where(m); y0,x0=ys.min(),xs.min(); q=np.pad(m[y0:ys.max()+1,x0:xs.max()+1].astype('u1'),1); q=q[::1]
            d=cv2.distanceTransform(q,cv2.DIST_L2,5); yy,xx=np.unravel_index(d.argmax(),d.shape); r[i]=(s.F.ext[0]+(x0+xx-1+.5)*s.g,(s.H2-(y0+yy-1)-.5)*s.g,d.max()*s.g)
        return r
    def axes(s,p,img,x,y):
        a=p.axes(x,y,s.wi,s.hi); w=s.W*s.g; a.imshow((img*255+.5).astype('u1'),extent=(s.F.ext[0],s.F.ext[2],0,s.H2*s.g),zorder=0); a.set_xlim(s.F.ext[0],s.F.ext[2]); a.set_ylim(0,s.H2*s.g); a.set_xticks([]);a.set_yticks([])
        for q in a.spines.values(): q.set(color='#33393e',lw=.9)
        return a
    def text(s,a,x,y,z,t,fs=8,c=INK,w='semibold',h=2.4,dy=0,**k): X,Y=s.to_page(x,y,z); a.text(X,Y+dy,t,fontsize=fs,color=c,weight=w,ha='center',va=k.pop('va','center'),linespacing=1.05,path_effects=halo(h) if h else None,zorder=15,**k)
def hexgrid(F,area_km2,poly):
    """Flat-top hexagons of the given area; keep whole hexagons whose centre is inside poly. Returns id raster, centres, and wall-normal x."""
    from shapely import contains_xy
    a=np.sqrt(area_km2*1e6*2/(3*3**.5)); x0,y0,x1,y1=poly.bounds; ox,oy=x0,y0
    ids=np.zeros((F.H,F.W),'i4'); nx=np.zeros((F.H,F.W),'f4'); X=F.ext[0]+(np.arange(F.W)+.5)*F.px-ox; seen={}; CX,CY=[],[]
    for i0 in range(0,F.H,256):
        i1=min(F.H,i0+256); Y=(F.ext[3]-(np.arange(i0,i1)+.5)*F.px-oy)[:,None]; q=np.broadcast_to(2/3*X/a,(i1-i0,F.W)); r=(-X/3+3**.5/3*Y)/a; z=-q-r
        rq,rr,rz=np.round(q),np.round(r),np.round(z); dq,dr,dz=abs(rq-q),abs(rr-r),abs(rz-z); c1=(dq>dr)&(dq>dz); c2=~c1&(dr>dz); rq=np.where(c1,-rr-rz,rq); rr=np.where(c2,-rq-rz,rr)
        dx=(X-a*1.5*rq)/a; nx[i0:i1]=np.where(dx<-.5,-.866,np.where(dx>.5,.866,0)); key=((rq+5000)*10000+(rr+5000)).astype('i8'); u,inv=np.unique(key,return_inverse=True); n=np.zeros(len(u),'i4')
        for k,v in enumerate(u.tolist()):
            if v not in seen:
                Q,R=v//10000-5000,v%10000-5000; cx,cy=a*1.5*Q+ox,a*3**.5*(R+Q/2)+oy
                if contains_xy(poly,cx,cy): CX.append(cx);CY.append(cy);seen[v]=len(CX)
                else: seen[v]=0
            n[k]=seen[v]
        ids[i0:i1]=n[inv.reshape(key.shape)]
    return ids,np.array(CX),np.array(CY),nx,a
def zonal(ids,v,n,ok):
    m=ok&(ids>0)&np.isfinite(v); s=np.bincount(ids[m],v[m].astype('f8'),n+1); c=np.bincount(ids[m],minlength=n+1); return np.where(c>0,s/np.maximum(c,1),np.nan)[1:]
def height_key(p,sc,x,y,title,vals,labels,zmax,vmax,color,note):
    """Prisms drawn at the same scale as the map, so the reader can match heights."""
    p.head(x,y,title); inch=sc.wi/(sc.W*sc.g); base=y-.42-zmax*Sn*inch; w=.34
    for i,(v,l) in enumerate(zip(vals,labels)):
        X=x+.05+i*.78; z=v/vmax*zmax*Sn*inch; c=rgb(color(v)); d=w*.36*C
        P=lambda pts,cc:p.fig.add_artist(MP([(a/14,b/9.6) for a,b in pts],transform=p.fig.transFigure,fc=np.clip(cc,0,1),ec='none',lw=0))
        P([(X,base),(X+w/2,base-d/2),(X+w/2,base-d/2+z),(X,base+z)],c*.75); P([(X+w/2,base-d/2),(X+w,base),(X+w,base+z),(X+w/2,base-d/2+z)],c*.45); P([(X,base+z),(X+w/2,base-d/2+z),(X+w,base+z),(X+w/2,base+d/2+z)],c*1.03)
        p.T(X+w/2,base-d/2-.14,l,fontsize=8.6,color='#22282d',ha='center')
    p.para(x,base-d/2-.33,note,9.2); return base-d/2-.33-.24*(note.count('\n')+1)
