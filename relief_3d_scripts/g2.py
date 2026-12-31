from gallery import *
F=national(); E=np.nan_to_num(F.warp('dem_240m.tif','average')); S=relief(E,F.px); np.save('shade_nat.npy',S.astype('f4')); np.save('dem_nat.npy',E); print('px m',F.px,'DEM',E.min(),E.max())
riv=rd('rivers'); l3=rd('l3'); l5=rd('l5'); ngg=ng.geometry.union_all()
riv=riv.clip(ng); L3=l3.clip(ng); L5=l5.clip(ng); L5=L5[L5.geom_type.isin(['Polygon','MultiPolygon'])].reset_index(drop=True); print('sub-basins inside Nigeria',len(L5))
COL={"Niger Basin":'#FFE9A6',"Lake Chad Basin":'#B2F0D9',"South-West Coastal Basins":'#FFBEA3',"South-East Coastal Basins":'#D2F09C',"Cross River Basin":'#E0CEFA'}
REF={"Niger Basin":(8.0,10.5),"Lake Chad Basin":(11.6,12.3),"South-West Coastal Basins":(4.2,7.1),"South-East Coastal Basins":(6.9,5.1),"Cross River Basin":(8.4,6.0)}
from shapely.geometry import Point
nm={}
for n,p in REF.items():
    P=Point(*F.f(*p)); nm[int(l3.distance(P).idxmin())]=n
