"""Relief and 3D editions of the remaining Map Gallery maps, from the exported Earth Engine data."""
import sys; W4=sys.argv[1:]; sys.argv=['g3d','none']
from g3d import *
on=lambda k:not W4 or k in W4
def key(p,s,x,y,title,hv,cols,labs,note,zmax,vmax,step=.78):
    p.head(x,y,title); inch=s.wi/(s.W*s.g); base=y-.34-max(hv)/vmax*zmax*Sn*inch; w=.34; d=w*.36*C
    for i,(v,c,l) in enumerate(zip(hv,cols,labs)):
        X_=x+.05+i*step; z=v/vmax*zmax*Sn*inch; c=rgb(c); P=lambda q,cc:p.fig.add_artist(MP([(a_/14,b_/9.6) for a_,b_ in q],transform=p.fig.transFigure,fc=np.clip(cc,0,1),ec='none'))
        P([(X_,base),(X_+w/2,base-d/2),(X_+w/2,base-d/2+z),(X_,base+z)],c*.75);P([(X_+w/2,base-d/2),(X_+w,base),(X_+w,base+z),(X_+w/2,base-d/2+z)],c*.45);P([(X_,base+z),(X_+w/2,base-d/2+z),(X_+w,base+z),(X_+w/2,base+d/2+z)],c); p.T(X_+w/2,base-d/2-.14,l,fontsize=8.6,ha='center',color='#22282d')
    p.para(x,base-d/2-.33,note,9.2)
nn=lambda n:n.replace('Nassarawa','Nasarawa').replace('Abuja','FCT')
def blk(name,title,sub,hv,cols,lab,leg,keyargs,cred,zone=Z):
    s=scene(); g,m=ground(s); ids=s.F.mask(st,np.arange(1,len(st)+1)); z=hv/np.nanmax(hv)*zone; img=paint(s,ids,z,cols,z,g); p=Page(title,sub); a=s.axes(p,img,.6,.6); finish(p,s,a); h=np.concatenate([[0],z])[ids]
    for i,(X1,Y1,r) in s.spots(h,ids,len(st)).items():
        t=lab(i-1)
        if t: a.text(X1,Y1,t,fontsize=6.4 if r<16000 else 7.6,weight='semibold',color=INK,ha='center',va='center',linespacing=1.05,path_effects=halo(1.9),zorder=15)
    y=leg(p)-.1; key(p,s,X,y,'What the height means',*keyargs,zone,np.nanmax(hv)); p.cred(X,.62,VIEW+cred+PRJ); p.save(name)
mn=lambda t:t.replace('-','−')
LOW='#dfdedb'
HAN='Data: Hansen/UMD Global Forest Change v1.12 (30 m), 2001–2024,\nprocessed in Google Earth Engine. Forest = ≥30% tree\ncover in 2000. Boundaries: FAO GAUL 2015 (level 1).'
if on('m54'):
    r=pd.read_csv(REPO+'G1-5_Rainfall/results_rain_by_state.csv').set_index('state').anomaly_pct; v=r[st.ADM1_NAME].values; print('m54',(v>=10).sum(),(v<=-10).sum())
    AB=[-1e9,-10,-5,5,10,20,1e9]; AC=["#BF812D","#E6CF9C","#F5F5F5","#C7EAE5","#5AB4AC","#01665E"]; AL=["10–15% drier","5–10% drier","Near normal (±5%)","5–10% wetter","10–20% wetter","Over 20% wetter"]; k=np.digitize(v,AB[1:-1])
    blk('MG05_Map4_StateAnomaly_3D','2025 Rainfall by State','Rainfall anomaly by state, 2025 · % difference from the 1991–2020 average',abs(v),classes(v,AB,AC),lambda i:f'{nn(st.ADM1_NAME[i])}\n{mn(f"{v[i]:+.0f}") if abs(v[i])>=.5 else "0"}%',lambda p:swl(p,7.72,'2025 vs 1991–2020',[(c,f'{l}  ({(k==i).sum()} state{"" if (k==i).sum()==1 else "s"})') for i,(c,l) in enumerate(zip(AC,AL))]),
     ([15,5,10,20],[AC[0],AC[2],AC[3],AC[4]],['−15%','±5%','+10%','+20%'],f'Height = size of the difference, wetter or drier.\nColour tells you which: teal is wetter, brown is drier.\n\n{(v>=10).sum()} northern states were at least 10% wetter than\nnormal, led by Yobe (+21%). {(v<=-10).sum()} states, mostly in\nthe south and Middle Belt, were at least 10% drier;\nImo (−15%) had the largest shortfall.'),'Data: CHIRPS v2.0 daily rainfall (0.05°), UCSB Climate Hazards\nCenter, processed in Google Earth Engine.\nBoundaries: FAO GAUL 2015.',Z*.9)
