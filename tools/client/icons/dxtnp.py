import numpy as np
def _565(c):  # (N,) uint16 -> (N,3) float
    r=(c>>11)&31; g=(c>>5)&63; b=c&31
    return np.stack([r*255/31,g*255/63,b*255/31],-1)
def _to565(rgb):
    q=np.clip(np.rint(rgb),0,255)
    return ((np.rint(q[...,0]*31/255).astype(np.uint16)<<11)|(np.rint(q[...,1]*63/255).astype(np.uint16)<<5)|np.rint(q[...,2]*31/255).astype(np.uint16))
def _blocks_to_img(b,w,h):  # (N,16,C)
    bw=max(1,w//4); bh=max(1,h//4); C=b.shape[-1]
    img=b.reshape(bh,bw,4,4,C).transpose(0,2,1,3,4).reshape(bh*4,bw*4,C)
    return img[:h,:w]
def _img_to_blocks(img):
    h,w,C=img.shape; H=max(4,(h+3)//4*4); W=max(4,(w+3)//4*4)
    if (H,W)!=(h,w):
        pad=np.zeros((H,W,C),img.dtype); pad[:h,:w]=img; pad[h:,:w]=img[-1:,:w] if h else 0; pad[:,w:]=pad[:,w-1:w]; img=pad
    return img.reshape(H//4,4,W//4,4,C).transpose(0,2,1,3,4).reshape(-1,16,C)
def _color_decode(blk, force4=False):
    c0=blk[:,0].astype(np.uint16)|(blk[:,1].astype(np.uint16)<<8)
    c1=blk[:,2].astype(np.uint16)|(blk[:,3].astype(np.uint16)<<8)
    bits=blk[:,4].astype(np.uint32)|(blk[:,5].astype(np.uint32)<<8)|(blk[:,6].astype(np.uint32)<<16)|(blk[:,7].astype(np.uint32)<<24)
    a=_565(c0); b=_565(c1)
    four=(c0>c1)|force4
    p2=np.where(four[:,None],(2*a+b)/3,(a+b)/2); p3=np.where(four[:,None],(a+2*b)/3,0)
    pal=np.stack([a,b,p2,p3],1)
    idx=(bits[:,None]>>(2*np.arange(16,dtype=np.uint32)))&3
    rgb=np.take_along_axis(pal,idx[...,None].astype(np.int64).repeat(3,-1),1)
    alpha=np.where((~four[:,None])&(idx==3),0,255)
    return rgb,alpha
def decode(data,fmt,w,h):
    raw=np.frombuffer(data,np.uint8)
    if fmt==3:
        blk=raw.reshape(-1,8); rgb,al=_color_decode(blk)
    elif fmt==7:
        blk=raw.reshape(-1,16); rgb,_=_color_decode(blk[:,8:],True)
        a=blk[:,:8]; al=np.stack([a&15,a>>4],-1).reshape(-1,16)*17
    elif fmt==8:
        blk=raw.reshape(-1,16); rgb,_=_color_decode(blk[:,8:],True)
        a0=blk[:,0].astype(float); a1=blk[:,1].astype(float)
        bits=np.zeros(len(blk),np.uint64)
        for i in range(6): bits|=blk[:,2+i].astype(np.uint64)<<np.uint64(8*i)
        idx=((bits[:,None]>>(np.uint64(3)*np.arange(16,dtype=np.uint64)))&np.uint64(7)).astype(int)
        pal8=np.stack([a0,a1]+[((7-i)*a0+i*a1)/7 for i in range(1,7)],1)
        pal6=np.stack([a0,a1]+[((5-i)*a0+i*a1)/5 for i in range(1,5)]+[np.zeros_like(a0),np.full_like(a0,255)],1)
        pal=np.where((a0>a1)[:,None],pal8,pal6)
        al=np.take_along_axis(pal,idx,1)
    elif fmt==5:
        px=raw.reshape(h,w,4).astype(float); return np.dstack([px[...,2],px[...,1],px[...,0],px[...,3]])
    else: raise ValueError(fmt)
    out=np.concatenate([rgb,al[...,None]],-1)
    return _blocks_to_img(out,w,h)
def _encode_color(rgb, transp=None, force4=False):
    lo=rgb.min(1); hi=rgb.max(1)
    c0=_to565(hi); c1=_to565(lo)
    three=np.zeros(len(rgb),bool) if transp is None else transp.any(1)
    if force4: three[:]=False
    swap=np.where(three, c0>c1, c0<c1)
    c0n=np.where(swap,c1,c0); c1n=np.where(swap,c0,c0); c1n=np.where(swap,c0,c1)
    c0,c1=c0n,c1n
    eq=(c0==c1)&~three
    a=_565(c0); b=_565(c1)
    p2=np.where(three[:,None],(a+b)/2,(2*a+b)/3); p3=np.where(three[:,None],(a+b)/2,(a+2*b)/3)
    pal=np.stack([a,b,p2,p3],1)
    dist=((rgb[:,:,None,:]-pal[:,None,:,:])**2).sum(-1)
    if three.any(): dist[three,:,3]=1e18
    idx=dist.argmin(-1)
    if transp is not None: idx=np.where(three[:,None]&transp,3,idx)
    idx=np.where(eq[:,None]&~(transp if transp is not None else False),0,idx)
    bits=(idx.astype(np.uint32)<<(2*np.arange(16,dtype=np.uint32))).sum(1).astype(np.uint32)
    out=np.zeros((len(rgb),8),np.uint8)
    out[:,0]=c0&255; out[:,1]=c0>>8; out[:,2]=c1&255; out[:,3]=c1>>8
    for i in range(4): out[:,4+i]=(bits>>(8*i))&255
    return out
def encode(img,fmt):
    h,w,_=img.shape
    if fmt==5:
        o=np.clip(np.rint(img),0,255).astype(np.uint8); return np.dstack([o[...,2],o[...,1],o[...,0],o[...,3]]).tobytes()
    b=_img_to_blocks(img.astype(float)); rgb=b[...,:3]; al=b[...,3]
    if fmt==3:
        return _encode_color(rgb, al<128).tobytes()
    col=_encode_color(rgb,None,True)
    if fmt==7:
        a4=np.clip(np.rint(al/17),0,15).astype(np.uint8).reshape(-1,8,2)
        ab=(a4[...,0]|(a4[...,1]<<4)).astype(np.uint8)
        return np.concatenate([ab,col],1).tobytes()
    if fmt==8:
        a0=al.max(1); a1=al.min(1)
        pal=np.stack([a0,a1]+[((7-i)*a0+i*a1)/7 for i in range(1,7)],1)
        idx=np.abs(al[:,:,None]-pal[:,None,:]).argmin(-1).astype(np.uint64)
        idx=np.where((a0==a1)[:,None],0,idx).astype(np.uint64)
        bits=(idx<<(np.uint64(3)*np.arange(16,dtype=np.uint64))).sum(1)
        ab=np.zeros((len(al),8),np.uint8); ab[:,0]=np.rint(a0); ab[:,1]=np.rint(a1)
        for i in range(6): ab[:,2+i]=((bits>>np.uint64(8*i))&np.uint64(255)).astype(np.uint8)
        return np.concatenate([ab,col],1).tobytes()
    raise ValueError(fmt)
