import sys
from pathlib import Path
import numpy as np
R=Path.cwd(); sys.path.insert(0,str(R)); sys.path.insert(0,str(R/"tests"))
import referencia as ref
from src.output_paths import buscar_serie
for nom in ref.TODOS:
    d=R/"data"/"processed_data"/nom
    try:
        p=buscar_serie(d); df,at=ref.leer_serie(p)
    except Exception as e:
        print(f"{nom:28s} sin serie ({e})"); continue
    t=df["time_s"].to_numpy(float); dt=np.diff(t)
    print(f"{nom:28s} n={len(t):5d} retrocesos={int((dt<0).sum())} dt_min={np.nanmin(dt):.4f} dt_max={np.nanmax(dt):.4f} base={at.get('base_tiempo')} dur_pts={at.get('duracion_pts_s')} t_fin={t[-1]:.3f}")
