"""Coordinates for TikZ in the saturation manuscript. No astronomical sample."""
from math import sqrt,sinh,log,exp,expm1
from pathlib import Path
import json
assert __debug__
A=json.loads(Path('calibrated_switches.json').read_text('utf-8'))['shared'][0]
assert A['params']==['4.0','0.45'] and A['model']=='C'
q,d=map(float,A['recovered'])
def signal(z):
    M=.31*(1+z)**3
    Y=exp(8/(1+z));T=exp(3.6)
    S=(Y-1)*(exp(8)+T)/((exp(8)-1)*(Y+T))
    Ec=sqrt(M+.69*S)
    b=.69*(1+exp(-q/d))/(1+exp((z-q)/d))
    Eq=.5*(b+sqrt(b*b+4*M))
    return Ec,Eq,100*(Eq/Ec-1)
def bump(x):
    return exp(1-1/(1-x*x)) if abs(x)<1 else 0
def u(t):return bump(4*(t-2))-bump(4*(t-1))
def dense(p,i):
    v=[]
    for j,(x,*ys) in enumerate(p):
        if j>0 and j<len(p)-1 and p[j-1][i]==ys[i-1]==p[j+1][i]:continue
        v.append('('+format(x,'.5f').rstrip('0').rstrip('.')+','+(format(ys[i-1],'.6f').rstrip('0').rstrip('.') if abs(ys[i-1])>=0.0000005 else '0')+')')
    return '\n'.join(''.join(v[i:i+7]) for i in range(0,len(v),7))
x1=[(j/160,u(j/160),u(2*j/160)-2*u(j/160)) for j in range(401)]
x2=[(j/100,*signal(j/100)) for j in range(201)]
assert max(a[-1] for a in x1)==3 and x1[160][1]==-1 and x1[320][1]==1
assert all(abs(x2[i][-1])<2e-12 for i in [0,40,100])
assert abs(x2[72][1]-float(A['forecast'][0]))<1e-14 and abs(x2[72][2]-float(A['forecast'][1]))<1e-14
out=dict(b=dense(x1,1),delta=dense(x1,2),e1=dense(x2,1),e2=dense(x2,2),pct=dense(x2,3))
Path("v5_coords.json").write_text(json.dumps(out,indent=2)+'\n')
print(list(map(lambda x:tuple(round(j,7) for j in x),[min(x2,key=lambda v:v[-1]),max(x2,key=lambda v:v[-1]),x2[72],x2[200]])),min(i[2] for i in x1),max(i[2] for i in x1))