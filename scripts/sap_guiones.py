"""Convierte narraciones .md (tablas Inicio|Pantalla|Narración) en guiones fonéticos para tts_batch.py
y en voz/<LID>.json (texto legible + inicio_seg).
Uso: python3 scripts/sap_guiones.py <narraciones.md> <cursos/slug>
"""
import json, re, sys, unicodedata
from pathlib import Path

L = {"A":"a","B":"be","C":"ce","D":"de","E":"e","F":"efe","G":"ge","H":"hache","I":"i","J":"jota","K":"ka","L":"ele","M":"eme","N":"ene","O":"o","P":"pe","Q":"cu","R":"erre","S":"ese","T":"te","U":"u","V":"uve","W":"doble uve","X":"equis","Y":"ye","Z":"zeta"}
D = ["cero","uno","dos","tres","cuatro","cinco","seis","siete","ocho","nueve"]
U = ["","uno","dos","tres","cuatro","cinco","seis","siete","ocho","nueve","diez","once","doce","trece","catorce","quince","dieciséis","diecisiete","dieciocho","diecinueve","veinte","veintiuno","veintidós","veintitrés","veinticuatro","veinticinco","veintiséis","veintisiete","veintiocho","veintinueve"]
T = ["","","","treinta","cuarenta","cincuenta","sesenta","setenta","ochenta","noventa"]
C = ["","ciento","doscientos","trescientos","cuatrocientos","quinientos","seiscientos","setecientos","ochocientos","novecientos"]

def n99(n):
    if n < 30: return U[n]
    t, u = divmod(n, 10)
    return T[t] + (" y " + U[u] if u else "")

def n999(n):
    if n == 100: return "cien"
    c, r = divmod(n, 100)
    return (C[c] + " " if c else "") + (n99(r) if r else "").strip()

def num(n):
    if n == 0: return "cero"
    out = []
    mm, r = divmod(n, 1_000_000)
    m, u = divmod(r, 1000)
    if mm: out.append("un millón" if mm == 1 else num(mm) + " millones")
    if m: out.append("mil" if m == 1 else n999(m).replace("uno", "un") + " mil" if n999(m).endswith("uno") else n999(m) + " mil")
    if u: out.append(n999(u))
    return " ".join(out).strip()

WORDS = {"COM":"com","PROV":"prov","TICKET":"tíquet","CEDIS":"cedis","MIGO":"migo","MIRO":"miro","SAP":"sap","SAR":"Sar","IVA":"iva","VENTA":"venta","OK":"o ka","SAT":"sat","PAC":"pac","TRASP":"tras","CLIENTES":"clientes","GUI":"gui","PUBLICO":"Público","GENERAL":"General","CFDI":"ce, efe, de, i","UUID":"u, u, i, de"}
SPELL = {"ZDLM","PBXX","ZIEP","XAXX","IEPS","MMBE","XLSX","MXN","DLMP"}

def deletrear(s):
    return ", ".join(L[c] for c in s)

def digs(s):
    return " ".join(D[int(c)] for c in s)

def tok(t):
    """Convierte un token (sin espacios) al texto fonético."""
    if re.fullmatch(r"\d+", t):
        return digs(t) if (t.startswith("0") and len(t) > 1) else num(int(t))
    if re.fullmatch(r"[A-ZÁÉÍÓÚÑ]+", t) and t in WORDS: return WORDS[t]
    if not re.search(r"[A-Z]", t): return t
    t = t.replace("DLMPROV", "DLM-PROV")
    parts = re.findall(r"[A-Z]+|\d+|[^A-Z\d]+", t)
    out = []
    for p in parts:
        if re.fullmatch(r"[A-Z]+", p):
            out.append(WORDS.get(p) or (deletrear(p) if p in SPELL or len(p) <= 3 else p.lower()))
        elif p.isdigit():
            out.append(digs(p) if (p.startswith("0") or len(p) <= 2 and len(parts) > 1) else num(int(p)))
        else:
            out.append("")
    return " ".join(x for x in out if x)

def fon(t):
    t = t.replace("Nº", "número").replace("N.º", "número").replace("SAR Solutions", "Sar Solutions")
    t = t.replace("PUBLICO EN GENERAL", "Público en General").replace("Open XML", "open, equis, eme, ele")
    t = t.replace("Control S", "Control ese").replace("Control T", "Control te").replace("Control N", "Control ene").replace("Control F8", "Control efe ocho")
    t = re.sub(r"\bExcel\b", "éxcel", t)
    t = re.sub(r"\bXLSX\b", "equis, ele, ese, equis", t)
    t = re.sub(r"\bMXN\b", "eme, equis, ene", t)
    def rep(m):
        w = m.group(0)
        if w in ("SAR","Sar"): return w
        if not re.search(r"[A-Z\d]", w): return w
        # separa signos finales
        core = w.strip(".,;:()¿?¡!“”\"")
        pre = w[:w.index(core[0])] if core else ""
        post = w[len(pre)+len(core):]
        if re.fullmatch(r"[A-Za-záéíóúñü]+", core) and not core.isupper(): return w
        if re.fullmatch(r"[A-ZÁÉÍÓÚÑ]", core) : return w
        return pre + tok(core) + post
    t = re.sub(r"[^\s]+", rep, t)
    return re.sub(r"\s+", " ", t).strip()

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40]

def main(md, curso):
    curso = Path(curso); (curso/"guiones").mkdir(parents=True, exist_ok=True); (curso/"voz").mkdir(exist_ok=True)
    lid = None; rows = {}; titles = {}
    for line in Path(md).read_text().splitlines():
        m = re.match(r"## C\d_(M\d+)_(L\d+\w?) · (.+?) \(\d", line)
        if m:
            lid = f"{m.group(1)}-{m.group(2)}"; titles[lid] = m.group(3); rows[lid] = []; continue
        m = re.match(r"\| (\d+):(\d\d) \| .*? \| (.+) \|$", line)
        if m and lid:
            rows[lid].append((int(m.group(1))*60+int(m.group(2)), m.group(3)))
    for lid, rs in rows.items():
        g = [f"# {lid} {titles[lid]}\n", "Texto en forma fonética para el TTS (glosario SAR + términos SAP por validar con Whisper).\n"]
        vz = []
        for i, (ini, txt) in enumerate(rs, 1):
            g.append(f"**Narración:** {fon(txt)}\n")
            vz.append({"id": f"{i:02}", "file": f"{i:02}.mp3", "brand": "sar-solutions", "voz": "H3", "inicio_seg": ini, "text": txt})
        (curso/"guiones"/f"{lid}-{slug(titles[lid])}.md").write_text("\n".join(g))
        (curso/"voz"/f"{lid}.json").write_text(json.dumps(vz, ensure_ascii=False, indent=1))
    print(curso.name, len(rows), "lecciones", sum(len(r) for r in rows.values()), "piezas")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
