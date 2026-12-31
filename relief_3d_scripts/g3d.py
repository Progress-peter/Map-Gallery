import sys
from scene import *
which=sys.argv[1:]; on=lambda k:not which or k in which; X=10.32
nu=ng.geometry.union_all(); x0,y0,x1,y1=ng.total_bounds; Z=100000.
PRJ='\nProjection: Albers Equal Area (8.5°E; 6°N, 12°N), WGS 1984.\n'+AUTH
VIEW='3D view tilted 40° from vertical, looking north; low sun from the NW.\nHeights are exaggerated and show the data value, not terrain.\nScale varies with height, so there is no scale bar.\n'
st=rd('states'); NBY=min(Transformer.from_crs(4326,AEA,always_xy=True).transform(np.linspace(2,15.5,50),np.full(50,gpd.read_file(D+'nb.shp').total_bounds[3]))[1])-4000
def scene(): return Scene((x0+x1)/2,(y0+y1)/2+60000,(x1-x0)*1.07,9.3,7.35)
def ground(s,shp=None):
    F=s.F; m=F.mask(ng)>0; n=F.mask(nb)>0; g=np.where(n[...,None],rgb('#EFECE5'),rgb(SEA))
    top=int((F.ext[3]-NBY)/F.px)                       # neighbours were cut at a straight line: carry the land colour past it
    b=F.mask(gpd.GeoDataFrame(geometry=nb.boundary.buffer(700),crs=AEA))>0; g[b&~m]=rgb('#CFC9BC'); g[:max(0,top)]=rgb('#EFECE5'); g[m]=rgb('#E2DED4')
    return g,m
def finish(p,s,a,labels=True):
    if labels:
        for t,lo,la in [('NIGER',8.5,14.75),('CAMEROON',13.3,6.5)]: x,y=s.F.f(lo,la); s.text(a,x,y,0,t,9.5,c='#8a857a',w='medium',h=0)
        x,y=s.F.f(3.9,5.2); s.text(a,x,y,0,'Gulf of Guinea',10.5,c='#5b8aa8',w='medium',h=0,style='italic')
    a.annotate('',xy=(.955,.135),xytext=(.955,.06),xycoords='axes fraction',arrowprops=dict(arrowstyle='-|>,head_width=.35,head_length=.7',color=INK,lw=2)); a.text(.955,.14,'N',transform=a.transAxes,ha='center',va='bottom',fontsize=11,weight='bold',color=INK)
def hexmap(name,title,sub,val,color,vmax,legf,labels=None):
    pass
def bar(p,y,title,cm,lo,hi,ticks,tl):
    p.head(X,y,title); a=p.axes(X,y-.48,3.1,.24); a.imshow(np.linspace(0,1,512)[None],cmap=cm,aspect='auto',extent=(lo,hi,0,1)); a.set_yticks([]); a.set_xticks(ticks,tl); a.tick_params(labelsize=8.5,length=2.5,color='#777',labelcolor='#333'); return y-1.02
def classes(v,b,c): return np.array([rgb(q) for q in c])[np.digitize(v,b[1:-1])]
def swl(p,y,title,items,st=.265):
    p.head(X,y,title); y-=.3
    for c,t in items: p.sw(X,y,c,t,fs=9.4,h=.18); y-=st
    return y
def hexrun(area,load,s,poly,within):
    F=s.F; ids,cx,cy,nx,a=hexgrid(F,area,poly); v=load(F); z=zonal(ids,v,len(cx),within); return ids,cx,cy,nx,z,a
def paint(s,ids,val,colr,z,g,nx=None):
    h=np.concatenate([[0],np.nan_to_num(z)])[ids]; col=np.vstack([[0,0,0],colr]).astype('f4'); c=np.where((ids>0)[...,None],col[ids],g); return s.render(h,c,ids,nx)