ft=pd.read_csv(REPO+'G1-6_ForestLoss/results_forest_loss_by_state.csv').set_index('ADM1_NAME').loc[st.ADM1_NAME]; fo=ft.f2000_km2.values>=100; YR=[f'l{y}' for y in range(2001,2025)]; NLOW=(~fo).sum()
if on('m61'):
    v=np.where(fo,ft.pct_lost.values,0.); B=[0,5,10,15,20,30,101]; CL=["#fff3c4","#fdd98a","#f9ae56","#ee7a3b","#cf4427","#8f1d1d"]; LB=["Under 5%","5–10%","10–15%","15–20%","20–30%","30% or more"]; k=np.where(fo,np.digitize(v,B[1:-1]),-1); c=classes(v,B,CL); c[~fo]=rgb(LOW); tot=ft.loss_km2.sum(); print('m61',tot,100*tot/ft.f2000_km2.sum(),NLOW)
    o=ft[fo].pct_lost.sort_values(ascending=False); print(o.head(6).round(1).to_dict())
    blk('MG06_Map1_PercentLost_3D',"Where Nigeria's Forests Fell",'Share of year-2000 forest lost by 2024, by state (%)',np.where(fo,v,.6),c,lambda i:f'{nn(st.ADM1_NAME[i])}\n{v[i]:.0f}%' if fo[i] else nn(st.ADM1_NAME[i]),lambda p:swl(p,7.72,'Share of forest lost',[(c_,f'{l}  ({(k==i).sum()} state{"" if (k==i).sum()==1 else "s"})') for i,(c_,l) in enumerate(zip(CL,LB))]+[(LOW,f'Under 100 km² of forest in 2000  ({NLOW} states)')]),
     ([4,15,33,v.max()],[CL[0],CL[3],CL[5],CL[5]],['4%','15%','33%',f'{v.max():.0f}%'],f'Height and colour both show the share lost.\n\nNigeria lost {tot:,.0f} km² of forest, {100*tot/ft.f2000_km2.sum():.1f}% of what it\nhad in 2000. Edo lost {ft.pct_lost["Edo"]:.1f}%, the most of any state\nwith large forests. The {NLOW} flat grey states had too little\nforest for a percentage to mean much.'),HAN)
if on('m63'):
    q=ft[YR]; pk=q.idxmax(axis=1).str[1:].astype(int).values; v=np.where(fo,q.max(axis=1).values,0.); B=[2001,2005,2009,2013,2017,2021,2025]; CL=["#e6efb3","#a9d8a0","#5fbf9a","#2f9bb0","#2b6cb0","#4b2e83"]; LB=["2001–2004","2005–2008","2009–2012","2013–2016","2017–2020","2021–2024"]
    k=np.where(fo,np.digitize(pk,B[1:-1]),-1); c=np.array([rgb(q_) for q_ in CL])[np.maximum(k,0)]; c[~fo]=rgb(LOW); late=(pk[fo]>=2017).sum(); p17=(pk[fo]==2017).sum(); j=int(v.argmax()); print('m63',late,fo.sum(),p17,st.ADM1_NAME[j],pk[j],v[j])
    blk('MG06_Map3_PeakYear_3D',"When Each State's Forest Fell Fastest",'Year with the most forest cleared, by state, 2001–2024 · height shows how much was cleared in that year',np.where(fo,np.maximum(v,1),1.),c,lambda i:f'{nn(st.ADM1_NAME[i])}\n{pk[i]}' if fo[i] else nn(st.ADM1_NAME[i]),lambda p:swl(p,7.72,'Peak year of loss (colour)',[(c_,f'{l}  ({(k==i).sum()} state{"" if (k==i).sum()==1 else "s"})') for i,(c_,l) in enumerate(zip(CL,LB))]+[(LOW,f'Under 100 km² of forest in 2000  ({NLOW} states)')]),
     ([50,150,300,v.max()],['#9fb4c0']*4,['50','150','300',f'{v.max():,.0f} km²'],f'Height = km² cleared in the peak year.\nColour and label = which year that was.\n\n{late} of {fo.sum()} forested states lost the most forest in a\nsingle year after 2016. {p17} of them peaked in 2017, the\nworst year nationally ({q["l2017"].sum():,.0f} km² cleared). {nn(st.ADM1_NAME[j])}\nin {pk[j]} was the largest single-year loss of any state.'),HAN)
