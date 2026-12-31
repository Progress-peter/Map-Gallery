import sys
from gallery import *
F=national(); S=np.load('shade_nat.npy'); E=np.load('dem_nat.npy'); SF=relief(E,F.px,faint=True)
st=rd('states'); SR=1-(1-S)*.8; pt=PATCH(S,F); ptf=PATCH(SF,F); X=10.32
REL='Relief: Copernicus DEM GLO-30, averaged to about 500 m; sun from\nthe NW (315°). Heights exaggerated in the shading so landforms show.\n'
PRJ='\nProjection: Albers Equal Area (8.5°E; 6°N, 12°N), WGS 1984.\n'+AUTH
def fillna(a):
    z=np.isnan(a).astype('u1'); _,l=cv2.distanceTransformWithLabels(z,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t=np.zeros(l.max()+1,'f4'); t[l[z==0]]=a[z==0]; return t[l]
def classes(v,b,c): i=np.digitize(v,b[1:-1]); return np.array([rgb(q) for q in c])[i]
def nat(name,title,sub,fill,shade,legend,note,data,labels=None,top=None,states=True,stc='#3d4850'):
    p=Page(title,sub); img,m=compose(F,fill,shade,ng,nb,top=top); a=mapax(p,F,img,.78,.62)
    nb.boundary.plot(ax=a,color='#b5afa3',lw=.6,zorder=3,aspect=None)
    if states: st.boundary.plot(ax=a,color=stc,lw=.45,alpha=.75,zorder=5,aspect=None)
    ng.boundary.plot(ax=a,color=INK,lw=1.1,zorder=8,aspect=None); a.set_xlim(F.ext[0],F.ext[2]); a.set_ylim(F.ext[1],F.ext[3]); a.set_xlabel('');a.set_ylabel('')
    context_labels(a,F); north(a); scale(a,300,3,.665,.035)
    if labels: labels(a)
    y=legend(p,7.72); p.para(X,y-.12,note); p.cred(X,.62,REL+data+PRJ); p.save(name)
def leg(title,items,patch,step=.285):
    def f(p,y):
        p.head(X,y,title); y-=.32
        for c,t in items: p.sw(X,y,c,t,patch); y-=step
        return y
    return f
which=sys.argv[1:]
on=lambda k:not which or k in which
# ---------------------------------------------------------------- rainfall
RB=[-1e9,500,750,1000,1250,1500,2000,2500,3000,1e9]; RC=["#F7FBFF","#DEEBF7","#C6DBEF","#9ECAE1","#6BAED6","#4292C6","#2171B5","#08519C","#08306B"]
RL=["Under 500","500–750","750–1,000","1,000–1,250","1,250–1,500","1,500–2,000","2,000–2,500","2,500–3,000","Over 3,000"]
CH='Data: CHIRPS v2.0 daily rainfall (0.05°), UCSB Climate Hazards Center,\nprocessed in Google Earth Engine. Display only: resampled to 1 km\n(bilinear). Boundaries: FAO GAUL 2015 (level 1).'
def rain(f):
    v=F.warp(D+f+'.tif','bilinear'); return classes(fillna(v),RB,LRC)
LRC=[tuple(rgb(c)+(1-rgb(c))*w) for c,w in zip(RC,[0,0,0,.05,.08,.1,.12,.16,.18])]   # lighten the darkest classes so terrain stays visible
rs=pd.read_csv(REPO+'G1-5_Rainfall/results_rain_by_state.csv').rename(columns={'state':'ADM1_NAME','clim_1991_2020_mm':'clim_mm'}).set_index('ADM1_NAME')
if on('5'): nat('MG05_Map1_RainfallClimatology_Relief',"Nigeria's Rainfall Gradient",'Average annual rainfall, 1991–2020 (mm per year), over shaded relief',rain('clim'),SR,leg('Rainfall (mm/yr)',list(zip(LRC,RL)),pt),
 f"Rain falls nearly six times as heavily on the coast as\nin the far north: Bayelsa averages {rs.clim_mm['Bayelsa']:,.0f} mm a year,\nYobe {rs.clim_mm['Yobe']:,.0f} mm. Nigeria's average is 1,233 mm.",CH)
if on('6'): nat('MG05_Map2_Rainfall2025_Relief','Rainfall in 2025','Total rainfall, January–December 2025 (mm), over shaded relief',rain('tgt'),SR,leg('Rainfall (mm)',list(zip(LRC,RL)),pt),
 'Nigeria averaged 1,197 mm of rain in 2025, against a\n1991–2020 normal of 1,233 mm.\n\nSame classes, light and relief as the normal map, so\nthe two can be compared side by side.',CH)
# ---------------------------------------------------------------- peak burn month
if on('9'):
    pm=np.nan_to_num(F.warp(D+'peak.tif','nearest')).astype(int); LANDC='#e9e7e2'
    mo=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]; mc=["#a50026","#7b3294","#c2a5cf","#d9d0c1","#c3ccd1","#a9c3d6","#8db5d3","#6fa3cb","#4f86b8","#ffe08a","#fdae61","#f46d43"]
    share=[50.7,13.6,2.6,.4,.2,.1,.1,0,.5,5.8,8.6,17.3]; pal=np.array([rgb(LANDC)]+[rgb(c) for c in mc])
    x=pm[F.mask(ng)>0]; x=x[x>0]; print('peak month share check: Jan %.1f  Dec-Feb %.1f'%(100*(x==1).mean(),100*np.isin(x,[12,1,2]).mean()))
    it=[(mc[i],f'{mo[i]}  ({share[i]:.1f}% of burned area)' if share[i]>=.1 else f'{mo[i]}  (<0.1% of burned area)') for i in [9,10,11,0,1,2,3,4,5,6,7,8]]+[(LANDC,'No burn detected')]
    def l9(a): lab(a,F,4.42,10.0,'Niger valley',11,rot=-72,c='#123a5c',h=3); lab(a,F,8.75,7.98,'Benue valley',11,rot=5,c='#123a5c',h=3)
    nat('MG04_Map2_PeakBurnMonth_Relief','When Nigeria Burns','Peak burn month, 2001–2025 · the calendar month with the most burn detections',pal[pm],SF,leg('Peak month',it,ptf,.27),
     'January is the peak month on 50.7% of burned land;\nDecember–February together cover 81.6%. Burning\nfollows the harmattan dry season. The far northeast\npeaks earliest, in October–November.','Data: MODIS MCD64A1 v6.1 burned area (500 m), NASA LP DAAC,\nprocessed in Google Earth Engine.\nBoundaries: FAO GAUL 2015 (level 1).',l9)
