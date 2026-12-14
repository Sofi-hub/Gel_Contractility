import numpy as np, sys
for v in ("466","063"):
    r=np.load(f"{v}.npz")["reg"]; d,vi,nu,ju=r[:,2],r[:,3],r[:,4],r[:,5]
    print(f"\n=== {v}: {len(r)} bordes a < 3 px del extremo de +-15")
    otro=np.isfinite(ju)&(np.fmin(np.abs(vi-ju),np.abs(nu-ju))>1.5)
    print(f"  juez en OTRO borde (>1.5 px de ambas): {otro.sum()}  juez sin borde: {(~np.isfinite(ju)).sum()}")
    ok=np.isfinite(ju)&~otro
    for nom,m in (("ambas miden",ok&np.isfinite(vi)&np.isfinite(nu)),):
        ev,en=vi[m]-ju[m],nu[m]-ju[m]
        print(f"  {nom}: n={m.sum()}")
        for lo,hi in ((0,1),(1,2),(2,3)):
            dd=d[m]; k=(dd>=lo)&(dd<hi)
            if k.sum(): print(f"    dist {lo}-{hi} px n={k.sum():4d}  |err| mediana viejo={np.median(np.abs(ev[k])):.3f} nuevo={np.median(np.abs(en[k])):.3f}  P95 viejo={np.percentile(np.abs(ev[k]),95):.3f} nuevo={np.percentile(np.abs(en[k]),95):.3f}")
        print(f"    nuevo mas cerca del juez: {np.mean(np.abs(en)<np.abs(ev))*100:.0f} %  empate(<0.005): {np.mean(np.abs(np.abs(en)-np.abs(ev))<0.005)*100:.0f} %")
    rec=ok&~np.isfinite(vi)&np.isfinite(nu)
    e=np.abs(nu[rec]-ju[rec])
    print(f"  columnas que SOLO mide el nuevo: {rec.sum()}  |err| mediana={np.median(e) if len(e) else np.nan:.3f}  P95={np.percentile(e,95) if len(e) else np.nan:.3f}")
    rec2=np.isfinite(ju)&~np.isfinite(vi)&np.isfinite(nu)&otro
    print(f"  ... y que SOLO mide el nuevo pero el juez ve otro borde: {rec2.sum()}")
    per=np.isfinite(vi)&~np.isfinite(nu); print(f"  columnas que pierde el nuevo: {per.sum()}")
