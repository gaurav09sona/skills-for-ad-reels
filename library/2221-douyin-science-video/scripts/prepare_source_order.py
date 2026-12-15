"""Fit real brush geometry to authored unit masks and named stroke guides.

No semantic partition, residual fallback, nearest-end routing or grid reveal.
"""
import math
import numpy as np
import cv2
from scipy.spatial import cKDTree
from whiteboard_paths import _zhang_suen_skeleton, trace_8connected
from ordered_source import load_drawing_units


def sampled_guides(guides):
    points=[];ranks=[]
    if not isinstance(guides,list) or not guides:
        raise ValueError('each leaf requires named, authored strokeGuides')
    for i,g in enumerate(guides):
        if not g.get('id') or not g.get('name') or g.get('direction')!='as-authored':
            raise ValueError('stroke guide needs stable id, name and as-authored direction')
        p=np.array(g['points'],float)
        if p.ndim!=2 or p.shape[1]!=2 or len(p)<2 or not np.isfinite(p).all():
            raise ValueError('stroke guide needs finite points')
        arc=0.0
        for a,b in zip(p,p[1:]):
            d=float(np.linalg.norm(b-a));n=max(1,math.ceil(d))
            for k in range(n):points.append(a+(b-a)*k/n);ranks.append((i,arc+d*k/n))
            arc+=d
        points.append(p[-1]);ranks.append((i,arc))
    return np.array(points),np.array(ranks)


def guided_strokes(items,guides):
    """Only the supplied named guide order determines structure progression."""
    gp,gr=sampled_guides(guides);tree=cKDTree(gp);out=[]
    for points,cov in items:
        points=np.asarray(points,int);cov=np.asarray(cov,int)
        _,ix=tree.query(points);rank=gr[ix]
        # A geometric trace may cross multiple authored structures. Split at
        # those boundaries, never use that connectivity as semantic ordering.
        changes=np.r_[0,np.flatnonzero(np.diff(rank[:,0]))+1,len(points)]
        for lo,hi in zip(changes,changes[1:]):
            take=(cov[:,2]>=lo)&(cov[:,2]<hi)
            if not take.any():continue
            q=points[lo:hi].copy();c=cov[take].copy();c[:,2]-=lo;r=rank[lo:hi]
            if len(q)==1:q=np.r_[q,q]
            if len(r)>1 and r[0,1]>r[-1,1]:
                q=q[::-1].copy();c[:,2]=len(q)-1-c[:,2]
            out.append(((int(r[0,0]),float(np.median(r[:,1]))),q,c.tolist()))
    out.sort(key=lambda x:x[0])
    return [(q,c) for _,q,c in out]


def brush(mask,role,guides):
 yy,xx=np.nonzero(mask)
 if not len(xx):return []
 x0,y0,x1,y1=int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)
 local=mask[y0:y1,x0:x1];cloud=np.c_[xx,yy];paths=[];remaining=local.copy();near=np.zeros(local.shape,np.uint8)
 maximum=4 if role=='ink' else 24
 # Use actual line/brush center paths inside the authored part, as in the
 # referenced implementation. Never peel successive contour rings or tiles.
 for attempt in range(12):
  skeleton=_zhang_suen_skeleton(remaining)
  candidates=trace_8connected(skeleton,min_points=2)
  taken=np.zeros_like(remaining)
  for path in candidates:
   p=np.asarray(path,dtype=int)
   if len(p):taken[p[:,1],p[:,0]]=True
  # Isolated real source dots retain their own pen-down location.
  for sy,sx in np.argwhere(skeleton&~taken):candidates.append([(int(sx),int(sy))]*2)
  if not candidates:
   sy,sx=np.argwhere(remaining)[0];candidates=[[(int(sx),int(sy))]*2]
  candidates.sort(key=lambda p:-len(p))
  for path in candidates:
   q=np.asarray(path,dtype=int)
   if np.all(near[q[:,1],q[:,0]]):continue
   # A nearby real structural stroke can own small source dots within the
   # existing brush bound. Do not turn every texture fleck into a new loop.
   radius=max(1,int(maximum*.85))
   cv2.polylines(near,[q.astype(np.int32)],False,1,max(1,radius*2-1))
   for end in (q[0],q[-1]):cv2.circle(near,tuple(end),radius,1,-1)
   p=q+[x0,y0]
   if len(p)==1:p=np.r_[p,p]
   # Lock open vertical strokes top-down and horizontal strokes left-right.
   delta=p[-1]-p[0];axis=1 if abs(delta[1])>abs(delta[0]) else 0
   if np.array_equal(p[0],p[-1]) and len(p)>2:
    q=p[:-1];k=np.lexsort((q[:,0],q[:,1]))[0];q=np.r_[q[k:],q[:k]];p=np.r_[q,q[:1]]
   elif p[-1,axis]<p[0,axis]:p=p[::-1]
   paths.append(p)
  points=np.concatenate(paths);ds,_=cKDTree(points).query(cloud)
  if ds.max()<=maximum+1e-6:break
  remaining=np.zeros_like(local);far=cloud[ds>maximum*.95]-[x0,y0];remaining[far[:,1],far[:,0]]=True
 else:raise ValueError(('uncovered real brush pixels',role,float(ds.max())))
 # Pixel ownership is decided against real line centers before routing. Trim
 # dead tails, then lock a continuous local route. Never scan by global Y bands.
 points=np.concatenate(paths);tags=np.concatenate([np.c_[np.full(len(p),i),np.arange(len(p))] for i,p in enumerate(paths)])
 ds,inds=cKDTree(points).query(cloud)
 assert ds.max()<=maximum+1e-6,('brush coverage too far',role,float(ds.max()))
 owners=tags[inds];items=[]
 for i,p in enumerate(paths):
  take=np.flatnonzero(owners[:,0]==i)
  if len(take):
   lo=int(owners[take,1].min());hi=int(owners[take,1].max())+1
   q=p[lo:hi]
   if len(q)==1:q=np.r_[q,q]
   cov=np.c_[xx[take],yy[take],owners[take,1]-lo]
   items.append([q,cov])
 return guided_strokes(items, guides)


def build_source_order(object_id,ink,tone,units,base_dir):
    data=dict(schemaVersion=2,kind='ordered-source',objectId=object_id,drawingUnits=units,strokes=[])
    masks,order,_=load_drawing_units(data,base_dir,ink|tone)
    leaves={}
    def visit(nodes):
        for node in nodes:
            if node.get('children'):visit(node['children'])
            else:leaves[node['id']]=node
    visit(units)
    for uid in order:
        guides=leaves[uid].get('strokeGuides');sampled_guides(guides)
        for role,permit in [('ink',ink&masks[uid]),('tone',tone&masks[uid])]:
            for p,cov in brush(permit,role,guides):
                points=p.tolist()
                data['strokes'].append(dict(strokeIndex=len(data['strokes']),unitId=uid,paintRole=role,
                    points=points,lockedStart=points[0],lockedEnd=points[-1],
                    directionRule='named authored guides in unit order; actual curve fitted without endpoint-greedy rerouting',
                    coverageRadiusPx=4 if role=='ink' else 24,coverage=cov))
    return data