# ---------------------------------------------------------------- land cover
if on('17'):
    wc=np.nan_to_num(F.warp(D+'wc300.tif','nearest',nod=0)).astype(int); lg=pd.read_csv(REPO+'G1-8_LandCover/results_legend.csv')
    soft={10:'#3f8a4a',20:'#f2c766',30:'#f3ec9a',40:'#eab9ec',50:'#e0584f',60:'#cfcbc4',70:'#f0f0f0',80:'#1f6fbf',90:'#4fb0b3',95:'#4fd39a',100:'#fae6a0'}
    pal=np.ones((101,3)); 
    for c,v in soft.items(): pal[c]=rgb(v)
    w2=fillna(np.where(wc>0,wc,np.nan)).astype(int)
    t=pd.read_csv(REPO+'G1-8_LandCover/results_landcover_by_state.csv'); K=[f'c{c}' for c in lg.code]; n=t[K].sum(); n=100*n/n.sum(); P=lambda c:(lambda v:'0%' if v==0 else '<0.1%' if v<.1 else f'{v:.1f}%')(n[f'c{c}'])
    x=w2[F.mask(ng)>0]; print('land cover displayed %',{c:round(100*(x==c).mean(),1) for c in soft},'\n table %',n.round(1).to_dict())
    it=[(soft[c],f'{q}  ({P(c)} of land)') for c,q in zip(lg.code,lg.name) if n[f'c{c}']>1e-4]
    nat('MG08_Map1_NationalLandCover_Relief',"Nigeria's Land Cover in Relief",'Land cover, 2021 · ESA WorldCover classes over shaded relief',pal[w2],S,leg('Land cover 2021',it,pt),
     f'Cropland covers {n.c40:.1f}% of Nigeria, grassland\n{n.c30:.1f}% and tree cover {n.c10:.1f}%; built-up land is\n{n.c50:.1f}%.\n\nPercentages are measured at the original 10 m.\nThe map shows a coarser version of the same data.','Data: ESA WorldCover v200 (2021, 10 m), processed in Google Earth\nEngine; national view downsampled to 300 m for print.\nBoundaries: FAO GAUL 2015 (level 1).',top=(w2==80,rgb(soft[80])),stc='#4b4f52')
