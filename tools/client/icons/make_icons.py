import json,os
from PIL import Image
icons=json.load(open('item_icons.json'))
TI=[(0,(8,14,30)),(0.35,(30,70,130)),(0.65,(80,170,230)),(0.85,(170,230,255)),(1,(255,255,255))]
BK=[(0,(4,4,6)),(0.4,(26,26,31)),(0.7,(75,75,85)),(0.88,(170,35,35)),(1,(245,130,100))]
DR=[(0,(6,0,0)),(0.35,(70,0,8)),(0.6,(170,20,20)),(0.85,(255,110,40)),(1,(255,235,190))]
def grad(stops,t):
    for (a,ca),(b,cb) in zip(stops,stops[1:]):
        if t<=b:
            f=(t-a)/(b-a) if b>a else 0
            return tuple(ca[k]+(cb[k]-ca[k])*f for k in range(3))
    return stops[-1][1]
def recolor(im,stops,border,mix=0.82):
    im=im.convert('RGB'); px=im.load(); w,h=im.size
    out=Image.new('RGB',(w,h)); po=out.load()
    for y in range(h):
        for x in range(w):
            r,g,b=px[x,y]; L=(0.3*r+0.59*g+0.11*b)/255
            c=grad(stops,min(1,L*1.15))
            po[x,y]=tuple(int(c[k]*mix+(r,g,b)[k]*(1-mix)) for k in range(3))
    for i in range(w):
        for (x,y) in ((i,0),(i,h-1),(0,i),(w-1,i)): po[x,y]=border
    # corner gem
    for (x,y) in ((w-3,2),(w-4,2),(w-3,3),(w-4,3)): po[x,y]=(255,255,255)
    return out
plan={}
os.makedirs('new',exist_ok=True)
for k,v in icons.items():
    k=int(k)
    if (80175<=k<=80232 and k!=80251) or 71030<=k<=71054: st,bd,pre=TI,(90,210,255),'titanium'
    elif 90000<=k<=90017: st,bd,pre=BK,(230,30,30),'dread'
    elif 71000<=k<=71024: st,bd,pre=DR,(230,30,30),'dread'
    else: continue
    for j,s in enumerate(v[1:]):
        if not s: continue
        base=s.split('.',1)[1].lower()
        nm=f'nyx_{pre}_{k}_i{j}'
        recolor(Image.open(f'base/{base}.png'),st,bd).save(f'new/{nm}.png')
        plan.setdefault(k,{})[j]=(s,'L2NyxIcon.'+nm)
json.dump(plan,open('plan.json','w'),indent=0)
# contact sheet
names=sorted(os.listdir('new'))
cols=12; rows=(len(names)+cols-1)//cols
sheet=Image.new('RGB',(cols*36*3,rows*36*3),(40,40,40))
for i,f in enumerate(names):
    im=Image.open('new/'+f).resize((96,96),Image.NEAREST)
    sheet.paste(im,((i%cols)*108+6,(i//cols)*108+6))
sheet.save('sheet.png'); print(len(names))