if on('m83'):
    t=pd.read_csv(REPO+'G1-8_LandCover/results_landcover_by_state.csv').set_index('ADM1_NAME').loc[st.ADM1_NAME]; K=[c for c in t if c[0]=='c' and c[1:].isdigit()]; sh=100*t[K].div(t[K].sum(axis=1),axis=0); mc=sh.idxmax(axis=1).values; v=sh.max(axis=1).values; print('m83',pd.Series(mc).value_counts().to_dict())
    CC={'c10':'#5aa765','c40':'#eab0ee','c30':'#efe58a','c20':'#f2b44a'}; NM={'c10':'Tree cover','c40':'Cropland','c30':'Grassland','c20':'Shrubland'}; assert set(mc)<=set(CC); n=pd.Series(mc).value_counts()
    o=[c for c in ('c10','c40','c30','c20') if c in n]; mxs=lambda c:(lambda q:(q.idxmax(),q.max()))(sh[c])
    blk('MG08_Map3_MainClassByState_3D',"Each State's Main Land Cover",'Largest land-cover class in each state, 2021 · height shows how much of the state it covers',v,np.array([rgb(CC[c]) for c in mc]),lambda i:f'{nn(st.ADM1_NAME[i])}\n{v[i]:.0f}%',lambda p:swl(p,7.72,'Main land cover (colour)',[(CC[c],f'{NM[c]}  ({n[c]} state{"" if n[c]==1 else "s"})') for c in o]),
     ([30,50,70,v.max()],['#b9c0c4']*4,['30%','50%','70%',f'{v.max():.0f}%'],f'Height and label = share of the state covered by its\nmain class. Colour = which class it is.\n\nTree cover leads in {n["c10"]} states, mostly in the south;\ncropland leads in {n["c40"]}, mostly in the north. {mxs("c10")[0]} has the\nhighest tree cover ({mxs("c10")[1]:.0f}%) and {mxs("c40")[0]} the highest\ncropland share ({mxs("c40")[1]:.0f}%).'),'Data: ESA WorldCover v200 (2021, 10 m), processed in Google Earth\nEngine; class areas summed per state at native 10 m.\nBoundaries: FAO GAUL 2015 (level 1).',Z*.8)
if on('m34'):
    s10=rd('s10'); v=s10.slope_dec.values; Zs=62000; SB=[-1,-.01,0,.01,.02,.025,1]; SC=["#b9782a","#e6cf9c","#d5efea","#9ad6cc","#4fb0a5","#0f7a6e"]; SL=["Below −0.010","−0.010 to 0","0 to +0.010","+0.010 to +0.020","+0.020 to +0.025","Above +0.025"]
    X0,Y0,X2,Y2=s10.total_bounds; s=Scene((X0+X2)/2,(Y0+Y2)/2+58000,(X2-X0)*1.05,12.55,5.05); g,m=ground(s); F=s.F; b=F.mask(gpd.GeoDataFrame(geometry=st.boundary.buffer(600),crs=AEA))>0; g[b&m]=1
    ids=F.mask(s10,np.arange(1,11)); mx=abs(v).max(); z=abs(v)/mx*Zs; img=paint(s,ids,z,classes(v,SB,SC),z,g); h=np.concatenate([[0],z])[ids]
    p=Page('State Scorecard: Who Is Greening, Who Is Browning?','Mean change in July–October NDVI per decade, by state, 2001–2025'); a=s.axes(p,img,.72,2.98)
    for i,(X1,Y1,r) in s.spots(h,ids,10).items(): a.text(X1,Y1,f'{s10.ADM1_NAME[i-1].upper()}\n{mn(f"{v[i-1]:+.3f}")}',fontsize=9,weight='bold',color=INK,ha='center',va='center',linespacing=1.2,path_effects=halo(2.6),zorder=15)
    for t,lo,la in [('CAMEROON',13.75,10.0),('BENIN',3.45,10.55)]: x,y=F.f(lo,la); s.text(a,x,y,0,t,8.6,c='#8a857a',w='medium',h=0)
    a.annotate('',xy=(.978,.19),xytext=(.978,.07),xycoords='axes fraction',arrowprops=dict(arrowstyle='-|>,head_width=.3,head_length=.6',color=INK,lw=1.8)); a.text(.978,.2,'N',transform=a.transAxes,ha='center',va='bottom',fontsize=10,weight='bold',color=INK)
    p.head(.72,2.72,'NDVI change per decade'); y=2.44
    for c,t in zip(SC,SL): p.sw(.72,y,c,t,fs=9.2,h=.17); y-=.235
    key(p,s,3.55,2.72,'What the height means',[.02,.005,.015,.03],[SC[0],SC[2],SC[3],SC[5]],['−0.020','+0.005','+0.015','+0.030'],'Height = size of the change, up or down.\nColour gives the direction: teal is greening,\nbrown is browning.',Zs,mx,.68)
    p.head(6.75,2.72,'Share of each state with a significant trend (%)'); q=s10.sort_values('slope_dec').reset_index(drop=True); a=p.axes(7.55,.62,2.4,1.9); yy=np.arange(10); a.barh(yy,q.pct_green,color='#4fb0a5',height=.62); a.barh(yy,-q.pct_brown,color='#b9782a',height=.62); a.axvline(0,color=INK,lw=.7); a.set_yticks(yy,q.ADM1_NAME); a.set_xlim(-52,76); a.set_xticks([]); a.tick_params(labelsize=8.2,length=0,pad=2)
    for i,r in q.iterrows(): a.text(r.pct_green+1.5,i,f'{r.pct_green:.0f}',fontsize=7.6,va='center'); a.text(-r.pct_brown-1.5,i,f'{r.pct_brown:.0f}',fontsize=7.6,va='center',ha='right')
    for e in a.spines.values(): e.set_visible(False)
    p.T(7.55,.47,'Browning',fontsize=8,color='#8c510a'); p.T(9.95,.47,'Greening',fontsize=8,color='#0f7a6e',ha='right')
    p.cred(10.32,.5,"3D view tilted 40° from vertical, looking north; low sun\nfrom the NW. Heights are exaggerated and show the data\nvalue, not terrain. Scale varies, so there is no scale bar.\nData: MODIS MOD13Q1 v061 NDVI, 250 m, Jul–Oct means\n2001–2025. Trend: Sen's slope; significance: Mann-Kendall,\np < 0.05. Boundaries: FAO GAUL 2015."+PRJ.replace(' (8.5°E; 6°N, 12°N)','')); p.save('MG03_Map4_StateScorecard_3D')