# ------------------------------------------------ 4b mean elevation
if on('4b'):
    HYP=["5f9e6e","8fbf7a","c8dc8f","efe3a1","e7c27f","cf9a62","a8714a","8b6f5c","cfc6bd","ffffff"]; CM=LinearSegmentedColormap.from_list('h',['#'+q for q in HYP])
    s=scene(); g,m=ground(s); ids,cx,cy,nx,z,a_=hexrun(100,lambda F:F.warp('dem_240m.tif','average'),s,nu,m); mx=np.nanmax(z); print('4b hexes',len(z),'max mean elev',mx,'hex mean',np.nanmean(z),'no data',np.isnan(z).sum())
    v=s.F.warp('dem_240m.tif','average'); print('   DEM mean in Nigeria',v[m].mean())
    img=paint(s,ids,z,CM(np.nan_to_num(z)/2000)[:,:3],z/mx*Z,g,nx); p=Page('Relief of Nigeria in 3D','Mean elevation of 100 km² hexagons, from the Copernicus 30 m DEM · taller = higher ground','Fira Sans'); a=s.axes(p,img,.6,.6); finish(p,s,a)
    F=s.F
    for t,lo,la,dy in [('JOS PLATEAU',8.95,9.75,75000),('MAMBILLA PLATEAU',11.2,6.85,52000)]:
        x,y=F.f(lo,la); q=z[np.hypot(cx-x,cy-y)<40000].max()/mx*Z; X1,Y1=s.to_page(x,y,q); a.plot([X1,X1],[Y1,Y1+dy-12000],c=INK,lw=.9,zorder=14); a.text(X1,Y1+dy,t,fontsize=11,weight='bold',color='#4A2C12',ha='center',va='center',path_effects=halo(3),zorder=15)
    for t,lo,la in [('Niger valley',5.6,8.75),('Benue valley',9.0,7.95)]: x,y=F.f(lo,la); s.text(a,x,y,8000,t,10.5,c='#1F4E79',style='italic',h=3)
    y=bar(p,7.72,'Mean elevation (m above sea level)',CM,0,2000,[0,500,1000,1500,2000],['0','500','1,000','1,500','2,000+'])
    height_key(p,s,X,y,'What the height means',[250,750,1250,mx],['250 m','750 m','1,250 m',f'{mx:,.0f} m'],Z,mx,lambda v:CM(v/2000)[:3],f'Height and colour both show mean elevation.\nThe tallest hexagon averages {mx:,.0f} m. Heights are\nstretched about {Z/mx:.0f} times.')
    p.cred(X,.62,'3D view tilted 40° from vertical, looking north; low sun from the NW.\nScale varies with height, so there is no scale bar.\nData: Copernicus DEM GLO-30, averaged per hexagon; FAO GAUL 2015.\nProcessed in Google Earth Engine and Python.'+PRJ); p.save('MG02_Map4_Relief_3D')
# ------------------------------------------------ 7 rainfall anomaly
if on('7'):
    AB=[-1e9,-20,-10,-5,5,10,20,1e9]; AC=["#8C510A","#D8B365","#F6E8C3","#F5F5F5","#C7EAE5","#5AB4AC","#01665E"]; AL=["Over 20% drier","10–20% drier","5–10% drier","Near normal (±5%)","5–10% wetter","10–20% wetter","Over 20% wetter"]
    s=scene(); g,m=ground(s); ids,cx,cy,nx,z,_=hexrun(100,lambda F:F.warp(D+'anom.tif','nearest'),s,nu,m); mx=np.nanmax(abs(z)); print('7 hexes',len(z),'range',np.nanmin(z),np.nanmax(z),'no data',np.isnan(z).sum())
    lon,lat=s.F.inv(cx,cy); 
    ids2=np.where(np.concatenate([[True],np.isfinite(z)])[ids],ids,0)
    img=paint(s,ids2,z,classes(np.nan_to_num(z),AB,AC),abs(z)/mx*Z,g,nx); p=Page('A Wet North, a Dry South','Rainfall anomaly 2025 · % difference from the 1991–2020 average, per 100 km² hexagon'); a=s.axes(p,img,.6,.6); finish(p,s,a)
    y=swl(p,7.72,'2025 vs 1991–2020',list(zip(AC,AL)))-.12
    cf=lambda v:AC[int(np.digitize(v,AB[1:-1]))]
    y=height_key(p,s,X,y,'What the height means',[-20,-10,10,20],['−20%','−10%','+10%','+20%'],Z,mx,cf,'x') if False else y
    p.head(X,y,'What the height means'); inch=s.wi/(s.W*s.g); base=y-.42-20/mx*Z*Sn*inch
    height=lambda:None
    import types
    def key(vals,labs,note,yy):
        w=.34; b=yy-.34-max(abs(v) for v in vals)/mx*Z*Sn*inch; d=w*.36*C
        for i,(v,l) in enumerate(zip(vals,labs)):
            x=X+.05+i*.78; zz=abs(v)/mx*Z*Sn*inch; c=rgb(cf(v+(.01 if v>0 else -.01))); P=lambda q,cc:p.fig.add_artist(MP([(a_/14,b_/9.6) for a_,b_ in q],transform=p.fig.transFigure,fc=np.clip(cc,0,1),ec='none'))
            P([(x,b),(x+w/2,b-d/2),(x+w/2,b-d/2+zz),(x,b+zz)],c*.75);P([(x+w/2,b-d/2),(x+w,b),(x+w,b+zz),(x+w/2,b-d/2+zz)],c*.45);P([(x,b+zz),(x+w/2,b-d/2+zz),(x+w,b+zz),(x+w/2,b+d/2+zz)],c); p.T(x+w/2,b-d/2-.14,l,fontsize=8.6,ha='center')
        p.para(X,b-d/2-.33,note,9.2)
    key([-20,-10,10,20],['−20%','−10%','+10%','+20%'],f'Height = size of the difference, drier or wetter.\nColour tells you which: brown is drier, teal is\nwetter. The tallest hexagon is {z[np.nanargmax(abs(z))]:+.0f}%.\n\nThe far north was wetter than normal in 2025: Yobe\n+21%, Jigawa +16%, Katsina +16%. Much of the south\nand Middle Belt was drier: Imo −15%, Anambra −14%,\nDelta −13%.'.replace('-','−'),y)
    p.cred(X,.62,VIEW+'Data: CHIRPS v2.0 daily rainfall (0.05°), UCSB Climate Hazards\nCenter, processed in Google Earth Engine.\nBoundaries: FAO GAUL 2015.'+PRJ); p.save('MG05_Map3_RainfallAnomaly_3D')

