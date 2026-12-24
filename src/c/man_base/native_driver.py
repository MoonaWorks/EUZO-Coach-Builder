"""Patch compiled v5 animations and the native door mesh, retaining optional channels."""
import os
from pathlib import Path
import math
import struct

def get(data, fmt, offset):
    return struct.unpack_from("<"+fmt,data,offset)

def put(data, fmt, offset, *values):
    struct.pack_into("<"+fmt,data,offset,*values)

def negate(data, offset, indices):
    for index in indices:
        at=offset+4*index
        value,=get(data,"I",at)
        if value&0x7fffffff:
            put(data,"I",at,value^0x80000000)

def mirror_bounds(data, center, minimum, maximum):
    negate(data,center,(0,))
    lo,=get(data,"f",minimum)
    hi,=get(data,"f",maximum)
    assert lo<=hi
    put(data,"f",minimum,-hi)
    put(data,"f",maximum,-lo)

def pmg_hash(data):
    assert data[:4]==b"\x15gmP"
    return data[24:32]

def native_animation(data, skeleton):
    data=bytearray(data)
    version,frames,flags,bones=get(data,"IHHI",0)
    _,bone_index,start,movement,rotation=get(data,"5I",64)
    assert version==5 and not flags&~6 and bone_index+bones==start
    assert movement==start+56*frames*bones
    assert not flags&4 or rotation==movement+(12*frames if flags&2 else 0)
    movement_end=movement+(12*frames if flags&2 else 0)
    assert len(data)==movement_end+(16*frames if flags&4 else 0)
    data[12:20]=skeleton
    mirror_bounds(data,20,36,48)
    for offset in range(start,movement,56):
        negate(data,offset,(2,3,6,7,8))
    for offset in range(movement,movement_end,12):
        negate(data,offset,(0,))
    for offset in range(movement_end,len(data),16):
        negate(data,offset,(2,3))
    return bytes(data)

def driver_animation(data, skeleton, displacement):
    data=bytearray(data)
    version,frames,flags,bones=get(data,"IHHI",0)
    _,bone_index,start,end,_=get(data,"5I",64)
    assert version==5 and not flags and data[12:20]==skeleton
    assert data[bone_index]==0 and end==len(data)==start+56*frames*bones
    for offset in (20,36,48):
        put(data,"f",offset,get(data,"f",offset)[0]+displacement)
    for frame in range(frames):
        x=start+frame*bones*56+32
        put(data,"f",x,get(data,"f",x)[0]+displacement)
    return bytes(data)

def correct_door_letters(data, points, texcoords, stride, indices, edges, count):
    parent=list(range(count))
    coords=[get(data,"2f",texcoords+i*stride) for i in range(count)]
    def root(index):
        while parent[index]!=index:
            parent[index]=parent[parent[index]]
            index=parent[index]
        return index
    seen={}
    for i,uv in enumerate(coords):
        key=get(data,"3f",points+i*stride),uv
        parent[i]=seen.setdefault(key,i)
    for t in range(0,edges,3):
        a,b,c=get(data,"3H",indices+2*t)
        parent[root(b)]=root(a)
        parent[root(c)]=root(a)
    limits={}
    for i,(u,v) in enumerate(coords):
        label=root(i)
        low,high=limits.get(label,(u,u))
        limits[label]=(min(low,u),max(high,u))
    for i,(u,v) in enumerate(coords):
        lo,hi=limits[root(i)]
        put(data,"f",texcoords+i*stride,lo+hi-u)

def native_door_geometry(data, new_skeleton):
    data=bytearray(data)
    assert pmg_hash(data)
    piece_count,_,bone_count,_,locators=get(data,"5i",4)
    skeleton,_,_,pieces,_,_,_,_,index_pool,index_size=get(data,"10i",72)
    assert locators==0 and index_pool+index_size==len(data)
    data[24:32]=new_skeleton
    mirror_bounds(data,32,48,60)
    for i in range(bone_count):
        offset=skeleton+200*i
        for matrix in (8,72):
            negate(data,offset+matrix,(1,2,3,4,8,12))
        negate(data,offset+136,(2,3,6,7,8))
    for i in range(piece_count):
        p=pieces+100*i
        edges,vertices,_,uv_count,material=get(data,"5i",p)
        pos,norm,uv,color,factor,tangent,ids,weights,indices=get(data,"9i",p+64)
        assert pos>=0 and norm>=0 and color>=0 and edges%3==0
        end=pos+12
        for offset,width in [(norm,12),(uv,uv_count*8),(color,4),(factor,4),(tangent,16),(ids,4),(weights,4)]:
            if offset>=0:
                end=max(end,offset+width)
        stride=end-pos
        next_pos=get(data,"i",p+100+64)[0] if i+1<piece_count else index_pool
        assert pos+stride*vertices==next_pos,(i,pos,stride,vertices,next_pos)
        mirror_bounds(data,p+20,p+36,p+48)
        if material==5:
            assert uv_count==1
            correct_door_letters(data,pos,uv,stride,indices,edges,vertices)
        for v in range(vertices):
            offset=v*stride
            negate(data,pos+offset,(0,))
            negate(data,norm+offset,(0,))
            if tangent>=0:
                negate(data,tangent+offset,(0,1))
        for e in range(0,edges,3):
            offset=indices+e*2
            a,b,c=get(data,"3H",offset)
            assert max(a,b,c)<vertices
            put(data,"3H",offset,a,c,b)
    return bytes(data)