# ---------------------------------------------------------------- Lake Chad
from shapely.geometry import box
U='EPSG:32633'; ll=gpd.GeoSeries([box(12.8,12.2,15.8,14.6).segmentize(.05)],crs=4326).to_crs(U).iloc[0]; LX0,LY0,LX1,LY1=ll.bounds; bd=gpd.read_file(D+'borders.geojson').to_crs(U); bl=bd.boundary.buffer(450).intersection(ll.buffer(-900)); bl=bl[~bl.is_empty]
def lake_ground(s,bw=None):
    F=s.F; inn=F.mask(gpd.GeoDataFrame(geometry=[ll],crs=U))>0; g=np.where(inn[...,None],rgb('#EADFC6'),rgb('#FBFAF6')); q=bl if bw is None else bd.boundary.buffer(bw).intersection(ll.buffer(-900)); q=q[~q.is_empty]; g[F.mask(gpd.GeoDataFrame(geometry=q,crs=U))>0]=rgb('#c0392b'); return g,inn
def lake_lab(s,a,hz,fs=8.6):
    F=s.F
    for n,lo,la in [("NIGER",13.15,14.45),("CHAD",15.35,13.75),("NIGERIA",13.15,12.45),("CAMEROON",14.55,12.32)]: x,y=F.f(lo,la); s.text(a,x,y,0,n,11,c='#6d6452',w='bold',h=2)
    for n,lo,la in [("Bol",14.71,13.46),("Baga Sola",14.32,13.53),("Bosso",13.31,13.70),("N'Guigmi",13.11,14.25),("Kukawa",13.56,12.93),("Monguno",13.61,12.67),("Ngouboua",14.02,13.42),("Doro Gowon",14.07,13.10)]:
        x,y=F.f(lo,la); X1,Y1=s.to_page(x,y,hz(x,y)); a.plot(X1,Y1,'o',ms=4,mfc='white',mec='#222',mew=.9,zorder=14); a.text(X1+2600,Y1+2600,n,fontsize=fs,color='#111',path_effects=halo(2.4),zorder=15)
def nth(a): a.annotate('',xy=(.955,.135),xytext=(.955,.06),xycoords='axes fraction',arrowprops=dict(arrowstyle='-|>,head_width=.35,head_length=.7',color=INK,lw=2)); a.text(.955,.14,'N',transform=a.transAxes,ha='center',va='bottom',fontsize=11,weight='bold',color=INK)
def lake(name,title,sub,layer,colf,minv,vmax,ZL,leg,credit):
    s=Scene((LX0+LX1)/2,(LY0+LY1)/2+9000,(LX1-LX0),9.3,7.35,crs=U); F=s.F; g,inn=lake_ground(s); ids,cx,cy,nx,_=hexgrid(F,10,ll); v=layer(F); z=np.nan_to_num(zonal(ids,v,len(cx),inn)); wet=abs(z)>=minv; ids2=np.where(np.concatenate([[False],wet])[ids],ids,0); print(name,'max',z.max(),'min',z.min(),'mean',z.mean(),'raster',np.nanmean(v[inn]))
    hv=np.where(wet,abs(z)/vmax*ZL,0); img=paint(s,ids2,z,colf(z),hv,g,nx); p=Page(title,sub); a=s.axes(p,img,.6,.6); lake_lab(s,a,lambda x,y:(lambda i:hv[i-1] if i else 0)(ids2[int((F.ext[3]-y)/F.px),int((x-F.ext[0])/F.px)])); nth(a); leg(p,s,z)
    p.cred(X,.62,VIEW+credit+'\nProjection: WGS 1984 UTM Zone 33N (EPSG:32633).\n'+AUTH); p.save(name)
