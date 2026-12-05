#!/usr/bin/env python3
"""OCR de una grabación SAP cada 1.5 s -> ocr/<curso>/<LID>.json {t: [[x,y,w,h,texto],...]}
Uso: python3 scripts/sap_ocr.py <ruta/grabacion.mp4> <salida.json>"""
import json, os, subprocess, sys, tempfile, glob
from rapidocr_onnxruntime import RapidOCR
src, out = sys.argv[1], sys.argv[2]
STEP = float(os.environ.get("OCR_STEP","1.5")); SC = float(os.environ.get("OCR_SCALE","1"))
tmp = tempfile.mkdtemp()
subprocess.run(["ffmpeg","-v","error","-i",src,"-vf",f"fps=1/{STEP},scale=iw/{SC}:-1","-q:v","3",f"{tmp}/f%04d.jpg"],check=True)
ocr = RapidOCR(); res = {}
for i, f in enumerate(sorted(glob.glob(f"{tmp}/f*.jpg"))):
    r, _ = ocr(f); t = round(i * STEP, 1)
    res[t] = [[int(b[0][0]*SC), int(b[0][1]*SC), int((b[2][0]-b[0][0])*SC), int((b[2][1]-b[0][1])*SC), tx] for b, tx, c in (r or []) if float(c) > 0.5]
    os.remove(f)
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(res, open(out, "w"), ensure_ascii=False)
print(out, len(res))
