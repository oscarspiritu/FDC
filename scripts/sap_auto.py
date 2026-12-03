#!/usr/bin/env python3
"""Montaje automático de una lección SAP: tiempos de la guía + OCR de la grabación para ubicar campos/botones.
Uso: python3 scripts/sap_auto.py cursos/<curso> <LID> <ocr.json> "<Curso>" "<Módulo>" "<Título>"
Escribe montaje/<LID>.json y src/lessons/data/<LID>.json (esqueleto); luego corre sap_montar.py."""
import json, re, subprocess, sys, unicodedata
curso, lid, ocrf, nom_curso, nom_mod, titulo = sys.argv[1:7]
voz = json.load(open(f"{curso}/voz/{lid}.json", encoding="utf-8"))
ocr = {float(k): v for k, v in json.load(open(ocrf, encoding="utf-8")).items()}
dur_vid = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{curso}/public/{lid}/grabacion.mp4"]))
def norm(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii","ignore").decode())
LABELS = ["Log off","Ver en consultar","Crear Factura","Crear con referencia","Flujo de documentos","Historial de pedido","Grabar como variante","Contabilizar SM","Contabilizar EM","Contabilizar","Simular","Verificar","Tomar","Solicitante","Material","Cantidad","Importe","Picking","Condiciones","Información Global","Visualizar pool","Ejecutar búsqueda","Borrar bloqueo de factura","Tratar partidas abiertas","Partidas abiertas","Nº pedido cliente","Número pedido cliente","Deudor","Datos de control","Dirección","Convertir en número","Tabla dinámica","Insertar","Favoritos","Insertar carpeta","Insertar transacción","Modificar layout","Cancelar","Consultar","Editar cliente"]
def terms(txt):
    out = []
    for m in re.finditer(r"[A-Z0-9][A-Z0-9_\-/.]{3,}[A-Z0-9]", txt):
        w = m.group(0)
        if re.fullmatch(r"20\d\d", w) or not (re.search(r"\d", w) or len(w) >= 4): continue
        out.append(w)
    for m in re.finditer(r"\b\d{3,}\b", txt):
        if not re.fullmatch(r"20\d\d", m.group(0)): out.append(m.group(0))
    for m in re.finditer(r"«([^»]+)»", txt): out.append(m.group(1))
    for lab in LABELS:
        if lab in txt: out.append(lab)
    for m in re.finditer(r"(?:campo|columna|pestaña|botón|clic en|opción|menú|ventana|casilla)\s+(?:de\s+|el\s+|la\s+|los\s+)?([A-ZÁÉÍÓÚ][\wáéíóúñ./-]*(?:\s+[A-ZÁÉÍÓÚ][\wáéíóúñ./-]*){0,2})", txt):
        out.append(m.group(1))
    seen = []; 
    for w in out:
        if w in txt and w not in seen and not any(w != s and w in s for s in seen): seen.append(w)
    return sorted(seen, key=lambda w: txt.index(w))
def find(term, tm, win=3.0):
    """Busca el término en los cuadros OCR cercanos al instante tm de la grabación; devuelve el más cercano."""
    nt = norm(term)
    if len(nt) < 3: return None
    best = None
    for t in sorted(ocr):
        if abs(t - tm) > win: continue
        for x, y, w, h, tx in ocr[t]:
            nx = norm(tx)
            if nt in nx:
                if y < 40 and w > 900: continue  # barra de título
                i = nx.index(nt); rx = int(x + w * i / len(nx)); rw = max(int(w * len(nt) / len(nx)), 40)
                cand = (abs(t - tm), t, [max(rx - 6, 0), max(y - 4, 0), min(rw + 12, 1900), h + 8])
                if best is None or cand[0] < best[0]: best = cand
    return best[1:] if best else None
segs = []; gsegs = []
for i, v in enumerate(voz):
    s0 = float(v["inicio_seg"]); s1 = float(voz[i+1]["inicio_seg"]) if i + 1 < len(voz) else dur_vid
    s0 = min(s0, dur_vid); s1 = min(max(s1, s0), dur_vid)
    txt = v["text"]; way = []; hl = []; last = s0
    for term in terms(txt):
        tm = s0 + (txt.index(term) / max(len(txt), 1)) * (s1 - s0)
        r = find(term, tm)
        if not r: continue
        t, rect = r
        if len(hl) < 4 and (not hl or abs(txt.index(term) - txt.index(hl[-1][0])) > 25): hl.append([term, rect, rect[2] < 700])
    way.sort(key=lambda a: txt.index(a[0]))
    gsegs.append({"srcStart": round(s0, 1), "srcEnd": round(s1, 1), "way": way, "hl": hl})
    segs.append({"texto": txt})
json.dump({"_nota": "Generado por sap_auto.py (OCR + tiempos de la guía)", "segs": gsegs}, open(f"{curso}/montaje/{lid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"id": lid, "curso": nom_curso, "modulo": nom_mod, "titulo": titulo, "videoSeg": 0, "segs": segs, "caps": []}, open(f"{curso}/src/lessons/data/{lid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(lid, "tramos", len(segs), "recuadros", sum(len(g["hl"]) for g in gsegs), "de", sum(len(terms(v["text"])) for v in voz), "términos")
