import aerosandbox as asb, aerosandbox.numpy as np, sys, json
def run(wing_xsecs, alpha=4, name=''):
    w=asb.Wing(name='w',symmetric=True,xsecs=wing_xsecs)
    ap=asb.Airplane(wings=[w], s_ref=w.area(), c_ref=w.mean_aerodynamic_chord(), b_ref=w.span(),
                    xyz_ref=[w.aerodynamic_center()[0]*0,0,0])
    out={}
    for a in [0,alpha]:
        op=asb.OperatingPoint(velocity=10,alpha=a)
        v=asb.VortexLatticeMethod(ap,op,spanwise_resolution=16,chordwise_resolution=8,spanwise_spacing_function=np.cosspace).run()
        out[a]=v
    CLa=(out[alpha]['CL']-out[0]['CL'])/np.radians(alpha)
    Cma=(out[alpha]['Cm']-out[0]['Cm'])/np.radians(alpha)
    xnp=-Cma/CLa*w.mean_aerodynamic_chord()
    CL=out[alpha]['CL']; CDi=out[alpha]['CD']
    print(name,'S',w.area(),'AR',w.aspect_ratio(),'CL0',out[0]['CL'],'CLa',CLa,'xnp',xnp,'e',CL**2/(np.pi*w.aspect_ratio()*CDi),'Cm0',out[0]['Cm'])
flat=asb.Airfoil('naca0012')
run([asb.WingXSec(xyz_le=[0,0,0],chord=0.2,airfoil=flat),asb.WingXSec(xyz_le=[0,0.6,0],chord=0.2,airfoil=flat)],name='rect6')
run([asb.WingXSec(xyz_le=[0,0,0],chord=0.1,airfoil=flat),asb.WingXSec(xyz_le=[0,1.0,0],chord=0.1,airfoil=flat)],name='rect20')
cam=asb.Airfoil('naca2310')
import math
run([asb.WingXSec(xyz_le=[0,0,0],chord=0.3,airfoil=cam),asb.WingXSec(xyz_le=[0.6*math.tan(math.radians(25)),0.6,0.6*math.tan(math.radians(2))],chord=0.15,twist=-3,airfoil=cam)],name='swept')
