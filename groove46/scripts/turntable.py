import math
import numpy as np,manifold3d as m,trimesh
M=m.Manifold
def cyl(x,y,z,h,r,n=128,r2=-1):return M.cylinder(h,r,r2,n).translate([x,y,z])
def pill(x,y,u,v,r,z,h):
 return M.hull_points(np.array([[a+r*math.cos(q),b+r*math.sin(q),t] for a,b in [(x,y),(u,v)] for q in np.arange(32)*math.pi/16 for t in [z,z+h]]))
def rr(x,y,w,d,r,z,h):
 return m.CrossSection.square([w-2*r,d-2*r],True).offset(r,m.JoinType.Round,2,64).extrude(h).translate([x,y,z])
C=(-7,6);P=(25,21)
def at(z,h,r):return cyl(*C,z,h,r,240)
# Platter lip, finger access, level annular track, NFC pocket
base=rr(0,0,68,68,5,0,5)-at(4.4,3,24)-at(2.7,4,16.65)
base-=cyl(-33,6,2.7,4,8,96)
base-=rr(-7,-26,38.8,11.8,1.85,4.65,2)
base+=at(2.5,4.35,1.95)+cyl(*C,6.85,.45,1.95,128,1.58)
base+=cyl(*P,4.85,2.75,5.3)+cyl(*P,7.5,3.45,1.6)+cyl(*P,10.95,.35,1.6,96,1.32)
for j in range(4):base-=pill(21,-28+j*2.6,28,-28+j*2.6,.6,4.35,2)
# underbody relief, keep continuous rail and solid cores
for x,y,w,d in [(0,0,62,62)]:
 base-=rr(x,y,w,d,4,-.5,1.8)-cyl(*C,-1,4,5)-cyl(*P,-1,4,7.5)
arm=cyl(0,0,0,2.8,4.55)-cyl(0,0,-1,6,1.88)
arm+=pill(0,-3.75,0,-19,1.48,0,2.45)+pill(0,-19,-5,-27,1.48,0,2.45)
arm+=rr(0,0,5.9,8.4,1,0,3.25).rotate([0,0,-25]).translate([-5.65,-28.55,0])
arm+=pill(0,3.6,0,6.9,1.45,0,2.4)+cyl(0,7.15,0,3.55,2.95)
arm-=cyl(0,7.15,2.92,1,1.5)
arm-=pill(0,-6.6,0,-17,.5,1.88,1)
arm-=cyl(0,0,-1,7,1.88)
record=at(4.4,1.6,23)-at(4,3,2.15)
tag=at(3.35,1.05,15)-at(3,2,2.75)
badge=rr(-7,-26,38,11,1.55,4.65,.25)
def install(a):return arm.rotate([0,0,a]).translate([*P,7.6])
def check(x):return round(x.volume(),7)
