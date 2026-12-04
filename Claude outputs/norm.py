import re, sys
from svgelements import Path
def norm(svgtext, scale_to=None):
    vb=[float(v) for v in re.search(r'viewBox="([^"]+)"',svgtext).group(1).replace(',',' ').split()]
    ds=re.findall(r'<path[^>]*?\sd="([^"]+)"',svgtext)
    evenodd='evenodd' in svgtext
    stroke=re.search(r'fill="none"',svgtext) is not None
    k = float(scale_to or 240)/max(vb[2],vb[3])
    R=lambda v: int(round(v*k))
    out=[]; BX=[]; BY=[]
    for d in ds:
        p=Path(d); cx=cy=0; sx=sy=0; parts=[]; last=None
        def pts(*xy):
            nonlocal cx,cy
            res=[]; bx,by=cx,cy
            for i in range(0,len(xy),2):
                X,Y=R(xy[i]),R(xy[i+1]); res+= [X-bx, Y-by]; BX.append(X); BY.append(Y)
            return res
        def emit(cmd,nums):
            nonlocal last
            s=''
            for i,n in enumerate(nums):
                t=str(n)
                if i==0 and cmd!=last: s+=cmd+t
                elif t.startswith('-'): s+=t
                else: s+=' '+t
            last=cmd; parts.append(s)
        for s in p.segments():
            n=type(s).__name__
            if n=='Move':
                X,Y=R(s.end.x),R(s.end.y); BX.append(X); BY.append(Y); emit('m' if parts else 'M',[X-cx,Y-cy] if parts else [X,Y]); cx,cy=X,Y; sx,sy=X,Y
            elif n=='Line':
                X,Y=R(s.end.x),R(s.end.y)
                BX.append(X); BY.append(Y)
                if (X,Y)!=(cx,cy): emit('l',[X-cx,Y-cy]); cx,cy=X,Y
            elif n in ('CubicBezier','Arc'):
                cs=[s] if n=='CubicBezier' else list(s.as_cubic_curves())
                for c in cs:
                    nums=pts(c.control1.x,c.control1.y,c.control2.x,c.control2.y,c.end.x,c.end.y); emit('c',nums); cx,cy=R(c.end.x),R(c.end.y)
            elif n=='QuadraticBezier':
                nums=pts(s.control.x,s.control.y,s.end.x,s.end.y); emit('q',nums); cx,cy=R(s.end.x),R(s.end.y)
            elif n=='Close':
                parts.append('z'); last='z'; cx,cy=sx,sy
        out.append(''.join(parts))
    if BX:
        x0,x1,y0,y1=min(BX),max(BX),min(BY),max(BY)
        sz=max(x1-x0,y1-y0); pad=max(2,round(sz*(0.1 if stroke else 0.06))); S=sz+2*pad
        vbs=f"{round((x0+x1)/2-S/2)} {round((y0+y1)/2-S/2)} {S} {S}"
    else: vbs=' '.join(str(R(v)) for v in vb)
    return {'v':vbs,'d':'|'.join(out),'e':1 if evenodd else 0,'s':1 if stroke else 0}
