"""OCC 의 기본 부피 적분은 구멍 많은 원뿔 면에서 수십 cm3 씩 틀림 (수조에서 1,626 을 1,470 이나 1,896 으로 냄).
나눠서 적분하는 쪽(오차 1e-4)으로 cadquery 의 부피·무게 중심·관성을 바꿔 끼움. 모든 스크립트가 cadquery 다음에 import."""
import cadquery as cq
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
def props(s):
    g=GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped,g,1e-4,False,False); return g
def _v(self,tol=None): return props(self).Mass()
def _c(self,*a): 
    if not self.Solids(): return _c0(self)
    p=props(self).CentreOfMass(); return cq.Vector(p.X(),p.Y(),p.Z())
def _m(o):
    m=props(o).MatrixOfInertia(); return [[m.Value(i,j) for j in (1,2,3)] for i in (1,2,3)]
_c0=cq.Shape.Center
cq.Shape.Volume=_v; cq.Shape.Center=_c; cq.Shape.matrixOfInertia=staticmethod(_m)
