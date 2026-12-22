import sys, cv2, json, numpy as np
o = sys.argv[1]; PXMM = 1200/25.4; out = {}
def rfit(t,p):
    t,p = np.array(t,float),np.array(p,float); k = np.ones(len(t),bool)
    for _ in range(8):
        a,b = np.polyfit(t[k],p[k],1); r = np.abs(p-(a*t+b)); k = r < max(2,2.5*np.median(r[k]))
    return a,b,float(k.mean()),float(np.std((p-(a*t+b))[k]))
for n in ("front","back"):
    im = cv2.imread(f"scans/red_mew_{n}_hq.png"); H,W = im.shape[:2]
    sat = cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2HSV),(0,0),2)[...,1]
    m = cv2.morphologyEx((sat>90).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41)))
    c,l,s,_ = cv2.connectedComponentsWithStats(m); i = 1+s[1:,4].argmax(); x,y,w,h = map(int,s[i,:4]); m = l==i
    L = {}
    for side in "LRTB":
        t,p = [],[]
        rng = range(y+int(h*.1),y+int(h*.9),6) if side in "LR" else range(x+int(w*.12),x+int(w*.88),6)
        for q in rng:
            z = np.flatnonzero(m[q] if side in "LR" else m[:,q])
            if len(z): t.append(q); p.append(z[0] if side in "LT" else z[-1])
        L[side] = rfit(t,p)
    def X(v,hz):   # vertical-ish x=a*y+b, horizontal-ish y=c*x+d
        a,b = L[v][:2]; c_,d = L[hz][:2]; yy = (c_*b+d)/(1-a*c_); return [a*yy+b,yy]
    Q = np.float32([X("L","T"),X("R","T"),X("R","B"),X("L","B")])
    cw = (np.linalg.norm(Q[1]-Q[0])+np.linalg.norm(Q[2]-Q[3]))/2; ch = (np.linalg.norm(Q[3]-Q[0])+np.linalg.norm(Q[2]-Q[1]))/2
    print(n,"edge fits",{k:(round(v[2],2),round(v[3],2)) for k,v in L.items()},"size mm %.2f x %.2f"%(cw/PXMM,ch/PXMM))
    P = 120; cw,ch = int(round(cw)),int(round(ch))
    M = cv2.getPerspectiveTransform(Q,np.float32([[P,P],[P+cw,P],[P+cw,P+ch],[P,P+ch]]))
    R = cv2.warpPerspective(im,M,(cw+2*P,ch+2*P),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); cv2.imwrite(f"{o}/{n}_rect.png",R)
    f = R.astype(np.float32); rec = {"cw":cw,"ch":ch,"pad":P}
    for side in "LRTB":
        ln = ch if side in "LR" else cw; res = {"white":[],"green":[],"frame":[]}
        for lo in np.arange(.12,.88,.04):
            a,b = P+int(ln*lo),P+int(ln*(lo+.04))
            strip = {"L":lambda:f[a:b,P:P+260],"R":lambda:f[a:b,P+cw-260:P+cw][:,::-1],"T":lambda:f[P:P+260,a:b].transpose(1,0,2),"B":lambda:f[P+ch-260:P+ch,a:b][::-1].transpose(1,0,2)}[side]()
            B,G,Rr = np.median(strip,0).T
            if n=="front":
                w_ = np.minimum(np.minimum(B,G),Rr); g_ = G-np.maximum(B,Rr)
                for nm,pr,th,lo_,hi_ in (("white",w_,150,85,145),("green",g_,18,85,170)):
                    seg = pr[lo_:hi_]; j = seg.argmax()
                    if seg[j]>th:
                        k = np.flatnonzero(seg>seg[j]*.6); k = k[np.abs(k-j)<16]; res[nm].append(((a+b)/2-P,float(lo_+k.mean())))
            else:
                ref = np.median(strip[:,30:110].reshape(-1,3),0); d = np.abs(np.median(strip,0)-ref).sum(1); j = np.flatnonzero(d[60:]>40)
                if len(j): res["frame"].append(((a+b)/2-P,float(60+j[0])))
        for nm,v in res.items():
            if len(v)>=5:
                p = np.array([q[1] for q in v]); md = np.median(p); mad = np.median(np.abs(p-md)); ok = np.abs(p-md)<=max(4,3*mad)
                rec[f"{nm}_{side}"] = float(np.mean(p[ok])); print(f"  {nm} {side}: {np.mean(p[ok]):.1f}px {np.mean(p[ok])/PXMM:.2f}mm sd {p[ok].std():.1f} used {ok.sum()}/{len(p)} of 19")
    for nm in ("white","green","frame"):
        for a,b in ("LR","TB"):
            if f"{nm}_{a}" in rec and f"{nm}_{b}" in rec:
                u,v = rec[f"{nm}_{a}"],rec[f"{nm}_{b}"]; print(f"  {nm} {a}/{b} = {100*u/(u+v):.1f}/{100*v/(u+v):.1f}")
    out[n] = rec
json.dump(out,open(o+"/m.json","w"),indent=1)