# ---------------------------------------------------------------- Sahel
if on('11') or on('12') or on('m32'):
    s10=rd('s10'); x0,y0,x1,y1=s10.total_bounds; G=Frame((x0+x1)/2,(y0+y1)/2,(x1-x0)*1.05,12.55,5.22); Eg=np.nan_to_num(G.warp('dem_240m.tif','average')); in10=G.mask(s10)>0
    NOTE='MODIS MOD13Q1 v061 NDVI, 250 m, Jul–Oct means 2001–2025\n(QA ≤ 1), shown at 1 km. {}\nRelief: Copernicus DEM GLO-30, sun from the NW (315°),\nheights exaggerated. Boundaries: FAO GAUL 2015.\nProjection: Albers Equal Area (8.5°E; 6°N, 12°N), WGS 1984.\n'+AUTH
    def sahel(name,title,sub,fill,shade,legf,notes,data):
        p=Page(title,sub); f=np.where(in10[...,None],fill,rgb('#e4e1d9')); shd=np.where(in10[...,None],shade,1-(1-shade/.84)*.35); img,m=compose(G,f,np.clip(shd,0,1),ng,nb); a=mapax(p,G,img,.72,2.72,(2,1))
        nb.boundary.plot(ax=a,color='#b5afa3',lw=.6,zorder=3,aspect=None); st.boundary.plot(ax=a,color='white',lw=.6,zorder=4,aspect=None); s10.boundary.plot(ax=a,color='#2b2b2b',lw=.9,zorder=6,aspect=None); ng.boundary.plot(ax=a,color=INK,lw=1.2,zorder=8,aspect=None)
        a.set_xlim(G.ext[0],G.ext[2]); a.set_ylim(G.ext[1],G.ext[3]); a.set_xlabel('');a.set_ylabel('')
        for t,x,y in [('NIGER',8.5,13.55),('CHAD',14.55,13.05),('CAMEROON',13.95,9.95),('BENIN',3.47,10.45)]: lab(a,G,x,y,t,9,c='#8a857a',st='normal',w='medium',h=0)
        for _,r in s10.iterrows(): c=r.geometry.representative_point(); a.text(c.x,c.y,r.ADM1_NAME.upper(),fontsize=9,weight='semibold',color=INK,ha='center',va='center',path_effects=halo(2.8),zorder=15)
        north(a,.975,.13,.075); scale(a,200,2,.775,.05); legf(p,2.12)
        p.head(5.0,2.12,'Key findings'); p.para(5.0,1.92,notes,9.3); p.cred(9.55,.42,NOTE.format(data)); p.save(name)
    if on('11'):
        SB=[-1,-.04,-.02,-.01,.01,.02,.04,1]; SC=["#8c510a","#d8b365","#f1dfb6","#f4f2ea","#c7eae5","#5ab4ac","#01665e"]; SL=["< −0.04  strong browning","−0.04 to −0.02","−0.02 to −0.01","−0.01 to +0.01  stable","+0.01 to +0.02","+0.02 to +0.04","> +0.04  strong greening"]
        v=G.warp(D+'slope.tif','bilinear',valid=lambda q:q>-9000); print('Sahel mean slope',np.nanmean(v[in10]),'(orig 0.0119)','missing share',np.isnan(v[in10]).mean())
        fil=classes(np.nan_to_num(v,nan=0),SB,SC); fil[np.isnan(v)]=rgb('#cfd6da'); sh=relief(Eg,G.px,faint=True)
        def lf(p,y):
            p.head(.72,y,"NDVI change per decade (Sen's slope)"); y-=.27
            for c,t in zip(SC,SL): p.sw(.72,y,c,t,fs=9.2,h=.17); y-=.215
        sahel('MG03_Map1_NDVITrend_Relief','Is the Sahel Greening or Browning?','Change in growing-season greenness (NDVI) per decade, northern Nigeria, 2001–2025, over faint relief',fil,sh,lf,
         'Across the 10 states, greenness rose by an average\nof +0.012 NDVI per decade. Borno (+0.030), Katsina\n(+0.030) and Zamfara (+0.029) greened fastest.\nGombe (−0.020), Kebbi (−0.015) and Bauchi (−0.009)\nare the only states with a net decline.',"Trend: Sen's slope × 10.\nPixels need ≥ 20 of 25 valid years; grey = too few.")
    if on('12'):
        MC=["#c8a46a","#dcc98e","#e8e3a2","#b9d98a","#78bf6a","#35944a","#0d6a33"]; cm=LinearSegmentedColormap.from_list('n',[tuple(rgb(c)+(1-rgb(c))*.12) for c in MC])
        v=G.warp(D+'ndvi.tif','bilinear',valid=lambda q:q>-9000); print('Sahel mean NDVI',np.nanmean(v[in10]),'(orig 0.50)'); fil=cm(np.clip((np.nan_to_num(v,nan=.4)-.1)/.6,0,1))[...,:3]; fil[np.isnan(v)]=rgb('#cfd6da')
        def lf(p,y):
            p.head(.72,y,'Mean Jul–Oct NDVI, 2001–2025'); a=p.axes(.72,y-.55,3.5,.27); a.imshow(np.linspace(0,1,512)[None],cmap=cm,aspect='auto',extent=(.1,.7,0,1)); a.set_yticks([]); a.set_xticks([.1,.3,.5,.7]); a.tick_params(labelsize=9,length=2.5,labelcolor='#333')
            p.T(.72,y-1.02,'Sparse / bare',fontsize=9,color=GREY); p.T(4.22,y-1.02,'Dense vegetation',fontsize=9,color=GREY,ha='right'); p.sw(.72,y-1.36,'#cfd6da','No data (water or too few images)',fs=9)
        sahel('MG03_Map3_MeanNDVI_Relief','The Baseline: How Green Is the North in the Rains?','Long-term mean growing-season NDVI (July–October), 2001–2025, over shaded relief',fil,relief(Eg,G.px),lf,
         'Average July–October NDVI across the study area is\n0.50. Greenness falls from the Guinea savanna in the\nsouth towards the Sahel edge in the far north. Read\nthe trend maps against this baseline: a +0.03 change\nmatters more where NDVI is low.','')
    if on('m32'):
        tc=G.warp(D+'tclass.tif','nearest',nod=-128); KC={1:"#2f8f6b",-1:"#b0702a",0:"#e4e2dc"}; w=np.nan_to_num(tc).astype(int); fil=np.array([rgb(KC[-1]),rgb(KC[0]),rgb(KC[1])])[w+1]; x=w[in10]; tt=pd.read_csv(REPO+'G1-3_SahelTrend/results_trend_by_state.csv').set_index('ADM1_NAME'); print('m32 map green/brown %',100*(x==1).mean(),100*(x==-1).mean(),'(orig 38.2 / 16.4)')
        def lf(p,y):
            p.head(.72,y,'Trend in growing-season NDVI'); y-=.3
            for c,t in [(KC[1],'Significant greening  (38.2% of area)'),(KC[-1],'Significant browning  (16.4% of area)'),(KC[0],'No significant trend')]: p.sw(.72,y,c,t,fs=9.4,h=.19); y-=.27
        sahel('MG03_Map2_TrendClass_Relief','Where the Change Is Statistically Real','Pixels whose 2001–2025 greenness trend passes a Mann-Kendall test (p < 0.05), over shaded relief',fil,relief(Eg,G.px,z=.7),lf,
         f"Only trends unlikely to be chance are coloured. More\nthan a third of the area is significantly greener than\nin 2001. Katsina greened most ({tt.pct_green['Katsina']:.1f}% of its area).\nBrowning clusters in the south: Kebbi ({tt.pct_brown['Kebbi']:.1f}%),\nGombe ({tt.pct_brown['Gombe']:.1f}%) and Bauchi ({tt.pct_brown['Bauchi']:.1f}%).",'Significance: Mann-Kendall, p < 0.05.')