GSW='Data: EC JRC / Google Global Surface Water v1.4 (Pekel et al., 2016),\nprocessed in Google Earth Engine.'
if on('m12'):
    def L12(F):
        gn=F.warp(D+'trans.tif','average',valid=None) if False else None
        with rasterio.open(D+'trans.tif') as r: t=r.read(1); tr,crs=r.transform,r.crs
        d=(np.isin(t,[2,5,7]).astype('f4')-np.isin(t,[3,6,8]).astype('f4'))*100; o=np.full((F.H,F.W),np.nan,'f4'); km=9e-4; print('gained km2',np.isin(t,[2,5,7]).sum()*km,'lost',np.isin(t,[3,6,8]).sum()*km); L12.g,L12.l=np.isin(t,[2,5,7]).sum()*km,np.isin(t,[3,6,8]).sum()*km
        reproject(d,o,src_transform=tr,src_crs=crs,dst_transform=F.tr,dst_crs=F.crs,dst_nodata=np.nan,resampling=Resampling.average); return o
    B=[-101,-50,-25,-10,-2,2,10,25,50,101]; CL=["#8c1c13","#c8452f","#e88a6a","#f6c9b3","#f1ece0","#cdebc5","#84cfa0","#36a583","#0c6b58"]; LB=["Lost over 50%","Lost 25–50%","Lost 10–25%","Lost 2–10%","Balanced (±2%)","Gained 2–10%","Gained 10–25%","Gained 25–50%","Gained over 50%"]
    def lg(p,s,z):
        y=swl(p,7.72,'Net change, share of hexagon',list(zip(CL[::-1],LB[::-1])),.245); p.line(X,y,'#c0392b',1.4,'Country border'); y-=.38
        key(p,s,X,y,'What the height means',[60,20,20,80],[CL[0],CL[2],CL[6],CL[8]],['−60%','−20%','+20%','+80%'],f'Height = size of the net change. Green gained\nwater, red lost it, between the first and last years.\n\nGained: new permanent, new seasonal, or seasonal\nthat became permanent. The record starts in the\n1980s drought, so most of the basin shows a gain.',22000,100)
    lake('MG01_Map2_Transition_3D','Lake Chad: Where Water Was Gained and Lost','Area that gained water minus area that lost it, first vs last year, 1984–2021, per 10 km² hexagon',L12,lambda z:classes(z,B,CL),1.,100,22000,lg,GSW)
if on('m14'):
    CM=LinearSegmentedColormap.from_list('y',["#ffffcc","#a1dab4","#41b6c4","#2c7fb8","#253494"])
    def lg(p,s,z):
        y=bar(p,7.72,'Water frequency in 2025 (%)',CM,0,100,[0,25,50,75,100],['0','25','50','75','100']); p.line(X,y,'#c0392b',1.4,'Country border'); y-=.4
        key(p,s,X,y,'What the height means',[10,40,70,100],[CM(q)[:3] for q in (.1,.4,.7,1.)],['10%','40%','70%','100%'],'Height and colour both show how often clear Landsat\nviews saw water in 2025, averaged over each hexagon.\n\nPermanent water (seen in 75% or more of views)\ncovered 6,443 km² and seasonal water (25–75%)\n1,784 km². 2025 uses a different method from the\n1984–2021 maps, and can miss water under reeds.',25000,100)
    lake('MG01_Map4_Frequency2025_3D','Lake Chad in 2025','Share of clear Landsat 8/9 observations that saw water in 2025, per 10 km² hexagon',lambda F:F.warp(D+'freq.tif','average',valid=lambda q:q<=100),lambda z:CM(z/100)[:,:3],.5,100,25000,lg,'Data: USGS Landsat 8/9 Collection 2 Level-2, 399 scenes,\nMNDWI > 0, processed in Google Earth Engine.')
