import bpy,os,numpy as np,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=bpy.data.objects['Rig']
s=bpy.context.scene
d=bpy.context.evaluated_depsgraph_get()
out=Path(os.environ['ASTRA_BUILD'])
report={}
def tri(o):return np.array([t.vertices[:] for t in o.data.loop_triangles])
def pos(o):return np.array([v.co[:] for v in o.evaluated_get(d).data.vertices])
def tree(v,t):return BVHTree.FromPolygons(v,t,all_triangles=True)
body=bpy.data.objects['Body'];suit=bpy.data.objects['Outfit']
a.data.pose_position='REST'
bpy.context.view_layer.update()
bt=tri(body.evaluated_get(d));st=tri(suit)
bp=np.array([v.co[:] for v in body.evaluated_get(d).data.vertices]);sp=np.array([v.co[:] for v in suit.data.vertices])
ids=abs(bp[bt].mean(1)[:,0])>.401
hands=bt[ids]
print('HAND TRIANGLES',len(hands))
assert len(hands)>200
a.data.pose_position='POSE'
bpy.context.view_layer.update()
core=st[(abs(sp[st].mean(1)[:,0])<.19)&(sp[st].mean(1)[:,2]>.30)]
for track in a.animation_data.nla_tracks:
 for t in a.animation_data.nla_tracks:t.mute=t!=track
 record=[];j=round(track.strips[0].frame_end)
 for frame in range(j+1):
  s.frame_set(frame)
  u=pos(suit);v=pos(body)
  handtree=tree(v,hands)
  hits=handtree.overlap(tree(u,core))
  crossed=sum(1 for i,j in handtree.overlap(handtree) if i<j and not set(hands[i]).intersection(hands[j]))
  h=a.pose.bones['LeftHand'];w=h.head
  if track.name in ['walk','run'] and frame%5==0:print('POSE',track.name,frame,tuple(round(c,2) for c in w),tuple(round(c,2) for c in h.parent.head))
  between=sum(1 for i,j in handtree.overlap(handtree) if i<j and bp[hands[i,0],0]*bp[hands[j,0],0]<0)
  record.append((frame,round(u[:,2].min()*1000,2),len(hits),crossed-between,between))
 r=np.array(record)
 report[track.name]=record
 print('STATS',track.name,r[:,1].min(),r[:,1].max(),'hand',int((r[:,2]>0).sum()),int(r[:,2].max()),"self",int(r[:,3].max()))
(out/'motion-check.json').write_text(json.dumps(report))
