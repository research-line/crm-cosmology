"""Independent finite checks for the saturation paper. No astronomical data."""
import json, hashlib, platform
from pathlib import Path
import sympy as sy
import mpmath as mp
assert __debug__
x,y,k,e,a,p,q,c,z,w,G,h,r,t,s,b,L=sy.symbols("x y k e a p q c z w G h r t s b L",real=True)
P=sy.pi
results={}
def ck(key,expr):
    val=sy.factor(sy.cancel(sy.together(sy.simplify(expr))))
    if val!=0:
        val=sy.factor(val.replace(lambda n:n.is_Pow and n.exp==sy.Rational(1,2), lambda n:sy.sqrt(sy.factor(n.base))))
    assert val==0,(key,val)
    results[key]=str(val)
M=(x+y)/(1+x*y)
od=lambda u:(1+u)/(1-u)
ck("quotient",od(M)-od(x)*od(y))
ck("boundary",M.diff(x).subs(x,1)-1/od(y))
ck("generator",M.diff(y).subs(y,0)-(1-x*x))
ck("abel",M.diff(y)*(1-y*y)-(1-M*M))
phi=(sy.atanh(x)+e*x)/(1+e)
be=(1+e)*(1-x*x)/(1+e*(1-x*x))
ck("collar_generator",be*phi.diff(x)-1)
ck("collar_rate",be.diff(x).subs(x,1)+2*(1+e))
ck("collar_B",2*sy.atanh(x)-2*(1+e)*phi+2*e*x)
f=lambda x:x/sy.sqrt(1-x*x)
g=lambda x:x/sy.sqrt(1+x*x)
C=g(f(x)+f(y))
# Simplify the diagonal only after both partial derivatives.
expr=sy.diff(C,x,2).subs(y,x)
j=3*x*(3*x*x-1)/((1-x*x)*(1+3*x*x)**sy.Rational(5,2))
# See the remaining positive factors on this domain via x=sin(arctan(p)).
xp=p/sy.sqrt(1+p*p)
ck("algebraic_diagonal",expr.subs(x,xp)-j.subs(x,xp))
ck("limit_algebraic",sy.limit((1-x)*j,x,1,dir='-')-sy.Rational(3,32))
ang=sy.atan(p+q)/a
ap=lambda l: a*(1+p*p)*sy.diff(l,p)
ad=sy.factor(ap(ap(ang)).subs(q,p))
ck("partial_arctan",ad-2*a*p*(1+p*p)*(2*p*p-1)/(1+4*p*p)**2)
ck("limit_arctan",sy.limit(ad.subs(a,P/2)*2/(P*p),p,sy.oo)-sy.Rational(1,4))
ck("tangent_pole",sy.limit(r*sy.tan(P*(1-r)/2),r,0,dir='+')-2/P)
F=-k*(x-x**3/3)
ck("cubic",-F.diff(x)-k*(1-x*x))
ck("wall_static",sy.diff(k*(1-x*x),x)*k*(1-x*x)-sy.diff(k**2*(1-x*x)**2/2,x))
ck("CPL_zero",(-sy.Rational(85,100)-sy.Rational(35,100)*(1-a)+1).subs(a,sy.Rational(4,7)))
v=2*b*t/(1+b*t)-1
ck("running_odds",od(v)-b*t)
ck("running_clock",v.diff(t)/(1-v*v)-1/(2*t))
ck("LQC",4*((1-x)/2)*(1-(1-x)/2)-(1-x*x))
ck("LQC_dt",(-2/r)*(-3*(1+w)*r*(1-x)/2)-3*(1+w)*(1-x))
rate=k*a*h*(1-x*x)
u0=(G*(1+x)+rate)/2
v0=(G*(1-x)-rate)/2
ck("rates_sum",u0+v0-G)
ck("rates_master",u0*(1-x)-v0*(1+x)-rate)
ck("rates_positivity",v0-(1-x)*(G-k*a*h*(1+x))/2)
ck("rates_curve",sy.diff(sy.tanh(k*(a-t)),a)*a*h-rate.subs(x,sy.tanh(k*(a-t))))
ck("spin_marginal",sy.exp(h+z)+sy.exp(h-z)-2*sy.exp(h)*(sy.exp(z)+sy.exp(-z))/2)
ck("prior_adjustment",(p*q/c)/(1+p*q/c)-p*q/(c+p*q))
ck("fixed_projection",sy.Matrix([[0,1],[0,0]]).__mul__(sy.Matrix([[0,0],[1,0]]))[0,0]-1)
clamp=lambda v:max(-1,min(1,v))
f=sy.Rational(3,4)
assert [clamp(clamp(f+f)-f),clamp(f+clamp(f-f))]==[sy.Rational(1,4),f]
mp.mp.dps=145
m=mp.mpf
def fmt(x,d=21):return mp.nstr(x,d)
def R(x): return (1+x)/(1-x)
def delta(C,x,y):return mp.log(R(C)/(R(x)*R(y)))
def inv(f,t):
    l=m(-1)
    r=m(1)
    for i in range(477):
        x=(l+r)/2
        if f(x)<t:l=x
        else:r=x
    return (l+r)/2
