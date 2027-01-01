# ground picture from Sentinel-2 ONLY (no Google Earth frames): median of 4 clear passes, 2.5 m grid, colours in the range of the draft's picture
import numpy as np, cv2, math
from rasterio.warp import transform
C=(76.758912,30.767463); R0=6371010.; PX=4.0; X0,X1,Y0,Y1=-4500,6700,-7400,5600; W,H=int((X1-X0)/PX),int((Y1-Y0)/PX)
L=[]
for d in ('20261022','20261025','20261111','20261129'):
    z=np.load(f'/home/user/dhanas/sr/w_{d}.npz'); t=np.moveaxis(z['t'],0,-1).astype(np.float32); b=z['b']; t=(t-t.mean((0,1)))/t.std((0,1)); L.append(cv2.resize(t,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
# small shifts between passes
g=lambda a:a[...,1].astype(np.float32); A=[L[0]]
for q in L[1:]:
    (dx,dy),_=cv2.phaseCorrelate(g(L[0]),g(q)); print('shift px',round(dx,2),round(dy,2)); A.append(cv2.warpAffine(q,np.float32([[1,0,dx],[0,1,dy]]),q.shape[1::-1],flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE))
t=np.median(np.stack(A),0); t=t+1.1*(t-cv2.GaussianBlur(t,(0,0),4.5))+.5*(t-cv2.GaussianBlur(t,(0,0),14))
x=X0+(np.arange(W)+.5)*PX; y=Y1-(np.arange(H)+.5)*PX; gx,gy=np.meshgrid(x[::40],y[::40]); lo=C[0]+np.degrees(gx/(R0*math.cos(math.radians(C[1])))); la=C[1]+np.degrees(gy/R0)
e,n=map(np.array,transform('EPSG:4326','EPSG:32643',lo.ravel(),la.ravel())); K=np.linalg.lstsq(np.c_[gx.ravel(),gy.ravel(),np.ones(gx.size)],np.c_[e,n],rcond=None)[0]; gx,gy=np.meshgrid(x,y)
e=gx*K[0,0]+gy*K[1,0]+K[2,0]; n=gx*K[0,1]+gy*K[1,1]+K[2,1]; M=cv2.remap(t.astype(np.float32),((e-b[0])/2.5-.5).astype(np.float32),((b[3]-n)/2.5-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
M=(M-M.mean((0,1)))/M.std((0,1)); M=np.tanh(M/2.6)*2.6; M=M*np.array([45,40,38])+np.array([92,95,78]); l=M.mean(2,keepdims=True); M=l+(M-l)*1.9
k=np.clip((95-l)/60,0,1); M=M+k*np.array([-22,-2,-12]); M=np.clip(M,6,255).astype(np.uint8)   # dark = forest: green like the 3D trees
np.savez('/home/user/dhanas/sr/mosaic.npz',m=M,x0=X0,y1=Y1,px=PX)
