"""Two exact, calibrated values and one held-out prediction. Synthetic."""
import json, hashlib, platform
from pathlib import Path
import mpmath as mp
import sympy as sy
assert __debug__
a,k,d,t,T,A,B,p,x,y,Y,R=sy.symbols("a k d t T A B p x y Y R",positive=True)
def schwarz(f,a):
    h=f.diff(a,2)/f.diff(a)
    return sy.factor(h.diff(a)-h*h/2)
def zero(f): assert sy.simplify(sy.cancel(sy.together(f)))==0
Z=sy.exp(2*k*a)
S=(Z-1)/(Z+T)
G=1/(1+A*sy.exp((1/a-1)/d))
zero(schwarz(S,a)+2*k*k)
zero(schwarz(G,a)+1/(2*d*d*a**4))
C=(Y-1)*(R+T)/((R-1)*(Y+T))
zero(C/(1-C)-(Y-1)*(R+T)/((R-Y)*(1+T)))
U=C*(R-1)/(Y-1)
zero(T-(R-U*Y)/(U-1))
Gp=(1+A)/(1+A*Y)
zero(1/Gp-1-A/(1+A)*(Y-1))
mp.mp.dps=112
m=mp.mpf
def fmt(x):return mp.nstr(x,44)
def crm(z,k,t):
    T=mp.exp(2*k*t)
    return mp.expm1(2*k/(1+z))*(mp.exp(2*k)+T)/((mp.exp(2*k/(1+z))+T)*mp.expm1(2*k))
def expq(z,q,d):return (1+mp.exp(-q/d))/(1+mp.exp((z-q)/d))
def E(z,bg,which,params):
    m0,r=bg
    a=1/(1+z);M=m0/a**3+r/a**4;K=1-m0-r
    if which=='C':return mp.sqrt(M+K*crm(z,*params))
    b=K*expq(z,*params)
    return (b+mp.sqrt(b*b+4*M))/2
def find(f,target):
    lo=m(0);hi=m(1)
    while f(hi)<target:
        hi*=2
        if hi>10000:raise ArithmeticError('root bracket')
    for _ in range(345):
        mid=(lo+hi)/2
        if f(mid)<target:lo=mid
        else:hi=mid
    ans=(lo+hi)/2
    assert abs(f(ans)/target-1)<m("1e-96")
    return ans
def inv(z,y,bg,which):
    # Both input lists follow increasing redshift. Internally reverse for C.
    m0,r=bg
    s=[(e*e-m0*(1+x)**3-r*(1+x)**4)/(1-m0-r) for e,x in zip(y,z)]
    if which=='C':
        s1,s2=s[::-1];a1,a2=[1/(1+i) for i in z[::-1]]
        if not 0<s1<s2<1:return 'C1'
        D=s2*(1-s1)/(s1*(1-s2))
        if D<=a2*(1-a1)/(a1*(1-a2)):return 'C2'
        sh=mp.sinh
        k=find(lambda k:sh(k*a2)*sh(k*(1-a1))/(sh(k*a1)*sh(k*(1-a2))),D)
        Y3=mp.exp(2*k);Y1=mp.exp(2*k*a1)
        U=s1*(Y3-1)/(Y1-1)
        if not 1<U<Y3/Y1:return 'C3'
        return k,mp.log((Y3-U*Y1)/(U-1))/(2*k)
    g1,g2=[b/e for b,e in zip(s,y)]
    if not 0<g2<g1<1:return 'G1'
    W1,W2=1/g1-1,1/g2-1
    if W2/W1<=z[1]/z[0]:return 'G2'
    v=find(lambda v:mp.expm1(v*z[1])/mp.expm1(v*z[0]),W2/W1)
    A=W1/mp.expm1(v*z[0])
    if not 0<A<1:return 'G3'
    return mp.log(1/A-1)/v,1/v
def pair(z,bg,which,param,ztest):
    y=[E(i,bg,which,param) for i in z]
    res=inv(z,y,bg,which)
    assert not isinstance(res,str),(which,param,res)
    err=max(abs(a-b) for a,b in zip(res,param))
    assert err<m("1e-66"),(err,param)
    other='G' if which=='C' else 'C'
    b=inv(z,y,bg,other)
    if isinstance(b,str):return err,b
    match=max(abs(E(i,bg,other,b)-e) for i,e in zip(z,y))
    assert match<m("1e-72")
    A=E(ztest,bg,which,param);B=E(ztest,bg,other,b)
    return err,dict(model=which,params=list(map(fmt,param)),background=list(map(fmt,bg)),redshift=list(map(fmt,z)),E=list(map(fmt,y)),other=other,recovered=list(map(fmt,b)),match_error=fmt(match),test_z=fmt(ztest),forecast=[fmt(A),fmt(B)],difference=fmt(A-B))
def vals(*p):return tuple(map(m,p))
errs=[];common=[];counts={}
for bg in [vals('.31',0),vals('.27','.00009')]:
    for zpair in [vals('.4',1),vals('.16',2),vals('.15','.48')]:
        for which,params in [('C',[(4,'.45'),('.2','-1.6'),(26,'.57'),(11,'.45'),(1,2),('6','.7')]),('G',[('.68','.82'),('-.13',1),('1.55','.24'),('.7','.10'),('-.38','.12'),('0','8')])]:
            for par in params:
                err,v=pair(zpair,bg,which,vals(*par),m('.72'))
                errs.append(err)
                key=which+' also '+v['other'] if isinstance(v,dict) else v
                counts[key]=counts.get(key,0)+1
                if isinstance(v,dict):common.append(v)
print('SHARED',len(common),'of',len(errs),counts,fmt(max(errs)))
if common: print('EXAMPLE',common[0])
assert len(common)>0
assert abs(m(common[0]['difference']))>m('0.00001')
out=dict(source=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),python=platform.python_version(),sympy=sy.__version__,mp=mp.__version__,dps=mp.mp.dps,symbolic_zeros=5,roundtrips=len(errs),counts=counts,max_parameter_error=fmt(max(errs)),shared=common)
Path('calibrated_switches.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n',encoding='utf8')