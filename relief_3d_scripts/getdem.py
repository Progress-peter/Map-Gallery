import os
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
import rasterio, numpy as np, os
from concurrent.futures import ThreadPoolExecutor
from rasterio.enums import Resampling
N=450; W0,E0,S0,N0=2,16,3,15
out=np.zeros(((N0-S0)*N,(E0-W0)*N),'f4'); miss=[]; err=[]
def g(a):
    la,lo=a; n=f'Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM'
    try:
        with rasterio.open(f'/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif') as s:
            if la==9 and lo==8: print(s.profile,s.overviews(1),s.tags())
            d=s.read(1,out_shape=(N,N),resampling=Resampling.average)
        r=(N0-1-la)*N; c=(lo-W0)*N; out[r:r+N,c:c+N]=d
    except Exception as e: (miss if '404' in str(e) else err).append((la,lo,str(e)[:80]))
with ThreadPoolExecutor(6) as p: list(p.map(g,[(a,b) for a in range(S0,N0) for b in range(W0,E0)]))
print('404 (ocean) tiles',[m[:2] for m in miss]); print('errors',len(err),err[:3]); print(out.shape,out.min(),out.max())
from rasterio.transform import from_origin
with rasterio.open('dem_240m.tif','w',driver='GTiff',height=out.shape[0],width=out.shape[1],count=1,dtype='float32',crs=4326,transform=from_origin(W0,N0,1/N,1/N),compress='deflate') as d: d.write(out,1)
for n,x,y in [('Lokoja',6.74,7.80),('Onitsha',6.78,6.15),('Makurdi',8.53,7.73),('Yola',12.48,9.2),('Jos',8.89,9.92),('Abuja',7.49,9.06),('Gembu',11.25,6.72)]:
    print(n,round(float(out[int((N0-y)*N),int((x-W0)*N)])))