MOD='Data: MODIS MCD64A1 v6.1 burned area (500 m), NASA LP DAAC,\nprocessed in Google Earth Engine. Boundaries: FAO GAUL 2015.'
if on('8'):
    BC=["#ffffb2","#fed976","#feb24c","#fd8d3c","#e31a1c","#800026"]; CM=LinearSegmentedColormap.from_list('b',[(0,'#e9e7e2'),(.02,'#ffffb2'),(4/25,'#fed976'),(7.5/25,'#feb24c'),(12/25,'#fd8d3c'),(17/25,'#e31a1c'),(1,'#800026')],N=1024)
    s=scene(); g,m=ground(s); ids,cx,cy,nx,z,_=hexrun(100,lambda F:F.warp(D+'burn.tif','nearest'),s,nu,m); mx=z.max(); v=s.F.warp(D+'burn.tif','nearest')[m]; print('8 hex max',mx,'hex mean',z.mean(),'raster mean',v.mean(),'=> km2/yr',v.mean()/25*nu.area/1e6,'(orig 78,728)')
    img=paint(s,ids,z,CM(z/25)[:,:3],z/mx*Z,g,nx); p=Page('The Fire Belt of Nigeria','How often the land burned, 2001–2025 · mean years with a burn detected, per 100 km² hexagon'); a=s.axes(p,img,.6,.6); finish(p,s,a)
    y=bar(p,7.72,'Mean years burned (of 25)',CM,0,25,[0,5,10,15,20,25],['0','5','10','15','20','25'])
    height_key(p,s,X,y,'What the height means',[2,8,15,mx],['2 yrs','8 yrs','15 yrs',f'{mx:.1f} yrs'],Z,mx,lambda v:CM(v/25)[:3],f'Height and colour both show the mean years burned.\nLand that never burned counts as 0.\n\nNigeria averaged 78,728 km² of burned land per year.\nThe belt runs across the Guinea and Sudan savanna,\nfrom Kwara and Niger to Borno and Taraba. Densely\nfarmed Kano, Katsina and Jigawa, and the coastal\nsouth, burn least.')
    p.cred(X,.62,VIEW+MOD+PRJ); p.save('MG04_Map1_BurnFrequency_3D')
