"""Rigorous enclosures for a common pair and a third prediction. No data input."""
from flint import ctx, arb
from pathlib import Path
import flint, hashlib, json
from fractions import Fraction
import sympy as sp
assert __debug__
ctx.prec=420
x,y,X,Y,L,R=sp.symbols('x y X Y L R',real=True)
P=(x+y)/(1+x*y)
def zero(a):
    assert sp.factor(a)==0,a
# t_x = X, t_y = Y
u=(X*L-x*Y*R)/(1+x*y)
v=y*u+Y*R
zero(u-X*L+x*v)
zero(v-y*u-Y*R)
zero((x*L+X*v).diff(L).subs(X**2,1-x*x).expand().subs(X**2,1-x*x)-P)
zero((Y*u-y*R).diff(R).subs(Y**2,1-y*y)+P)
zero((x*L+X*v).diff(R)-X*Y/(1+x*y))
zero((Y*u-y*R).diff(L)-X*Y/(1+x*y))
zero(1-P**2-((1-x**2)*(1-y**2))/(1+x*y)**2)
def exact(q):
    p=Fraction(q)
    return arb(p.numerator)/arb(p.denominator)
def enc(lo,b,hi):
    assert exact(lo)<b<exact(hi),(lo,b,hi)
    return (lo,str(b),hi)
m=exact('.31');K=1-m;T=exact('3.6').exp();Y3=arb(8).exp()
def mass(z):return m*(1+z)**3
def crm(z):
    Y=(8/(1+z)).exp()
    return (Y-1)*(Y3+T)/((Y+T)*(Y3-1))
def Ec(z):return (mass(z)+K*crm(z)).sqrt()
def g(z):return crm(z)/Ec(z)
def W(z):return 1/g(z)-1
z1=exact('.4');z2=arb(1)
D=W(z2)/W(z1)
known={'g1':enc('.74225',g(z1),'.74227'),'g2':enc('.35003',g(z2),'.35006'),'ratio':enc('5.3473',D,'5.3474')}
def diff(v):return ((v*z2).exp()-1)/((v*z1).exp()-1)-D
lo=exact('2.0588');hi=exact('2.0589')
assert diff(lo)<0<diff(hi)
v=lo.union(hi)
d=1/v
A=W(z1)/((z1*v).exp()-1)
q=(1/A-1).log()/v
known.update(delta_lo=enc('-0.001',diff(lo),'0'),delta_hi=enc('0',diff(hi),'0.001'),A=enc('.2715',A,'.2717'),d=enc('.4856',d,'.4859'),q=enc('.4789',q,'.4795'))
def Eq(z):
    b=K/(1+A*((z*v).exp()-1))
    return (b+(b*b+4*mass(z)).sqrt())/2
for i,z in enumerate([z1,z2]):
    assert Ec(z).overlaps(Eq(z))
known.update(crm72=enc('1.44575',Ec(exact('.72')),'1.44576'),exp72=enc('1.4478',Eq(exact('.72')),'1.4481'),crm2=enc('2.9245',Ec(arb(2)),'2.9248'),exp2=enc('2.9128',Eq(arb(2)),'2.9132'))
out=dict(source=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),bits=ctx.prec,flint=flint.__version__,sympy=sp.__version__,symbolic_zeros=7,enclosures=known,bracket=['2.0588','2.0589'])
Path("common_pair.json").write_text(json.dumps(out,indent=2,sort_keys=True)+'\n',encoding='utf-8')
print('ENCLOSURES',len(known),[(k,b[:25]) for k,(lo,b,hi) in known.items()])