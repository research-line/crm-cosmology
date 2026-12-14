"""Independent, finite-interval entropy-clock checks for CRM V.
Requires standardmodel2018.dat from arXiv:1803.01038v2, anc/, beside this script.
Also checks the tabulated central QCD-sector sound speeds (HotQCD Table I).
All logarithms are natural. Inputs and extrema are discrete, not continuum bounds.
"""
from pathlib import Path
import math, json, hashlib, sys, platform
from decimal import Decimal as D, localcontext

here = Path(__file__).resolve().parent
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def point(t, g, i):
    return dict(row=i+1, T_GeV=t, gs=g)

def main(path):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    p = here / "standardmodel2018.dat"
    h = here / "hotqcd_t1_23.json"
    assert sha(p) == "a4bf5f18dacb084a00e7202a29c689b4ae385950cfeb00be69c98aeb30e8014b"
    report = json.loads(h.read_text("utf8"))
    assert report["sha256_tabulated_SM"] == sha(p)
    assert report["sources"]["1407.6387v2"]["sha256"] == "622a1f1e050dd2e1e9c97f5f31f459c56307b1bc0e158c40f702e2a31597a000"
    raw = [s.split() for s in p.read_text("utf8").splitlines() if s.strip() and not s.startswith("#")]
    assert all(len(row) == 5 for row in raw)
    T = [float(r[0]) for r in raw]
    g = [float(r[3]) for r in raw]
    assert all(t > 0 and math.isfinite(t) for t in T+g)
    assert all(a < b for a,b in zip(T,T[1:]))
    n = len(g)
    yy = [-math.log(t) for t in T]
    xx = [y - math.log(v)/3 for y,v in zip(yy,g)]
    assert all(a > b for a,b in zip(xx,xx[1:]))
    def span(i,j):
        # Rows increase with temperature. Read from j to i for cooling.
        w = math.log1p((T[j]-T[i])/T[i])
        b = math.log1p((g[j]-g[i])/g[i])/3
        assert w > 0 and w+b > 0
        j_fwd = w/(w+b)
        j_inv = 1+b/w
        checks = [abs(j_fwd - (yy[i]-yy[j])/(xx[i]-xx[j])),
                  abs(j_fwd*j_inv-1), abs((yy[i]-yy[j])-(xx[i]-xx[j])+b)]
        return dict(low=point(T[i],g[i],i), high=point(T[j],g[j],j), d_y=w, d_x=w+b, d_y_minus_d_x=-b,
                    dy_over_dx=j_fwd, dx_over_dy=j_inv, cross_error=max(checks))
    out = dict(python=platform.python_version(), source_sm=sha(p),source_hot=sha(h), rows=n,
               all_endpoints=span(0,n-1), kind="Central values, individual secants. No covariance or continuum inference.")
    def range_check(lo,hi,stride):
        pairs = [span(i,i+stride) for i in range(n-stride) if lo <= T[i] and T[i+stride] <= hi]
        assert pairs
        m = min(pairs, key=lambda a:a["dy_over_dx"])
        M = max(pairs, key=lambda a:a["dy_over_dx"])
        return dict(count=len(pairs),stride=stride, low=lo,high=hi, dy_dx_min=m,dy_dx_max=M,
                    g_decreases_with_T=sum(a["high"]["gs"]<a["low"]["gs"] for a in pairs),
                    max_algebra_error=max(a["cross_error"] for a in pairs))
    out["all_adjacent"]=range_check(0,1e18,1)
    out["QCD_band_SM"]=[range_check(0.10,0.40,k) for k in (1,2,4,8,16,32,64,128)]
    # Independently recompute from the printed decimal strings with 55-digit arithmetic.
    with localcontext() as ctx:
        ctx.prec=55
        max_deviation=0.
        last=None
        for i,row in enumerate(raw):
            temp=D(row[0]); gs=D(row[3])
            # x=-ln[(g_s T^3)^(1/3)] + const
            X=-(gs*temp**3).ln()/3; Y=-temp.ln()
            if i:
                ratio=float((last[1]-Y)/(last[0]-X))
                max_deviation=max(max_deviation,abs(ratio-span(i-1,i)["dy_over_dx"]))
            last=(X,Y)
        out["max_abs_vs_decimal55"]=max_deviation
    assert max_deviation < 1e-12
    assert out["all_adjacent"]["max_algebra_error"]<1e-9
    g0=2+7/8*6*4/11
    hi=106.75
    out["ideal_signed_offset"]=math.log(g0/hi)/3
    out["historical_step_examples"]=[]
    for w,gh,gl in [(2,61.75,17.25),(1,61.75,17.25),(.5,61.75,17.25),(.01,hi,g0)]:
        b=math.log(gh/gl)/3
        out["historical_step_examples"].append(dict(w=w,g_high=gh,g_low=gl,dy_over_dx=w/(w+b),dx_over_dy=1+b/w))
    # Counterexample. C^3 monotone log g change of 3B over any fixed interval.
    # Compact polynomial derivative chosen C^2 for this numerical illustration.
    # h(s)=(35/32)*(1-s^2)^3 for |s|<=1, zero outside, integral one.
    assert abs(35/32*2*(1-3/3+3/5-1/7)-1)<1e-14
    out["concentrated_peak_examples"]=[dict(epsilon=eps,
        max_dx_over_dy=1+(-out["ideal_signed_offset"])*35/(32*eps)) for eps in [1e-3,1e-5,1e-7]]
    tab=report["table1"]
    assert [int(r['MeV']) for r in tab]==list(range(130,301,5))
    qcd=[]
    for row in tab:
        Tm=int(row['MeV'])
        s=float(row['s_over_T3'])
        cv=float(row['C_V_over_T3'])
        c2=float(row['cs2'])
        qcd.append(dict(MeV=Tm,cs2=c2,thermal_3cs2=3*c2,ratio_s_Cv=s/cv,
                        difference=abs(s/cv-c2)))
    assert all(0<a["cs2"]<1 and a["difference"]<.004 for a in qcd)
    low=min(q["cs2"] for q in qcd)
    out["hotqcd_only"]=dict(count=len(qcd),first=qcd[0],last=qcd[-1],softest_ties=[q for q in qcd if q["cs2"]==low],
                            max_difference=max(q["difference"] for q in qcd), rows=qcd)
    for k in ["rows","ideal_signed_offset","max_abs_vs_decimal55","all_endpoints","all_adjacent"]:
        print(k,out[k])
    print("Selected SM band",out["QCD_band_SM"][0])
    print("QCD alone",len(qcd),out["hotqcd_only"]["softest_ties"])
    with path.open('x',encoding='utf-8') as fp:
        json.dump(out,fp,ensure_ascii=False,indent=2,allow_nan=False)
        fp.write("\n")

if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else here/"entropy_clock.json")
