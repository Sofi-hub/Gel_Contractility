import sys
from pathlib import Path
import cv2, numpy as np
R=Path.cwd(); sys.path.insert(0,str(R)); sys.path.insert(0,str(R/"tests"))
import referencia as ref
from src.output_paths import buscar_serie
for nom,(vid,_,_) in ref.TODOS.items():
    cap=cv2.VideoCapture(str(ref.CRUDOS/vid)); n=0; pts=[]; nulos=0
    declarado=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    while cap.grab():
        pts.append(cap.get(cv2.CAP_PROP_POS_MSEC)/1000); n+=1
    cap.release(); pts=np.array(pts)
    df,_=ref.leer_serie(buscar_serie(R/"data"/"processed_data"/nom))
    print(f"{nom:28s} grab={n:5d} declarado={declarado:5d} serie={len(df):5d} pts_no_crecientes={int((np.diff(pts)<=0).sum())}")