U=[m(x) for x in ('-.97','-.51','-.004','0','.09','.77','.97')]
tests=[]
for eps in map(m,('-.95','-.25','.125','3')):
    f=lambda x:(mp.atanh(x)+eps*x)/(1+eps)
    err=ferr=m(0)
    for x in U:
        for y in U:
            C=inv(f,f(x)+f(y))
            d=delta(C,x,y)
            err=max(err,abs(d-2*eps*(x+y-C)))
            assert abs(d)<=2*abs(eps)
            assert abs(C-(x+y)/(1+x*y))<=2*mp.tanh(abs(d)/4)+m("1e-100")
        v=1-m("1e-47")
        j=inv(f,f(v)+f(x))
        ferr=max(ferr,abs((1-j)/(1-v)-mp.exp(-2*(1+eps)*f(x))))
    v=1-m("1e-32")
    D=delta(inv(f,2*f(v)),v,v)
    assert err<m("1e-115") and ferr<m("1e-37") and abs(D/(2*eps)-1)<m("1e-29")
    tests.append(dict(eps=fmt(eps),n=len(U)**2,max_error=fmt(err),edge_tests=len(U),edge_error=fmt(ferr),D_over_signed_E=fmt(D/(2*eps),40)))
def bump(y):
    return mp.exp(1-1/(1-y*y)) if abs(y)<1 else m(0)
def u(t):
    return mp.sign(t)*(bump(4*(abs(t)-2))-bump(4*(abs(t)-1)))
btests=[]
for d,L in [(m(1)/16,m(1)),(m(2),m(32))]:
    assert d*32/mp.e/L<1
    F=lambda t:mp.tanh(t+d*u(t/L))
    D=delta(F(2*L),F(L),F(L))
    assert abs(D-6*d)<m("1e-76")
    hidden=0
    if L>1:
        assert 3*L/4>2*mp.atanh(m(".999")) and D>11
        for x in U+[m('-.999'),m('.999')]:
            for y in U+[m('-.999'),m('.999')]:
                assert abs(delta(F(mp.atanh(x)+mp.atanh(y)),x,y))<m("1e-128")
                hidden+=1
    btests.append(dict(amplitude=fmt(d),scale=fmt(L),D=fmt(D),D_over_E=fmt(D/(2*d)),visible_zero_pairs=hidden,upper_derivative=fmt(d*32/mp.e/L)))
corners=[]
for rs in ['1e-4','1e-14','1e-26']:
    r=m(rs);x=1-r
    for lab,ff,gg,target in [('algebraic',lambda v:v/mp.sqrt(1-v*v),lambda v:v/mp.sqrt(1+v*v),m(3)/32),('arctan',lambda v:mp.tan(mp.pi*v/2),lambda v:(2/mp.pi)*mp.atan(v),m(1)/4)]:
        partial=r*mp.diff(lambda z:gg(ff(z)+ff(x)),x,2)
        assert abs(partial-target)<4*r
        corners.append(dict(r=rs,profile=lab,r_partial=fmt(partial,42),limit=fmt(target)))
out=dict(script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),python=platform.python_version(),sympy=sy.__version__,mpmath=mp.__version__,dps=mp.mp.dps,zeros=results,clamp=['1/4','3/4'],lower=tests,upper=btests,limits=corners)
Path('saturation_checks.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n',encoding='utf8')
print('SATURATION',len(results),'SYMBOLIC,',len(tests)*len(U)**2,'FIRST EXAMPLE,',len(tests)*len(U),'EDGE,',btests,'LIMITS',corners[-2:],flush=True)