def blocks(name,title,sub,vals,cols,mx,lab,legend,key,kl,cf,note,cred,fs=lambda r:6.6):
    s=scene(); g,m=ground(s); ids=s.F.mask(st,np.arange(1,len(st)+1)); z=vals/mx*Z; img=paint(s,ids,z,cols,z,g); p=Page(title,sub); a=s.axes(p,img,.6,.6); finish(p,s,a)
    h=np.concatenate([[0],z])[ids]
    for i,(X1,Y1,r) in s.spots(h,ids,len(st)).items():
        t=lab(st.ADM1_NAME.iloc[i-1].replace('Nassarawa','Nasarawa'),vals[i-1])
        if t: a.text(X1,Y1,t,fontsize=6.4 if r<16000 else 7.6,weight='semibold',color=INK,ha='center',va='center',linespacing=1.05,path_effects=halo(1.9),zorder=15)
    y=legend(p)-.1; height_key(p,s,X,y,'What the height means',key,kl,Z,mx,cf,note); p.cred(X,.62,VIEW+cred+PRJ); p.save(name)
if on('10'):
    v=st.pct_yr.values; bb=[0,1,5,10,15,100]; bc=["#fff5eb","#fdd0a2","#fd8d3c","#d94801","#7f2704"]; c=classes(v,bb,bc); q=st.set_index('ADM1_NAME').pct_yr; print('10',q[['Niger','Benue','Borno']].round(1).to_dict())
    blocks('MG04_Map3_StatePercentBurned_3D','Which States Burn Most','Average share of each state burned per year, 2001–2025 (%)',v,c,v.max(),lambda n,x:f'{n}\n{x:.1f}%',lambda p:swl(p,7.72,'Share burned per year',list(zip(bc,["Under 1%","1–5%","5–10%","10–15%","15–20%"]))),
      [1,7,12,q['Niger']],['1%','7%','12%','19.1%'],lambda x:bc[int(np.digitize(x,bb[1:-1]))],'Height and colour both show the share burned per year.\n\nNiger burns the most: 19.1% of its area each year\n(13,552 km²). Benue (16.0%), Borno (13.7%) and Enugu\n(13.6%) follow. Coastal states such as Bayelsa, Akwa\nIbom and Lagos burn under 1%.',MOD)
if on('14'):
    t=pd.read_csv(REPO+'G1-6_ForestLoss/results_forest_loss_by_state.csv').set_index('ADM1_NAME'); v=t.loss_km2[st.ADM1_NAME].values; T=v.sum(); print('14',t.loss_km2[['Edo','Taraba','Cross River']].round(0).to_dict(),'total',T)
    B=[0,50,250,500,1000,1500,1e9]; LB=["Under 50 km²","50–250 km²","250–500 km²","500–1,000 km²","1,000–1,500 km²","1,500 km² or more"]; CL=["#f3eee2","#e6d3a8","#d1a865","#b07431","#7d4a1d","#4a2a10"]; k=np.digitize(v,B[1:-1]); o=t.loss_km2.sort_values(ascending=False)
    blocks('MG06_Map2_AreaLost_3D','How Much Forest Each State Lost','Forest cleared by state, 2001–2024 · square kilometres of year-2000 forest lost',v,classes(v,B,CL),v.max(),lambda n,x:f'{n}\n{x:,.0f}' if x>=250 else '',
      lambda p:swl(p,7.72,'Forest lost, 2001–2024',[(c,f'{l}  ({(k==i).sum()} states, {100*v[k==i].sum()/T:.1f}% of loss)') for i,(c,l) in enumerate(zip(CL,LB))]),[250,750,1500,v.max()],['250','750','1,500',f'{v.max():,.0f} km²'],lambda x:CL[int(np.digitize(x,B[1:-1]))],
      f'Height and colour both show km² of forest lost.\n\nEdo lost the most: {o.iloc[0]:,.0f} km². Taraba ({o.iloc[1]:,.0f} km²)\nand Cross River ({o.iloc[2]:,.0f} km²) follow. Five states account\nfor {100*o.head(5).sum()/T:.0f}% of the national loss.\nLabels: states that lost 250 km² or more.','Data: Hansen/UMD Global Forest Change v1.12 (30 m), 2001–2024,\nprocessed in Google Earth Engine. Forest = ≥30% tree\ncover in 2000. Boundaries: FAO GAUL 2015 (level 1).')
