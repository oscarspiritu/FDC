"""Voz en lote para el curso ISO 9001 (voz H3 de SAR, Qwen3 clon en Modal).

Lee las narraciones de los guiones, las pasa a texto fonético (glosario de
brands/sar-solutions/pronunciacion.md) y genera public/<ID>/audio/takes/NN_vK.mp3.
Se salta las tomas que ya existen.

Uso: python scripts/tts_batch.py --curso cursos/<curso> --guiones <carpeta de guiones> \
        --toolkit <ruta a claude-code-video-toolkit> [--only M02-L01,M02-L02] [--take 1] [--jobs 6] [--dry]

--guiones y --toolkit también se pueden dar con las variables FDC_GUIONES y FDC_TOOLKIT.
La voz se genera con tools/qwen3_tts.py del toolkit (Qwen3 clon en Modal); las claves de Modal
viven en el .env del toolkit, nunca en este repo. La voz H3 (voice.json + audio de referencia)
se toma de brands/sar-solutions de este repo.
"""
import argparse, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BRAND = REPO / "brands/sar-solutions"
# Se llenan en main() con los argumentos.
ROOT = TOOLKIT = GUIONES = None

# Orden importa: lo más específico primero.
FON = [
    (r"NMX-CC-9001", "ene, eme, equis, ce, ce, nueve mil uno"),
    (r"ISO 19011", "iso diecinueve mil once"),
    (r"ISO 14001", "iso catorce mil uno"),
    (r"\b45001\b", "cuarenta y cinco mil uno"),
    (r"\b9001\b", "nueve mil uno"),
    (r"\b9000\b", "nueve mil"),
    (r"\b2015\b", "dos mil quince"),
    (r"\bISO\b", "iso"),
    (r"\bPHVA\b", "pe, hache, ve, a"),
    (r"\bFODA\b", "foda"),
    (r"\bPESTEL\b", "péstel"),
    (r"\bSGC\b", "ese, ge, ce"),
    (r"\bSMART\b", "esmart"),
    (r"ante la EMA", "ante la Entidad Mexicana de Acreditación"),
    (r"\bExcel\b", "éxcel"),
    (r"\bIshikawa\b", "ishikaua"),
    (r"\bsoftware\b", "sóftuer"),
    (r"[\"“”]", ""),
]

def fonetico(t: str) -> str:
    for a, b in FON:
        t = re.sub(a, b, t)
    return re.sub(r"\s+", " ", t).strip()

def narraciones(lid: str):
    f = next(GUIONES.glob(f"{lid}-*.md"))
    return re.findall(r"\*\*Narración:\*\* (.*)", f.read_text())

def lecciones():
    return sorted(p.name[:7] for p in GUIONES.glob("M0*-L0*-*.md"))

def run(job):
    lid, n, text, take = job
    out = ROOT / "public" / lid / "audio" / "takes" / f"{n:02}_v{take}.mp3"
    if out.exists():
        return f"{lid} {n:02} ya existe"
    out.parent.mkdir(parents=True, exist_ok=True)
    clone = json.load(open(BRAND / "voice.json"))["qwen3"]["clone"]
    cmd = ["uv", "run", "tools/qwen3_tts.py", "--text", text, "--ref-audio", str(BRAND / clone["refAudio"]),
           "--ref-text", clone["refText"], "--language", "spanish", "--max-wpm", "160", "--output", str(out), "--json"]
    r = subprocess.run(cmd, cwd=TOOLKIT, capture_output=True, text=True)
    (out.with_suffix(".log")).write_text(r.stdout + r.stderr)
    if r.returncode != 0 or not out.exists():
        return f"{lid} {n:02} ERROR rc={r.returncode} :: {(r.stdout + r.stderr).strip()[-500:]}"
    try:
        d = json.loads(r.stdout[r.stdout.index("{"):])
        return f"{lid} {n:02} ok {d['duration_seconds']:.1f}s {d.get('wpm')}wpm"
    except Exception:
        return f"{lid} {n:02} ok"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only"); ap.add_argument("--take", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=6); ap.add_argument("--dry", action="store_true")
    ap.add_argument("--curso", required=True, help="carpeta del curso, ej. cursos/nom-051")
    ap.add_argument("--guiones", default=os.environ.get("FDC_GUIONES"), help="carpeta con los guiones M0X-L0Y-*.md")
    ap.add_argument("--toolkit", default=os.environ.get("FDC_TOOLKIT"), help="ruta a claude-code-video-toolkit")
    a = ap.parse_args()
    if not a.guiones or not a.toolkit:
        ap.error("faltan --guiones y/o --toolkit (o FDC_GUIONES / FDC_TOOLKIT)")
    global ROOT, TOOLKIT, GUIONES
    ROOT = Path(a.curso).resolve()
    TOOLKIT = Path(a.toolkit).expanduser().resolve()
    GUIONES = Path(a.guiones).expanduser().resolve()
    ids = a.only.split(",") if a.only else [x for x in lecciones() if x != "M01-L01"]
    jobs = []
    for lid in ids:
        texts = [fonetico(t) for t in narraciones(lid)]
        d = ROOT / "public" / lid / "audio"
        d.mkdir(parents=True, exist_ok=True)
        json.dump({f"{i:02}": t for i, t in enumerate(texts, 1)}, open(d / "tts.json", "w"), ensure_ascii=False, indent=1)
        jobs += [(lid, i, t, a.take) for i, t in enumerate(texts, 1)]
    print(f"{len(jobs)} tomas en {len(ids)} lecciones", flush=True)
    if a.dry:
        for j in jobs[:6]:
            print(j[0], j[1], j[2])
        return
    with ThreadPoolExecutor(a.jobs) as ex:
        for msg in ex.map(run, jobs):
            print(msg, flush=True)

if __name__ == "__main__":
    main()
