import struct
def c565(v):
    r=(v>>11)&31; g=(v>>5)&63; b=v&31
    return (r*255//31, g*255//63, b*255//31)
def dec_dxt1(data,w,h):
    px=[[(0,0,0,255)]*w for _ in range(h)]
    p=0
    for by in range(0,h,4):
        for bx in range(0,w,4):
            c0,c1,bits=struct.unpack_from('<HHI',data,p); p+=8
            a=c565(c0); b=c565(c1)
            if c0>c1:
                cols=[a+(255,),b+(255,),tuple((2*a[k]+b[k])//3 for k in range(3))+(255,),tuple((a[k]+2*b[k])//3 for k in range(3))+(255,)]
            else:
                cols=[a+(255,),b+(255,),tuple((a[k]+b[k])//2 for k in range(3))+(255,),(0,0,0,0)]
            for j in range(16):
                px[by+j//4][bx+j%4]=cols[(bits>>(2*j))&3]
    return px
def to565(c):
    r,g,b=[max(0,min(255,int(round(x)))) for x in c]
    return ((r*31+127)//255)<<11 | ((g*63+127)//255)<<5 | ((b*31+127)//255)
def enc_dxt1(px,w,h):
    out=b''
    for by in range(0,h,4):
        for bx in range(0,w,4):
            blk=[px[by+j//4][bx+j%4][:3] for j in range(16)]
            # principal axis via extremes along luminance-weighted max spread
            mean=[sum(c[k] for c in blk)/16 for k in range(3)]
            # covariance power iteration
            cov=[[sum((c[i]-mean[i])*(c[j]-mean[j]) for c in blk) for j in range(3)] for i in range(3)]
            v=[1.0,1.0,1.0]
            for _ in range(8):
                nv=[sum(cov[i][j]*v[j] for j in range(3)) for i in range(3)]
                m=max(abs(x) for x in nv) or 1
                v=[x/m for x in nv]
            proj=[sum((c[k]-mean[k])*v[k] for k in range(3)) for c in blk]
            lo=blk[proj.index(min(proj))]; hi=blk[proj.index(max(proj))]
            c0=to565(hi); c1=to565(lo)
            if c0<c1: c0,c1=c1,c0
            if c0==c1:
                out+=struct.pack('<HHI',c0,c1,0); continue
            a=c565(c0); b=c565(c1)
            pal=[a,b,tuple((2*a[k]+b[k])/3 for k in range(3)),tuple((a[k]+2*b[k])/3 for k in range(3))]
            bits=0
            for j,c in enumerate(blk):
                best=min(range(4),key=lambda q: sum((c[k]-pal[q][k])**2 for k in range(3)))
                bits|=best<<(2*j)
            out+=struct.pack('<HHI',c0,c1,bits)
    return out
