import sys,types
from ev import T,m2d
import compose
compose.D=sys.argv[1]; f=int(sys.argv[2]); s=compose.base(f)
def fr(scene,T,t,surf,overlays=False):
    c=m2d.cairo.Context(surf); c.set_source_surface(s,0,0); c.paint(); g=m2d.cairo.LinearGradient(0,0,0,760); g.add_color_stop_rgba(0,0,0,.05,.55); g.add_color_stop_rgba(1,0,0,.05,0); c.set_source(g); c.paint()
m2d.frame=fr
m2d.cover(types.SimpleNamespace(),T,["NE KADAR YAĞ,","O KADAR SAKAL!","HERKES BÖYLE SANIYO"],'#FF9A3C',sys.argv[3])