if on('18'):
    t=pd.read_csv(REPO+'G1-8_LandCover/results_landcover_by_state.csv').set_index('ADM1_NAME'); K=[c for c in t if c[0]=='c' and c[1:].isdigit()]; sh=100*t.c40/t[K].sum(axis=1); v=sh[st.ADM1_NAME].values; ar=t.c40[st.ADM1_NAME].values; print('18',sh[['Jigawa','Katsina','Kano']].round(0).to_dict())
    B=[0,10,20,35,50,65,101]; LB=["Under 10%","10–20%","20–35%","35–50%","50–65%","65% or more"]; CL=["#fbeefb","#f5d2f5","#eeb0ef","#e38ae6","#c85fd0","#8f2f9b"]; k=np.digitize(v,B[1:-1])
    blocks('MG08_Map4_CroplandShare_3D','Where Nigeria Farms','Cropland share of each state, 2021 · ESA WorldCover cropland class at 10 m',v,classes(v,B,CL),v.max(),lambda n,x:f'{n}\n'+('<1%' if x<1 else f'{x:.0f}%'),
      lambda p:swl(p,7.72,'Cropland share',[(c,f"{l}  ({(k==i).sum()} state{'' if (k==i).sum()==1 else 's'}, {ar[k==i].sum():,.0f} km²)") for i,(c,l) in enumerate(zip(CL,LB))]),[10,30,55,v.max()],['10%','30%','55%',f'{v.max():.0f}%'],lambda x:CL[int(np.digitize(x,B[1:-1]))],
      f'Height and colour both show the cropland share.\n\nCropland covers {t.c40.sum():,.0f} km², {100*t.c40.sum()/t[K].values.sum():.1f}% of Nigeria.\nThe north-west leads: Jigawa ({sh["Jigawa"]:.0f}%), Katsina ({sh["Katsina"]:.0f}%)\nand Kano ({sh["Kano"]:.0f}%). The forested south has the least:\n{(v<10).sum()} states are under 10%.','Data: ESA WorldCover v200 (2021, 10 m), processed in Google Earth\nEngine; class areas summed per state at native 10 m.\nBoundaries: FAO GAUL 2015 (level 1).')
