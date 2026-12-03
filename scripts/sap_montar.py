#!/usr/bin/env python3
"""Arma el montaje de una lección SAP: sincroniza la grabación con la narración y marca dónde hacer zoom/recuadro.
Uso: python3 scripts/sap_montar.py cursos/<curso> M03-L06
Lee  cursos/<curso>/montaje/<id>.json (guía) y src/lessons/data/<id>.json (texto, duraciones de la voz)
Escribe src/lessons/data/<id>.json (piezas de video, recuadros, subtítulos) y public/<id>/<id>.srt"""
import json, sys, subprocess
curso, lid = sys.argv[1], sys.argv[2]
P = f"{curso}/src/lessons/data/{lid}.json"
d = json.load(open(P, encoding="utf-8")); g = json.load(open(f"{curso}/montaje/{lid}.json", encoding="utf-8"))
ENT, PAUSA = 3.6, 0.5
import os
def TAKE(i):  # usa la toma v2 si existe (piloto), si no la v1
    return "v2" if os.path.exists(f"{curso}/public/{lid}/audio/takes/{i:02d}_v2.mp3") else "v1"
def dur_audio(i):
    f = f"{curso}/public/{lid}/audio/takes/{i:02d}_{TAKE(i)}.mp3"
    return round(float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f])), 2)
out = 0.0; caps = []
for i, (s, m) in enumerate(zip(d["segs"], g["segs"]), 1):
    s["file"] = f"{lid}/audio/takes/{i:02d}_{TAKE(i)}.mp3"; s["dur"] = dur_audio(i)
    txt = s["texto"]; slot = round(s["dur"] + PAUSA, 2); s["slot"] = slot; s["start"] = round(out, 2)
    frac = lambda term: txt.index(term) / len(txt)
    # puntos clave: (segundo de la narración dentro del tramo, segundo de la grabación)
    pts = [(0.0, m["srcStart"])] + [(round(max(0.2, frac(t) * s["dur"] - 0.3), 2), v) for t, v in m["way"]] + [(slot, m["srcEnd"])]
    pts2 = []
    for t, v in pts:  # tiempos de narración crecientes; grabación nunca hacia atrás
        if pts2 and t <= pts2[-1][0]: t = pts2[-1][0] + 0.05
        if pts2 and v < pts2[-1][1]: v = pts2[-1][1]
        pts2.append((t, v))
    s["pieces"] = []
    for (t0, v0), (t1, v1) in zip(pts2, pts2[1:]):
        dd = t1 - t0; rate = (v1 - v0) / dd if dd > 0 else 0
        s["pieces"].append({"at": round(t0, 2), "dur": round(dd, 2), "src": round(v0, 2), "rate": round(min(rate, 4.0), 3)})
    s["hl"] = [{"at": round(max(0, frac(t) * s["dur"] - 0.4), 2), "dur": 3.4, "rect": r, "zoom": z} for t, r, z in m["hl"]]
    for k in ("ancla", "play"): s.pop(k, None)
    w = txt.split(); ch = [" ".join(w[j:j+9]) for j in range(0, len(w), 9)]; tot = sum(len(c) for c in ch); t = out
    for c in ch:
        dd = s["dur"] * len(c) / tot; caps.append({"text": c, "s": round(t, 2), "e": round(t + dd, 2)}); t += dd
    out += slot
d["videoSeg"] = round(out, 2); d["caps"] = caps
json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def ts(x):
    x += ENT; h = int(x // 3600); mi = int(x % 3600 // 60); sec = x % 60
    return f"{h:02}:{mi:02}:{int(sec):02},{int(round((sec-int(sec))*1000)):03}"
open(f"{curso}/public/{lid}/{lid}.srt", "w", encoding="utf-8").write("".join(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{c['text']}\n\n" for i, c in enumerate(caps, 1)))
print(lid, "video", d["videoSeg"], "s;", sum(len(s['hl']) for s in d['segs']), "recuadros")
