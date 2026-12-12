import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from sexp import *
SYMDIR=r"C:\Program Files\KiCad\10.0\share\kicad\symbols"
_cache={}
def lib(name):
    if name not in _cache:
        p=os.path.join(SYMDIR,name+'.kicad_sym')
        if os.path.isdir(p):  # KiCad 10 may split libs into dirs
            raise SystemExit('dir lib '+p)
        _cache[name]=parse(open(p,encoding='utf8').read())
    return _cache[name]
def getsym(libname,sname):
    for s in find(lib(libname),'symbol'):
        if s[1]==sname: return s
    raise KeyError(sname)
def pins(libname,sname):
    s=getsym(libname,sname)
    ext=first(s,'extends')
    base=getsym(libname,ext[1]) if ext else s
    out=[]
    for u in find(base,'symbol'):
        for p in find(u,'pin'):
            at=first(p,'at'); out.append((first(p,'number')[1],first(p,'name')[1],str(p[1]),float(at[1]),float(at[2]),int(at[3]) if len(at)>3 else 0,float(first(p,'length')[1]),u[1], 'hide' if first(p,'hide') else ''))
    return s,out
if __name__=='__main__':
    for a in sys.argv[1:]:
        l,n=a.split(':')
        s,pp=pins(l,n)
        props={p[1]:p[2] for p in find(s,'property')}
        print('==',a,'ext' if first(s,'extends') else '',props.get('Footprint'),'|',props.get('ki_fp_filters'))
        def k(p):
            try: return (0,int(p[0]))
            except: return (1,p[0])
        for p in sorted(pp,key=k): print('  ',p)