if on('13'):
    lg=rd('lga'); s10=rd('s10'); v=(lg.pct_green-lg.pct_brown).values; mx=abs(v).max(); print('13',len(lg),lg.assign(n=v).nlargest(5,'n')[['ADM2_NAME','n']].values.tolist(),lg.assign(n=v).nsmallest(5,'n')[['ADM2_NAME','n']].values.tolist())
    NB=[-101,-40,-20,-5,5,20,40,101]; SC=["#8c510a","#d8b365","#f1dfb6","#f4f2ea","#c7eae5","#5ab4ac","#01665e"]; NL=["< −40 pts  mostly browning","−40 to −20","−20 to −5","−5 to +5  balanced","+5 to +20","+20 to +40","> +40 pts  mostly greening"]
    X0,Y0,X2,Y2=s10.total_bounds; s=Scene((X0+X2)/2,(Y0+Y2)/2+58000,(X2-X0)*1.05,12.55,5.05); g,m=ground(s); F=s.F; b=F.mask(gpd.GeoDataFrame(geometry=st.boundary.buffer(600),crs=AEA))>0; g[b&m]=1
    ids=F.mask(lg,np.arange(1,len(lg)+1)); z=abs(v)/mx*Z; img=paint(s,ids,z,classes(v,NB,SC),z,g); h=np.concatenate([[0],z])[ids]
    p=Page('Local Hotspots: The Greening Balance by LGA','Net share of each Local Government Area with significant greening minus browning, 2001–2025'); a=s.axes(p,img,.72,2.98); sp=s.spots(h,ids,len(lg)); T=lg.assign(n=v)
    for sn,q in s10.set_index('ADM1_NAME').geometry.items():                                     # state names on the middle of each state
        c=q.representative_point(); i=ids[int((F.ext[3]-c.y)/F.px),int((c.x-F.ext[0])/F.px)]; X1,Y1=s.to_page(c.x,c.y,z[i-1] if i else 0); X1+=(42000 if sn=='Katsina' else 0); Y1+=(16000 if sn=='Katsina' else 0); a.text(X1,Y1,sn.upper(),fontsize=8.6,weight='bold',color=INK,ha='center',va='center',path_effects=halo(2.6),zorder=15)
    for nm_,dx,dy in [('Kankara',-35000,132000),('Kano Municipal',95000,95000)]:
        i=int(np.where(lg.ADM2_NAME==nm_)[0][0]); X1,Y1,_=sp[i+1]; a.plot([X1,X1+dx],[Y1,Y1+dy],c='white',lw=2.6,zorder=13.9); a.plot([X1,X1+dx],[Y1,Y1+dy],c=INK,lw=1,zorder=14); a.plot(X1,Y1,'o',ms=4,mfc=INK,mec='white',mew=.9,zorder=14.1); a.text(X1+dx,Y1+dy,f'{nm_} {v[i]:+.0f}'.replace('-','−'),fontsize=9.2,weight='bold',color='#1a7a3c' if v[i]>0 else '#8c510a',ha='center',va='bottom',path_effects=halo(2.8),zorder=16)
    for t,lo,la in [('CAMEROON',13.75,10.0),('BENIN',3.45,10.55)]: x,y=F.f(lo,la); s.text(a,x,y,0,t,8.6,c='#8a857a',w='medium',h=0)
    a.annotate('',xy=(.978,.19),xytext=(.978,.07),xycoords='axes fraction',arrowprops=dict(arrowstyle='-|>,head_width=.3,head_length=.6',color=INK,lw=1.8)); a.text(.978,.2,'N',transform=a.transAxes,ha='center',va='bottom',fontsize=10,weight='bold',color=INK)
    p.head(.72,2.72,'Net greening balance (percentage points)'); y=2.44
    for c,t in zip(SC,NL): p.sw(.72,y,c,t,fs=9.2,h=.17); y-=.225
    p.T(.72,.62,'Net balance = % of LGA area significantly greening − % significantly\nbrowning.',fontsize=8.2,color=GREY,linespacing=1.4)
    p.head(4.55,2.72,'What the height means'); inch=s.wi/(s.W*s.g); base=1.62; w=.3; d=w*.36*C
    for i,q in enumerate([-80,-30,30,80]):
        x=4.6+i*.62; zz=abs(q)/mx*Z*Sn*inch; c=rgb(SC[int(np.digitize(q,NB[1:-1]))]); P=lambda e,cc:p.fig.add_artist(MP([(a_/14,b_/9.6) for a_,b_ in e],transform=p.fig.transFigure,fc=np.clip(cc,0,1),ec='none'))
        P([(x,base),(x+w/2,base-d/2),(x+w/2,base-d/2+zz),(x,base+zz)],c*.75);P([(x+w/2,base-d/2),(x+w,base),(x+w,base+zz),(x+w/2,base-d/2+zz)],c*.45);P([(x,base+zz),(x+w/2,base-d/2+zz),(x+w,base+zz),(x+w/2,base+d/2+zz)],c); p.T(x+w/2,base-d/2-.13,f'{q:+d}'.replace('-','−'),fontsize=8.4,ha='center')
    p.para(4.55,1.28,'Height = size of the balance, ignoring the sign.\nColour gives the direction: teal is greening,\nbrown is browning.',8.8)
    for x,tt,c,q in [(7.55,'Most greening (net pts)','#1a7a3c',T.nlargest(5,'n')),(7.55,'Most browning (net pts)','#8c510a',T.nsmallest(5,'n'))]:
        y=2.72 if c=='#1a7a3c' else 1.52; p.T(x,y,tt,fontsize=9.6,weight='bold',color=c)
        for j,(_,r) in enumerate(q.iterrows()): p.T(x,y-.205-j*.175,f'{j+1}. {r.ADM2_NAME} ({r.ADM1_NAME})',fontsize=8.6,color='#22282d'); p.T(x+2.3,y-.205-j*.175,f'{r.n:+.0f}'.replace('-','−'),fontsize=8.6,color='#22282d',ha='right')
    p.cred(10.32,.5,"3D view tilted 40° from vertical, looking north; low sun\nfrom the NW. Heights are exaggerated and show the data\nvalue, not terrain. Scale varies, so there is no scale bar.\nData: MODIS MOD13Q1 v061 NDVI, 250 m, Jul–Oct means\n2001–2025. Trend: Sen's slope; significance: Mann-Kendall,\np < 0.05. Boundaries: FAO GAUL 2015."+PRJ.replace(' (8.5°E; 6°N, 12°N)','')); p.save('MG03_Map5_LGABalance_3D')
