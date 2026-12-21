import numpy as np, shapely.geometry as sg
from scipy.ndimage import gaussian_filter1d
def cad_outline(poly, st=0.2, sig=3.0, corner_r=30.0, verbose=True):
    """Rebuild a traced outline as straight walls (or a gentle arc for long bowed walls) joined by corner rounds
    fitted to the tracing. Removes pen jogs and wobble; keeps the real shape."""
    poly=sg.polygon.orient(poly,1.0); ring=sg.LineString(np.array(poly.exterior.coords)); L=ring.length
    Q=np.array([ring.interpolate(t).coords[0] for t in np.arange(0,L,st)]); n=len(Q)
    S=np.c_[gaussian_filter1d(Q[:,0],sig/st,mode='wrap'),gaussian_filter1d(Q[:,1],sig/st,mode='wrap')]
    d=np.gradient(S,axis=0); th=np.unwrap(np.arctan2(d[:,1],d[:,0])); k=np.abs(np.gradient(th))/st
    corner=k>1/corner_r
    s0=np.argmax(corner); idx=np.roll(np.arange(n),-s0); runs=[]; cur=[]
    for i in idx:
        if corner[i]:
            if cur: runs.append(cur); cur=[]
        else: cur.append(i)
    if cur: runs.append(cur)
    runs=[np.array(r) for r in runs if len(r)*st>=4]
    prims=[]
    for r in runs:
        P=Q[r]; c=P.mean(0); u=np.linalg.svd(P-c)[2][0]
        if (P[-1]-P[0])@u<0: u=-u
        v=np.array([-u[1],u[0]]); res=(P-c)@v; prim={'kind':'line','c':c,'u':u,'P':P}
        if len(r)*st>40:
            A=np.c_[2*P,np.ones(len(P))]; sol=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0]; cc=sol[:2]; R=np.sqrt(sol[2]+cc@cc)
            ra=np.linalg.norm(P-cc,axis=1)-R
            if R>150 and np.sqrt(np.mean(ra**2))<0.6*np.sqrt(np.mean(res**2)): prim={'kind':'arc','cc':cc,'R':R,'P':P}
        prims.append(prim)
    def proj(pr,p):
        if pr['kind']=='line': return pr['c']+pr['u']*((p-pr['c'])@pr['u'])
        w=p-pr['cc']; return pr['cc']+w/np.linalg.norm(w)*pr['R']
    def tangent(pr,p):
        if pr['kind']=='line': return pr['u']
        w=p-pr['cc']; t=np.array([-w[1],w[0]])/np.linalg.norm(w)
        return t if t@(pr['P'][-1]-pr['P'][0])>0 else -t
    m=len(prims); fil=[]
    for i in range(m):
        a,b=prims[i],prims[(i+1)%m]
        pa=proj(a,a['P'][-1]); ta=tangent(a,pa); pb=proj(b,b['P'][0]); tb=tangent(b,pb)
        M=np.c_[ta,-tb]
        if abs(np.linalg.det(M))<1e-3: fil.append(None); continue
        s_=np.linalg.solve(M,pb-pa); K=pa+ta*s_[0]
        da=-ta; db=tb                                            # from the corner back along a, forward along b
        phi=np.arccos(np.clip(da@db,-1,1)); bis=(da+db)/np.linalg.norm(da+db)
        # traced points of this corner (between the two runs)
        i0=runs[i][-1]; i1=runs[(i+1)%m][0]; ids=np.arange(i0,i1 if i1>i0 else i1+n)%n; C=Q[ids]
        lim=min(len(runs[i]),len(runs[(i+1)%m]))*st*0.45
        best=None
        for r in np.arange(0.5,80,0.25):
            tl=r/np.tan(phi/2)
            if tl>lim+np.linalg.norm(K-pa)+np.linalg.norm(K-pb): break
            O=K+bis*r/np.sin(phi/2); e=np.median(np.abs(np.linalg.norm(C-O,axis=1)-r)) if len(C) else 0   # median: ignores stray marks
            if best is None or e<best[0]: best=(e,r,tl,O)
        e,r,tl,O=best; Ta,Tb=K+da*tl,K+db*tl
        a0,a1=np.arctan2(*(Ta-O)[::-1]),np.arctan2(*(Tb-O)[::-1]); dd=(a1-a0+np.pi)%(2*np.pi)-np.pi
        arc=[O+r*np.array([np.cos(a0+dd*f),np.sin(a0+dd*f)]) for f in np.linspace(0,1,max(8,int(abs(dd)*r/0.4)))]
        fil.append({'Ta':Ta,'Tb':Tb,'arc':arc,'r':r,'e':e,'K':K})
        if verbose: print('  corner near (%.1f, %.1f): round r %.1f mm, fit %.2f mm'%(K[0],K[1],r,e))
    out=[]
    for i in range(m):
        pr=prims[i]; fs=fil[i-1]; fe=fil[i]
        p0=fs['Tb'] if fs else proj(pr,pr['P'][0]); p1=fe['Ta'] if fe else proj(pr,pr['P'][-1])
        if pr['kind']=='line':
            seg=[p0,p1]
        else:
            a0=np.arctan2(*(p0-pr['cc'])[::-1]); a1=np.arctan2(*(p1-pr['cc'])[::-1]); dd=(a1-a0+np.pi)%(2*np.pi)-np.pi
            seg=[pr['cc']+pr['R']*np.array([np.cos(a0+dd*f),np.sin(a0+dd*f)]) for f in np.linspace(0,1,60)]
        out+=list(seg)
        if fe: out+=fe['arc'][1:-1]
    P2=sg.polygon.orient(sg.Polygon(out).buffer(0),1.0)
    if verbose: print('  walls:',', '.join(('arc R%.0f'%p['R']) if p['kind']=='arc' else 'line' for p in prims))
    return P2
