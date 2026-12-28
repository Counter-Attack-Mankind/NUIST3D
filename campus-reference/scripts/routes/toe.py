"""Relative fit to R985–992. Offset the lower promenade below the service road."""
def ease(v):
    x=max(0.,min(1.,v))
    return x*x*(3-2*x)
def phase(y):return ease((y-108.)/16)*ease((225.81-y)/15)
def drop(y):return .764*phase(y)
def toe(x,y,z):
    # Leave the water line and northern reach unchanged.
    return z-drop(y)*min(1,max(0,(z+11.43)/1.356))
def face(row,y):
    ratio=phase(y)
    factor=1-.151*ratio
    out=[]
    for i,(d,z,m)in enumerate(row):
        if i<=15:h=-9.96-drop(y)+(z+9.96)*factor
        else:
            top=out[15][1]
            k=(0,.095,.665,.939,1)[i-16]
            h=(top-.063)*(1-k)-10.08*k
        out.append((d,h,m))
    return out