# ---------------------------------------------------------------- forests
if on('15') or on('16'):
    ft=pd.read_csv(REPO+'G1-6_ForestLoss/results_forest_loss_by_state.csv') .rename(columns=str).set_index('ADM1_NAME'); FO=['Cross River','Ondo','Edo']; foc=st[st.ADM1_NAME.isin(FO)]; x0,y0,x1,y1=foc.total_bounds
    G=Frame((x0+x1)/2,(y0+y1)/2,(x1-x0)*1.07,9.15,7.28); Eg=np.nan_to_num(G.warp('dem_240m.tif','bilinear')); sh=relief(Eg,G.px,z=.42,sk=.62); print('forest px',G.px)
    f0=np.nan_to_num(G.warp(D+'f2000.tif','nearest')).astype(int); ly=np.nan_to_num(G.warp(D+'lossyr.tif','nearest')).astype(int); inn=G.mask(foc)>0; km=(G.px/1000)**2
    t=ft.loc[FO]; A,Ls=t.f2000_km2.sum(),t.loss_km2.sum(); print('forest check map',(f0[inn]==1).sum()*km,'table',A,'| loss map',(ly[inn]>0).sum()*km,'table',Ls); pf=pt
    def focus(name,title,sub,fil,top,items,note,chart):
        p=Page(title,sub); f=np.where(inn[...,None],fil,rgb('#ecebe8')); sd=np.where(inn[...,None],sh,1-(1-sh/.84)*.3).clip(0,1); img,m=compose(G,f,sd,ng,nb,top=top); a=mapax(p,G,img,.78,.62,(1,1))
        nb.boundary.plot(ax=a,color='#b5afa3',lw=.6,zorder=3,aspect=None); st.boundary.plot(ax=a,color='#b4babf',lw=.6,zorder=4,aspect=None); ng.boundary.plot(ax=a,color='#5b6368',lw=.9,zorder=5,aspect=None); foc.boundary.plot(ax=a,color=INK,lw=1.3,zorder=8,aspect=None)
        a.set_xlim(G.ext[0],G.ext[2]); a.set_ylim(G.ext[1],G.ext[3]); a.set_xlabel('');a.set_ylabel('')
        for n,x,y in [('Cross River',8.72,6.42),('Ondo',4.75,6.78),('Edo',6.12,6.88)]: lab(a,G,x,y,n,12,c=INK,st='normal',w='bold',h=3)
        lab(a,G,5.45,4.35,'Gulf of Guinea',11,c='#5b8aa8',w='medium',h=0); lab(a,G,9.3,7.35 if G.ext[3]>0 else 7,'',8)
        north(a,.955,.115); scale(a,100,4,.70,.035); y=7.72; p.head(X,y,items[0]); y-=.32
        for c,s,pp in items[1]: p.sw(X,y,c,s,pp); y-=.285
        p.para(X,y-.12,note); chart(p); p.cred(X,.62,'Relief: Copernicus DEM GLO-30, averaged to about 240 m; sun from\nthe NW (315°). Heights exaggerated in the shading.\nData: Hansen/UMD Global Forest Change v1.12 (30 m), 2001–2024,\nprocessed in Google Earth Engine. Forest = ≥30%% tree cover in 2000;\n30 m pixels shown on a %.0f m grid. Boundaries: FAO GAUL 2015.'%G.px+PRJ); p.save(name)
    def spines(a,title):
        for q in ('top','right'): a.spines[q].set_visible(False)
        for q in ('left','bottom'): a.spines[q].set(color='#9aa3aa',lw=.6)
        a.tick_params(labelsize=7.4,colors=GREY,length=2,width=.5); a.set_title(title,fontsize=8.6,color=GREY,loc='left',pad=4)
    if on('15'):
        GR='#7fbf83'; fil=np.where((f0==1)[...,None],rgb(GR),rgb('#f1ede1')); c=rgb('#d9472b')
        def ch(p):
            a=p.axes(X+.75,2.55,2.4,1.15); n=['Cross River','Ondo','Edo']; k=[t.f2000_km2[q]-t.loss_km2[q] for q in n]; a.barh(n,k,color=GR,height=.6); a.barh(n,[t.loss_km2[q] for q in n],left=k,color='#d9472b',height=.6); spines(a,'Forest kept and lost (km²)'); a.set_xticks([0,4000,8000,12000],['0','4,000','8,000','12,000'])
        cr=t.loc['Cross River']
        focus('MG06_Map4_ForestRemaining_Relief','The Forests That Remain','Cross River, Ondo and Edo · year-2000 forest still standing and cleared by 2024, over shaded relief',fil,(ly>0,c),('Year-2000 forest, three states',[(GR,f'Forest still standing  ({A-Ls:,.0f} km², {100*(A-Ls)/A:.1f}%)',pf),('#d9472b',f'Cleared 2001–2024  ({Ls:,.0f} km², {100*Ls/A:.1f}%)',None),('#f1ede1','Not forest in 2000',pf)]),
         f"The three states held {A:,.0f} km² of forest in 2000,\n{100*A/ft.f2000_km2.sum():.0f}% of Nigeria's total; {100*Ls/ft.loss_km2.sum():.0f}% of national loss.\nEdo lost {t.pct_lost['Edo']:.1f}% ({t.loss_km2['Edo']:,.0f} km²) and Ondo {t.pct_lost['Ondo']:.1f}%.\nCross River kept the most: {cr.f2000_km2-cr.loss_km2:,.0f} km² still\nstand ({100-cr.pct_lost:.1f}% of its 2000 forest).",ch)
    if on('16'):
        BN=[1,5,9,13,17,21,25]; LB=["2001–2004","2005–2008","2009–2012","2013–2016","2017–2020","2021–2024"]; CC=["#fde68a","#f9b44c","#ef7d2d","#d9472b","#a6213a","#5c1340"]
        fil=np.where((f0==1)[...,None],rgb('#b9d9b3'),rgb('#f1ede1')); k=np.digitize(ly,BN[1:]); top=np.array([rgb(c) for c in CC])[np.clip(k,0,5)]
        per=[sum(t[f'l{2000+y}'].sum() for y in range(BN[i],BN[i+1])) for i in range(6)]; L0=sum(per); yr=t[[f'l{y}' for y in range(2001,2025)]].sum(); pk=yr.idxmax()
        def ch(p):
            a=p.axes(X+.4,2.5,2.75,1.15); y=np.arange(2001,2025); a.bar(y,yr.values,width=.72,color=['#a6213a' if v==int(pk[1:]) else '#ef9d6a' for v in y]); spines(a,'Forest lost per year, three states (km²)'); a.set_xticks([2001,2006,2011,2016,2021,2024])
        focus('MG06_Map5_LossYear_Relief','When the Forest Fell','Cross River, Ondo and Edo · year each 30 m forest pixel was cleared, 2001–2024, over shaded relief',fil,(ly>0,top),('Year cleared',[(c,f'{l}  ({100*v/L0:.1f}% of loss)',None) for c,l,v in zip(CC,LB,per)]+[('#b9d9b3','Forest still standing',pf),('#f1ede1','Not forest in 2000',pf)]),
         f'{100*(per[4]+per[5])/L0:.0f}% of the clearing in these states happened after\n2016. Their worst year was {pk[1:]} ({yr[pk]:,.0f} km²). Lighter\ncolours mark early clearing, darker colours the most\nrecent.',ch)