if on('m13'):
    from scipy import ndimage as ndi
    YRS=[1985,2000,2010,2021,2025]; CO=['#08306b','#2171b5','#5aa3d6','#8fc7e8','#f08030']; AR=[1433.3,4604.2,3121.6,5837.6,8226.8]
    p=Page("Lake Chad's Shifting Shoreline",'Water extent in five years, 1985–2025 · each raised slab is the area under water in that year'); pw,ph=4.22,3.62
    pos=[(.5,4.5),(4.89,4.5),(9.28,4.5),(.5,.55),(4.89,.55)]
    with rasterio.open(D+'epochs.tif') as r: E5=r.read(); tr,crs=r.transform,r.crs
    for i,(yr,c,ar) in enumerate(zip(YRS,CO,AR)):
        s=Scene((LX0+LX1)/2,(LY0+LY1)/2+4000,(LX1-LX0),pw,ph,crs=U,k=2); F=s.F; g,inn=lake_ground(s,700)
        w=E5[i]==1; lb,n=ndi.label(w); sz=np.bincount(lb.ravel()); w=w&(sz[lb]*.0081>=1.); print(yr,'raster km2',(E5[i]==1).sum()*.0081,'shown',w.sum()*.0081,'table',ar)
        o=np.zeros((F.H,F.W),'f4'); reproject(w.astype('f4'),o,src_transform=tr,src_crs=crs,dst_transform=F.tr,dst_crs=F.crs,resampling=Resampling.average if F.px>90 else Resampling.bilinear); ids=((o>.5)&inn).astype('i4')
        img=paint(s,ids,np.array([1.]),np.array([rgb(c)]),np.array([3200.]),g); a=s.axes(p,img,*pos[i])
        a.text(.035,.955,str(yr),transform=a.transAxes,fontsize=17,weight='bold',color=INK,va='top',path_effects=halo(3)); a.text(.965,.945,f'{ar:,.0f} km²',transform=a.transAxes,fontsize=11,weight='semibold',color=INK,va='top',ha='right',path_effects=halo(3))
        if yr==1985: a.text(.035,.035,'Large data gaps this year:\nnot a true total',transform=a.transAxes,fontsize=7.8,color='#8c1c13',weight='semibold',va='bottom',path_effects=halo(2.4))
        if yr==2025: a.text(.035,.035,'Different method (Landsat MNDWI)',transform=a.transAxes,fontsize=7.8,color='#8c4a12',weight='semibold',va='bottom',path_effects=halo(2.4))
        if i==0:
            for n_,lo,la in [('NIGER',13.3,14.4),('CHAD',15.3,13.9),('NIGERIA',13.25,12.45),('CAMEROON',14.5,12.32)]: x,y=F.f(lo,la); s.text(a,x,y,0,n_,6.6,c='#6d6452',w='bold',h=1.6)
        a.annotate('',xy=(.94,.13),xytext=(.94,.055),xycoords='axes fraction',arrowprops=dict(arrowstyle='-|>,head_width=.2,head_length=.4',color=INK,lw=1.3)); a.text(.94,.135,'N',transform=a.transAxes,ha='center',va='bottom',fontsize=8,weight='bold',color=INK)
    X_=9.32; p.head(X_,3.98,'How to read this'); p.para(X_,3.78,'Every panel shows the same ground. All slabs are the same\nheight; only their outline and area change.\n\nWater covered 4,604 km² in 2000, 3,122 km² in 2010 and\n5,838 km² in 2021. The 2025 extent reaches furthest into the\nnorthern pool. 1985 has large data gaps and 2025 uses another\nmethod, so do not compare either directly with the rest.',9.4)
    p.line(X_,1.76,'#c0392b',1.4,'Country border')
    p.cred(X_,.5,'3D view tilted 40° from vertical, looking north; no scale bar.\nWater patches under 1 km² are not drawn; km² figures include them.\nData: EC JRC / Google Global Surface Water v1.4 (Pekel et al., 2016);\nUSGS Landsat 8/9 Collection 2 Level-2. Drawn at 90 m.\nProjection: WGS 1984 UTM Zone 33N (EPSG:32633).\n'+AUTH); p.save('MG01_Map3_Shoreline_3D')
# ---------------------------------------------------------------- cities
U2='EPSG:32632'; EP=[1975,1980,1985,1990,1995,2000,2005,2010,2015,2020,2025,2030]; EC=['#3b0f4f','#5c1a6b','#7f2a7a','#a3307b','#c43c6e','#e05a5a','#ef7f45','#f6a73a','#f9cd4a','#fbe98a','#9fc0dc','#5d8fbd']
CT=[('Abuja','Abuja',7.4951,9.0579,'MG07_Map2_Abuja_3D','Abuja: A Capital Built in a Generation'),('Kano','Kano',8.5920,12.0022,'MG07_Map3_Kano_3D','Kano: The Old City Spreads Out'),('PortHarcourt','Port Harcourt',7.0498,4.8156,'MG07_Map4_PortHarcourt_3D','Port Harcourt: Growth Between the Creeks'),('Onitsha','Onitsha',6.7850,6.1413,'MG07_Map5_Onitsha_3D','Onitsha: A Ring of Towns Fills In')]
tb=pd.read_csv(REPO+'G1-7_CityGrowth/results_built_area_by_epoch.csv'); bk=lambda c,y:float(tb[(tb.city==c)&(tb.year==y)].built_km2.iloc[0]); su=st.to_crs(U2); ZC=4300.
def city(k,lo,la,wi,hi,kk,area=.25,shift=1500):
    from shapely.geometry import Point
    x,y=Transformer.from_crs(4326,U2,always_xy=True).transform(lo,la); s=Scene(x,y+shift,63500,wi,hi,crs=U2,k=kk); F=s.F; ci=Point(x,y).buffer(30000,quad_segs=64); inn=F.mask(gpd.GeoDataFrame(geometry=[ci],crs=U2))>0
    g=np.where(inn[...,None],rgb('#E9E6DE'),rgb('#FBFAF7')); ln=su.boundary.buffer(110).intersection(ci); ln=ln[~ln.is_empty]
    if len(ln): g[F.mask(gpd.GeoDataFrame(geometry=ln,crs=U2))>0]=rgb('#6f777d')
    rg=F.mask(gpd.GeoDataFrame(geometry=[ci.boundary.buffer(90)],crs=U2))>0; g[rg]=rgb('#33393e')
    ids,cx,cy,nx,_=hexgrid(F,area,ci); e=np.nan_to_num(F.warp(D+f'fb_{k}.tif','nearest')).astype(int); m=(ids>0)&inn; n=len(cx); tot=np.bincount(ids[m],minlength=n+1)[1:]; cnt=np.stack([np.bincount(ids[m&(e==q)],minlength=n+1)[1:] for q in EP]); share=cnt.sum(0)/np.maximum(tot,1); dom=cnt.argmax(0)
    wet=share>=.04; ids2=np.where(np.concatenate([[False],wet])[ids],ids,0); z=np.where(wet,share*ZC,0); img=paint(s,ids2,z,np.array([rgb(c) for c in EC])[dom],z,g,nx)
    print(k,'hexes',n,'built share hex mean',share.mean(),'raster',(e[inn]>0).mean(),'below 4%:',100*share[~wet].sum()/share.sum(),'% of built'); return s,img,x,y,z,ids2