print(nm); assert len(nm)==5
def full(ids):   # carry each class to the coast/border so no gaps show at the edge
    z=(ids==0).astype('u1'); _,l=cv2.distanceTransformWithLabels(z,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t=np.zeros(l.max()+1,int); t[l[ids>0]]=ids[ids>0]; return t[l]
f3=full(F.mask(l3,l3.index+1)); fill2=np.zeros((F.H,F.W,3))
for i,n in nm.items(): fill2[f3==i+1]=rgb(COL[n])
TINT=['#FFE3A8','#CDEBB8','#E2D2F8','#FFC9B8','#BDE6F0','#F3EE9E','#E8CDB0','#C9D6FA']
g=L5.geometry; adj={i:[j for j in g.sindex.query(g[i].buffer(1500)) if j!=i and g[i].buffer(1500).intersects(g[j])] for i in range(len(g))}
col={}; use=[0]*8
for i in sorted(adj,key=lambda k:-len(adj[k])):
    fr=[c for c in range(8) if c not in {col.get(j) for j in adj[i]}]; col[i]=min(fr,key=lambda c:use[c]); use[col[i]]+=1
f5=full(F.mask(L5,L5.index+1)); fill3=np.zeros((F.H,F.W,3))
for i in col: fill3[f5==i+1]=rgb(TINT[col[i]])
HYP=["5f9e6e","8fbf7a","c8dc8f","efe3a1","e7c27f","cf9a62","a8714a","8b6f5c","cfc6bd","ffffff"]
r=np.array([rgb('#'+h) for h in HYP]); CM=LinearSegmentedColormap.from_list('h',r+(1-r)*.16)
fill4=CM(np.clip(E/2000,0,1))[...,:3]
B='#4A2C12'
def L(a,*s):
    if 'big' in s: lab(a,F,4.27,10.55,'Niger',15,rot=-72); lab(a,F,8.75,8.27,'Benue',15,rot=7)
    if 'small' in s: lab(a,F,5.25,13.3,'Sokoto–Rima',10); lab(a,F,12.3,13.12,'Komadugu-Yobe',10); lab(a,F,11.34,10.5,'Gongola',10,rot=-80)
    if 'hi' in s: lab(a,F,8.98,9.62,'JOS\nPLATEAU',10.5,c=B,st='normal',w='bold'); lab(a,F,11.35,6.92,'MAMBILLA\nPLATEAU',9,c=B,st='normal',w='bold')
    if 'south' in s: lab(a,F,3.15,7.72,'Ogun',10,rot=-85); lab(a,F,9.05,5.72,'Cross River',10); 
    if 'delta' in s: lab(a,F,6.0,4.78,'Niger Delta',9.6,c='#4a4a3a',w='medium')
def rivers(a,rs,hid=()):
    for o in sorted(rs,reverse=True):
        c,w=rs[o]; q=riv[riv.RIV_ORD==o]; q.plot(ax=a,color='white',lw=w+.7,alpha=.28,zorder=5,aspect=None); q.plot(ax=a,color=c,lw=w,zorder=6+.1*(10-o),aspect=None,capstyle='round')
R3={6:('#3F86BF',.45),5:('#2470B0',.8),4:('#0F4C8C',1.5),3:('#08306B',2.7)}
CR='Relief: Copernicus DEM GLO-30, averaged to about 500 m; sun from\nthe NW (315°). Heights exaggerated in the shading so landforms show.\nData: WWF HydroSHEDS (Free-Flowing Rivers, HydroBASINS);\nFAO GAUL 2015. Processed in Google Earth Engine and Python.\nProjection: Albers Equal Area (8.5°E; 6°N, 12°N), WGS 1984.\n'+AUTH
X=10.32
def draw(name,title,sub,fill,rs,labels,leg,lines=None,note=''):
    p=Page(title,sub,'Fira Sans'); img,m=compose(F,fill,S,ng,nb); a=mapax(p,F,img,.78,.62)
    nb.boundary.plot(ax=a,color='#b5afa3',lw=.6,zorder=3,aspect=None)
    if lines: lines(a)
    rivers(a,rs); ng.boundary.plot(ax=a,color='#3a3a3a',lw=1.1,zorder=8,aspect=None); a.set_xlim(F.ext[0],F.ext[2]); a.set_ylim(F.ext[1],F.ext[3]); a.set_xlabel('');a.set_ylabel('')
    context_labels(a,F); L(a,*labels); north(a); scale(a,300,3,.665,.035)
    y=leg(p,7.72); 
    p.head(X,y,'Rivers by stream order'); y-=.3
    for t,c,w in rs_leg(rs): p.line(X,y,c,w,t); y-=.27
    p.line(X,y,'#3a3a3a',1.1,'Nigeria national boundary'); y-=.3; p.para(X,y,note,9); p.cred(X,.62,CR); p.save(name)
def rs_leg(rs):
    if 10 in rs: return [('Order 3–4 · major rivers',*rs[3]),('Order 5–6 · large rivers',*rs[5]),('Order 7–8 · medium rivers',*rs[7]),('Order 9–10 · minor rivers',*rs[9])]
    return [(f'Order {o}'+(' (largest)' if o==3 else ''),*rs[o]) for o in sorted(rs)]
pt=PATCH(S,F)
draw('MG02_Map1_Rivers_Relief','Rivers of Nigeria in Relief','River network by stream order (WWF HydroSHEDS Free-Flowing Rivers) over shaded relief',np.broadcast_to(rgb('#FBF3E0'),(F.H,F.W,3)),
  {10:('#7DB4DA',.4),9:('#7DB4DA',.45),8:('#5D9FCE',.55),7:('#5D9FCE',.65),6:('#3F86BF',.85),5:('#2470B0',1.15),4:('#0F4C8C',1.9),3:('#08306B',3.2)},('big','small','south','hi','delta'),lambda p,y:y,None,
  'Lower order = larger river (by discharge). Only rivers\ndraining at least 500 km² are shown.\n\nHighlands on the Jos and Mambilla Plateaus shed water in\nevery direction; the Niger and Benue collect it in broad\nvalleys that meet at Lokoja.')
def lg2(p,y):
    p.head(X,y,'Major river basins (HydroBASINS L3)'); y-=.3
    ex={"Niger Basin":"Niger Basin (Niger–Benue system)","South-West Coastal Basins":"South-West Coastal Basins (Ogun–Osun)","South-East Coastal Basins":"South-East Coastal Basins (Imo–Qua Iboe)"}
    for n in COL: p.sw(X,y,COL[n],ex.get(n,n),pt); y-=.28
    return y-.12
bl=lambda a:L3.boundary.plot(ax=a,color='#5B432B',lw=1.1,zorder=4,aspect=None)
draw('MG02_Map2_MajorBasins_Relief','Major River Basins of Nigeria in Relief','Five major basins multiplied over shaded relief, with rivers of order 3 to 6',fill2,R3,('big','hi'),lg2,bl,'Lower order = larger river (by discharge). Orders 7–10\nare left out for clarity. Basin names are descriptive.')
def lg3(p,y):
    p.head(X,y,'Basins'); y-=.3; p.line(X,y,'#3F2815',2,'Major basin (HydroBASINS L3, 5)'); y-=.27; p.line(X,y,'#7A5C40',.8,f'Sub-basin (HydroBASINS L5, {len(L5)})'); y-=.3
    for i,c in enumerate(TINT): p.fig.add_artist(Rectangle(((X+i*.05)/14,(y-.1)/9.6),.05/14,.2/9.6,transform=p.fig.transFigure,fc=c,ec='none'))
    p.T(X+.53,y,'Tints only separate neighbours; no value',fontsize=9.8,color='#22282d'); return y-.4
def l53(a): L5.boundary.plot(ax=a,color='#7A5C40',lw=.55,zorder=4,aspect=None); L3.boundary.plot(ax=a,color='#3F2815',lw=1.9,zorder=4.5,aspect=None)
draw('MG02_Map3_SubBasins_Relief','Sub-Basins of Nigeria in Relief',f'{len(L5)} HydroBASINS level 5 sub-basins inside Nigeria, nested in the five major basins',fill3,{k:v for k,v in R3.items() if k<6},('big','small'),lg3,l53,'Lower order = larger river (by discharge). Orders 6–10\nare left out for clarity.\n\nThe source layer holds 58 sub-basins, but 5 of them lie\nonly in the 20 km buffer outside the border.')
def lg4(p,y):
    p.head(X,y,'Elevation (m above sea level)'); a=p.axes(X,y-.48,3.1,.24); a.imshow(np.linspace(0,1,512)[None],cmap=CM,aspect='auto',extent=(0,2000,0,1)); a.set_yticks([]); a.set_xticks([0,500,1000,1500,2000],['0','500','1,000','1,500','2,000+']); a.tick_params(labelsize=8.5,length=2.5,color='#777',labelcolor='#333'); return y-1.0
draw('MG02_Map4_Relief_Relief','Relief of Nigeria','Elevation colours from the Copernicus 30 m DEM multiplied over shaded relief, with the largest rivers',fill4,{4:('#0F4C8C',1.3),3:('#08306B',2.5)},('big','hi','delta'),lg4,None,'High ground sits on the Jos Plateau and along the\nCameroon border. Colours and heights are read directly\nfrom the DEM.')
