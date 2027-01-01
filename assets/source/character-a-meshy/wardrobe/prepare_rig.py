import json,struct,sys
from pathlib import Path
data=bytearray(Path(sys.argv[1]).read_bytes())
n=struct.unpack_from('<I',data,12)[0]
g=json.loads(data[20:20+n])
assert all(set(node)=={'mesh','name'} for node in g['nodes'])
seen=set()
for m in g['meshes']:
 for p in m['primitives']:
  for key,i in p['attributes'].items():
   if key not in ('POSITION','NORMAL','TANGENT') or i in seen:continue
   seen.add(i)
   a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
   assert a['componentType']==5126
   start=n+28+v.get('byteOffset',0)+a.get('byteOffset',0)
   for j in range(a['count']):
    off=start+j*v.get('byteStride',16 if key=='TANGENT' else 12)
    x,y,z=struct.unpack_from('<fff',data,off)
    struct.pack_into('<fff',data,off,-x,y,-z)
   if 'min' in a:
    for k in (0,2):a['min'][k],a['max'][k]=-a['max'][k],-a['min'][k]
    print(m.get('name'),a['min'],a['max'])
s=json.dumps(g,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
Path(sys.argv[2]).write_bytes(data[:8]+struct.pack('<II',len(data)-n+len(s),len(s))+data[16:20]+s+data[20+n:])