CRC='Data: JRC GHSL P2023A GHS-BUILT-S (100 m), processed in Google\nEarth Engine. Built = at least 1,000 m² per 100 m cell. 2025 and 2030\nare GHSL projections. Boundaries: FAO GAUL 2015.\nProjection: WGS 1984 UTM Zone 32N (EPSG:32632).\n'+AUTH
def epl(p,keys,y=7.72):
    cn={q:0 for q in EP}
    for k in keys:
        a_=rasterio.open(D+f'fb_{k}.tif').read(1)
        for q in EP: cn[q]+=(a_==q).sum()
    T=sum(cn.values()); return swl(p,y,'Main period first built (colour)',[(c,f"{'1975 or earlier' if q==1975 else q}{' (modelled)' if q>=2025 else ''}  ({100*cn[q]/T:.1f}% of built cells)") for q,c in zip(EP,EC)],.205)
def ckey(p,s,y,note): key(p,s,X,y,'What the height means',[.25,.5,.75,1.],['#c9cdd0']*4,['25%','50%','75%','100%'],note,ZC,1.)
TX={'Abuja':lambda:f"Abuja grew from {bk('Abuja',1975):.0f} km² of built-up land in 1975 to\n{bk('Abuja',2020):.0f} km² in 2020. The fastest growth came in\n2000–2005, when {bk('Abuja',2005)-bk('Abuja',2000):.0f} km² was added.",'Kano':lambda:f"Kano grew from {bk('Kano',1975):.0f} km² in 1975 to {bk('Kano',2020):.0f} km² in 2020,\nringing the old city and filling in the villages\naround it.",'PortHarcourt':lambda:f"Port Harcourt grew from {bk('PortHarcourt',1975):.0f} km² in 1975 to {bk('PortHarcourt',2020):.0f} km²\nin 2020, north and east on drier land; the creeks to\nthe south stay largely unbuilt.",'Onitsha':lambda:f"The ring around Onitsha holds the most built land of\nthe four cities: {bk('Onitsha',2020):.0f} km² in 2020, with {bk('Onitsha',1975):.0f} km²\nalready there in 1975."}
for k,l,lo,la,nm_,ti in CT:
    if on('m7') or on(k):
        s,img,x,y,z,i2=city(k,lo,la,9.3,7.35,1.5); p=Page(ti,f'{l} · how much is built and when it was first built, 1975–2030, within 30 km of the centre'); a=s.axes(p,img,.6,.6); nth(a); F=s.F; i=i2[int((F.ext[3]-y)/F.px),int((x-F.ext[0])/F.px)]; X1,Y1=s.to_page(x,y,z[i-1] if i else 0); a.plot([X1,X1],[Y1,Y1+5200],c=INK,lw=1.1,zorder=14); a.plot(X1,Y1,'o',ms=4,mfc='white',mec=INK,zorder=14.1); a.text(X1,Y1+5300,f'{l} centre',fontsize=10.5,weight='bold',color=INK,ha='center',va='bottom',path_effects=halo(3),zorder=15)
        y_=epl(p,[k])-.12; ckey(p,s,y_,'Height = share of each 0.25 km² hexagon built by 2030\n(projected). Colour = when most of it was first built.\n\n'+TX[k]()); p.cred(X,.62,'3D view tilted 40° from vertical, looking north; low sun from the NW.\nScale varies with height, so there is no scale bar. Ring = 30 km.\n'+CRC); p.save(nm_)
