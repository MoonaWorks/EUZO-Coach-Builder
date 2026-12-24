"""Phase 4B diagnostic only. Repair verified current interior after step 16."""
import numpy as np
import hashlib,collections
def uv_patch(rows,faces,off):
    v=rows.view('<f4')
    x=v[:,:3].astype(float)
    uv=v[:,off:off+2].astype(float)
    def signed(z):return np.linalg.det(z[:,1:]-z[:,:1])
    area=signed(uv[faces])
    xyz=x[faces]
    cr=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    mag=np.linalg.norm(cr,axis=1)
    normals=cr/mag[:,None]
    valid=np.abs(area)>=1e-12
    density=np.sqrt(np.median(abs(area[valid])/mag[valid]))
    pending=set(np.flatnonzero(~valid))
    edges=collections.defaultdict(set)
    for j,f in enumerate(faces):
        for a,b in zip(f,np.roll(f,1)):edges[tuple(sorted((a,b)))].add(j)
    cursor=float(uv[:,0].max()+1)
    result=faces.copy()
    sources=[]
    charts=[]
    while pending:
        seed=min(pending)
        pending.remove(seed)
        group=[seed]
        near=set()
        for j in group:
            for a,b in zip(faces[j],np.roll(faces[j],1)):
                for other in sorted(edges[tuple(sorted((a,b)))]):
                    if valid[other]:near.add(other)
                    if other in pending and normals[other]@normals[seed]>.985:
                        group.append(other)
                        pending.remove(other)
        ids,ix=np.unique(faces[group],return_inverse=True)
        N=normals[seed]
        tangent=np.eye(3)[np.argmin(abs(N))]
        tangent-=N*(N@tangent)
        tangent/=np.linalg.norm(tangent)
        xy=x[ids]@np.stack([tangent,np.cross(N,tangent)],1)
        support=sorted(near) or list(np.flatnonzero(valid))
        sign=1 if (area[support]>0).sum()>len(support)/2 else -1
        ref=ids[0]
        # Align with a neighbouring UV edge when possible, preserving repeat phase.
        for j in sorted(near):
            pair=np.intersect1d(ids,faces[j])
            if len(pair)!=2:continue
            ref,b=pair
            e=xy[np.searchsorted(ids,b)]-xy[np.searchsorted(ids,ref)]
            target=uv[b]-uv[ref]
            if np.linalg.norm(target)<1e-7:continue
            e/=np.linalg.norm(e);target/=np.linalg.norm(target)
            xy=xy@np.array([e,[-e[1],e[0]]]).T@np.array([target,[-target[1]*sign,target[0]*sign]])
            break
        else:xy[:,1]*=sign
        xy=(xy-xy[np.searchsorted(ids,ref)])*density+uv[ref]
        xy[:,0]+=np.ceil(cursor-xy[:,0].min())
        cursor=xy[:,0].max()+1
        tmp=rows[ids].copy()
        tmp.view('<f4')[:,off:off+2]=xy
        chart=tmp.view('<f4')[:,off:off+2][ix.reshape(-1,3)].astype(float)
        if not np.all(signed(chart)*sign>1e-10):raise ValueError('UV orientation')
        result[group]=len(rows)+len(sources)+ix.reshape(-1,3)
        sources.extend(tmp)
        charts.append(dict(faces=list(map(int,group)),sign=sign,density=float(density)))
    used,inv=np.unique(result,return_inverse=True)
    return np.vstack([rows,*sources])[used],inv.reshape(-1,3),charts

def repair(data):
    header=np.frombuffer(data,'<i4',28)
    hdr=bytearray(data[:header[24]])
    parts=np.frombuffer(hdr,'<i4',header[1]*25,header[21]).reshape(-1,25)
    vp=bytearray();ip=bytearray();report={}
    for i,t in enumerate(parts):
        rows=np.frombuffer(data,'u1',t[1]*t[15],t[16]).reshape(t[1],-1)
        faces=np.frombuffer(data,'<u2',t[0],t[24]).reshape(-1,3)
        if i in (2,8,17):
            if t[3]!=1 or t[4]!=i or t[21]!=-1:raise ValueError('Material/UV structure changed')
            rows,faces,report[i]=uv_patch(rows,faces,(t[18]-t[16])//4)
        delta=len(hdr)+len(vp)-t[16]
        for j in range(16,24):
            if t[j]>=0:t[j]+=delta
        t[1]=len(rows);t[24]=len(ip)
        vp+=rows.tobytes();ip+=faces.astype('<u2').tobytes();ip+=bytes(-len(ip)%4)
    parts[:,24]+=len(hdr)+len(vp)
    np.frombuffer(hdr,'<i4',3,100)[:]=len(vp),len(hdr)+len(vp),len(ip)
    return bytes(hdr+vp+ip),report


def finish_interior_uv(dest):
    p=dest/'vehicle/bus/fusoace25/interior/model/anim_uk.pmg'
    if p.is_symlink() or not p.resolve().is_relative_to(dest.resolve()):
        raise ValueError('Unsafe interior path')
    result,charts=repair(p.read_bytes())
    p.write_bytes(result)