if on('19'):
    U='EPSG:32633'; ZL=25000.
    with rasterio.open(D+'occ.tif') as r: bx=r.bounds; q=r.read(1); tab=(q>0).mean(); full_mean=q.mean()
    s=Scene((bx.left+bx.right)/2,(bx.bottom+bx.top)/2+9000,(bx.right-bx.left)*1.0,9.3,7.35,crs=U); F=s.F; from shapely.geometry import box
    ll=gpd.GeoSeries([box(12.8,12.2,15.8,14.6).segmentize(.05)],crs=4326).to_crs(U).iloc[0]; inn=F.mask(gpd.GeoDataFrame(geometry=[ll],crs=U))>0
    g=np.where(inn[...,None],rgb('#EADFC6'),rgb('#FBFAF6')); bd=gpd.read_file(D+'borders.geojson').to_crs(U); 
    bl=bd.boundary.buffer(450); bl=bl.intersection(ll.buffer(-900)); bl=bl[~bl.is_empty]; ids,cx,cy,nx,_=hexgrid(F,10,ll); v=np.nan_to_num(F.warp(D+'occ.tif','average')); z=np.nan_to_num(zonal(ids,v,len(cx),inn)); print('19 hexes',len(z),'max',z.max(),'hex mean',z.mean(),'raster mean in area',v[inn].mean())
    CM=LinearSegmentedColormap.from_list('y',["#ffffcc","#a1dab4","#41b6c4","#2c7fb8","#253494"]); wet=z>=.5; ids2=np.where(np.concatenate([[False],wet])[ids],ids,0); print('   hexes under 0.5% drawn flat:',(~wet).sum(),'holding',100*z[~wet].sum()/z.sum(),'% of the total')
    img0=np.where((F.mask(gpd.GeoDataFrame(geometry=bl,crs=U))>0)[...,None],rgb('#c0392b'),g) if len(bl) else g
    img=paint(s,ids2,z,CM(z/100)[:,:3],np.where(wet,z/100*ZL,0),img0,nx); p=Page('Lake Chad: How Often Is There Water?','Share of months with surface water, 1984–2021, per 10 km² hexagon (JRC Global Surface Water)'); a=s.axes(p,img,.6,.6)
    hz=lambda x,y:(lambda i:z[i-1]/100*ZL if i else 0)(ids2[int((F.ext[3]-y)/F.px),int((x-F.ext[0])/F.px)])
    for n,lo,la in [("NIGER",13.15,14.45),("CHAD",15.35,13.75),("NIGERIA",13.15,12.45),("CAMEROON",14.55,12.32)]: x,y=F.f(lo,la); s.text(a,x,y,0,n,11,c='#6d6452',w='bold',h=2)
    for n,lo,la in [("Bol",14.71,13.46),("Baga Sola",14.32,13.53),("Bosso",13.31,13.70),("N'Guigmi",13.11,14.25),("Kukawa",13.56,12.93),("Monguno",13.61,12.67),("Ngouboua",14.02,13.42),("Doro Gowon",14.07,13.10)]:
        x,y=F.f(lo,la); X1,Y1=s.to_page(x,y,hz(x,y)); a.plot(X1,Y1,'o',ms=4,mfc='white',mec='#222',mew=.9,zorder=14); a.text(X1+2600,Y1+2600,n,fontsize=8.6,color='#111',path_effects=halo(2.4),zorder=15)
    a.annotate('',xy=(.955,.135),xytext=(.955,.06),xycoords='axes fraction',arrowprops=dict(arrowstyle='-|>,head_width=.35,head_length=.7',color=INK,lw=2)); a.text(.955,.14,'N',transform=a.transAxes,ha='center',va='bottom',fontsize=11,weight='bold',color=INK)
    y=bar(p,7.72,'Water occurrence 1984–2021 (%)',CM,0,100,[0,25,50,75,100],['0','25','50','75','100']); p.line(X,y,'#c0392b',1.4,'Country border'); y-=.4
    height_key(p,s,X,y,'What the height means',[10,40,70,100],['10%','40%','70%','100%'],ZL,100,lambda q:CM(q/100)[:3],'Height and colour both show how often water was\npresent, averaged over each hexagon. Pixels that\nnever held water count as 0. Hexagons under 0.5%\nare left flat.')
    p.cred(X,.62,VIEW+'Data: EC JRC / Google Global Surface Water v1.4 (Pekel et al., 2016),\nprocessed in Google Earth Engine.\nProjection: WGS 1984 UTM Zone 33N (EPSG:32633).\n'+AUTH); p.save('MG01_Map1_Occurrence_3D')