if on('m71'):
    p=Page("How Nigeria's Cities Grew",'How much is built and when it was first built, 1975–2030, within 30 km of four city centres')
    for (k,l,lo,la,_,_2),(px_,py_) in zip(CT,[(.55,4.42),(5.27,4.42),(.55,.62),(5.27,.62)]):
        s,img,*r=city(k,lo,la,4.62,3.68,2.,.36,800); a=s.axes(p,img,px_,py_); a.text(.025,.965,l,transform=a.transAxes,fontsize=14,weight='bold',color=INK,va='top',path_effects=halo(3)); a.text(.025,.875,f'{bk(k,1975):.0f} → {bk(k,2020):.0f} km²\n1975–2020',transform=a.transAxes,fontsize=8.6,color=GREY,va='top',linespacing=1.3,path_effects=halo(3))
        a.annotate('',xy=(.955,.13),xytext=(.955,.055),xycoords='axes fraction',arrowprops=dict(arrowstyle='-|>,head_width=.25,head_length=.5',color=INK,lw=1.5)); a.text(.955,.135,'N',transform=a.transAxes,ha='center',va='bottom',fontsize=9,weight='bold',color=INK)
    y_=epl(p,[c[0] for c in CT])-.12; ckey(p,s,y_,f"Height = share of each hexagon that is built (2030,\nincluding the projection). Colour = when most of it\nwas first built.\n\nAbuja's built-up land grew {bk('Abuja',2020)/bk('Abuja',1975):.1f}× from 1975 to 2020,\nKano {bk('Kano',2020)/bk('Kano',1975):.1f}×, Port Harcourt {bk('PortHarcourt',2020)/bk('PortHarcourt',1975):.1f}× and Onitsha {bk('Onitsha',2020)/bk('Onitsha',1975):.1f}×."); p.cred(X,.62,'3D view tilted 40° from vertical, looking north; low sun from the NW.\nAll four panels share one scale and height. Ring = 30 km.\n'+CRC); p.save('MG07_Map1_FourCities_3D')
if on('m82'):
    with rasterio.open(D+'ph10.tif') as r: b=r.bounds; T10=r.read(1)
    CLS=[(50,'Built-up','#e0584f'),(10,'Tree cover','#3f8a4a'),(30,'Grassland','#e9e08a'),(95,'Mangroves','#4fd39a'),(80,'Water','#3f86c8'),(60,'Bare land','#cfcbc4'),(40,'Cropland','#eab9ec'),(90,'Wetland','#4fb0b3'),(20,'Shrubland','#f2c766')]
    bx=box(b.left+150,b.bottom+150,b.right-150,b.top-150); s=Scene((b.left+b.right)/2,(b.bottom+b.top)/2+1500,(b.right-b.left)*1.03,9.3,7.35,crs=U2); F=s.F; v=np.nan_to_num(F.warp(D+'ph10.tif','nearest')).astype(int); inn=F.mask(gpd.GeoDataFrame(geometry=[bx],crs=U2))>0; ids,cx,cy,nx,_=hexgrid(F,.1,bx); m=(ids>0)&inn&(v>0); n=len(cx); tot=np.bincount(ids[m],minlength=n+1)[1:]
    cnt=np.stack([np.bincount(ids[m&(v==c)],minlength=n+1)[1:] for c,_,_ in CLS])/np.maximum(tot,1); bu=cnt[0]; dom=cnt.argmax(0); cc=np.array([rgb(c) for *_,c in CLS]); print('m82 built hex mean',bu.mean(),'raster',(T10==50).mean()); g=np.where(inn[...,None],rgb('#EDEAE2'),rgb('#FBFAF7')); ZP=2600.
    img=paint(s,ids,bu,cc[dom],np.maximum(bu,.0)*ZP,g,nx); p=Page('Port Harcourt at 10 m','Land cover, 2021, and how built-up each 0.1 km² hexagon is · 40 × 40 km window · ESA WorldCover'); a=s.axes(p,img,.6,.6); nth(a)
    x,y=F.f(7.0498,4.8156); i=ids[int((F.ext[3]-y)/F.px),int((x-F.ext[0])/F.px)]; X1,Y1=s.to_page(x,y,bu[i-1]*ZP); a.plot([X1,X1],[Y1,Y1+3300],c=INK,lw=1.1,zorder=14); a.text(X1,Y1+3400,'Port Harcourt centre',fontsize=10.5,weight='bold',color=INK,ha='center',va='bottom',path_effects=halo(3),zorder=15)
    km={c:(T10==c).sum()*1e-4 for c,_,_ in CLS}; print(km); y_=swl(p,7.72,'Main land cover (colour)',[(c,f'{l}  ({km[q]:,.0f} km²)' if km[q]>=1 else f'{l}  (under 1 km²)') for q,l,c in CLS],.25)-.12
    key(p,s,X,y_,'What the height means',[.25,.5,.75,1.],['#e0584f']*4,['25%','50%','75%','100%'],f'Height = share of the hexagon that is built-up.\nColour = its largest land-cover class.\n\nMangroves ({km[95]:,.0f} km²) and tree cover ({km[10]:,.0f} km²) still\nexceed built-up land ({km[50]:,.0f} km²). The city spreads\nnorth and east, away from the tidal creeks. Areas in\nthe legend come from the original 10 m pixels.',ZP,1.); a.add_patch(__import__('matplotlib.patches',fromlist=['x']).FancyBboxPatch((.925,.045),.06,.15,transform=a.transAxes,boxstyle='round,pad=0.003',fc='white',ec='none',alpha=.85,zorder=2)); p.cred(X,.62,VIEW+'Data: ESA WorldCover v200 (2021, 10 m), processed in Google Earth\nEngine. Projection: WGS 1984 UTM Zone 32N (EPSG:32632).\n'+AUTH); p.save('MG08_Map2_PortHarcourt10m_3D')
