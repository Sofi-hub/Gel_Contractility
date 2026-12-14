import sys, subprocess, json
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,str(R/"tests")); sys.path.insert(0,str(R)); sys.path.insert(0,str(R/"scripts"))
import referencia as ref
OUT=Path(sys.argv[1]); refj=ref.cargar_referencia(); res={}
for n,(vid,extra,frec) in ref.VIDEOS.items():
    o=OUT/n
    subprocess.run([sys.executable,"main.py","--video",str(ref.CRUDOS/vid),"--output-dir",str(o),"--base-tiempo","pts",*extra],cwd=R,capture_output=True,check=True)
    s=o/f"serie_temporal_{Path(vid).stem}.xlsx"
    h=ref.huella(s,frec); vie=refj[n] if n in refj else refj.get("videos",{}).get(n)
    d=ref.diferencias(vie,h); res[n]=d
    print(n, "IDENTICO" if not d else d, flush=True)
json.dump(res,open(OUT/"dif.json","w"),indent=1,default=str)
