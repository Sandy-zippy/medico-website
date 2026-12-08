import json,struct,sys,re,numpy as np
b=open(sys.argv[1],'rb').read()
l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); bin_=b[20+l+8:]
CT={5126:('f',4),5123:('H',2),5125:('I',4),5121:('B',1)}
def acc(i):
    a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]; t,s=CT[a['componentType']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bin_,dtype={'f':np.float32,'H':np.uint16,'I':np.uint32,'B':np.uint8}[t],count=a['count']*n,offset=off).reshape(-1,n) if n>1 else np.frombuffer(bin_,dtype={'f':np.float32,'H':np.uint16,'I':np.uint32,'B':np.uint8}[t],count=a['count'],offset=off)
out={'rooms':[],'labels':[],'furn':[],'pins':[]}
q=lambda a:[int(round(x*100)) for x in a]
for n in j['nodes']:
    name=re.sub(r'\.\d{3}$','',n['name']); m=j['meshes'][n['mesh']]; t=n.get('translation',[0,0,0]); sc=n.get('scale',[1,1,1])
    for p in m['primitives']:
        mat=j['materials'][p['material']]['name']; P=acc(p['attributes']['POSITION']).astype(float); I=acc(p['indices']).astype(int).flatten() if 'indices' in p else np.arange(len(P))
        if name=='walls':
            out['walls' if mat=='wall' else 'caps']={'p':q(P.flatten()),'i':I.tolist()}
        elif name=='building':
            out['slab']={'p':q(P[:,[0,2]].flatten()),'i':I.tolist()}
        elif mat.startswith('z'):
            xs,zs=P[:,0],P[:,2]
            out['rooms'].append({'n':name,'k':mat[1:],'p':q(P[:,[0,2]].flatten()),'i':I.tolist(),'c':[round(float(xs.mean()),2),round(float(zs.mean()),2)]})
        elif mat=='txt':
            out['labels'].append([name, round(t[0],2), round(t[2],2)])
        elif mat=='furn':
            out['furn'].append([round(v,2) for v in (t[0],t[2],sc[0],sc[1],sc[2])])
        elif name.startswith('Cylinder') and abs(t[1]-1.65)<0.1:
            out['pins'].append([round(t[0],2),round(t[2],2)])
json.dump(out,open(sys.argv[2],'w'),separators=(',',':'))
print({k:(len(v) if isinstance(v,list) else len(v['p'])) for k,v in out.items()})
print(out['labels']); print(out['pins']); print([(r['n'],r['k'],r['c']) for r in out['rooms']])
