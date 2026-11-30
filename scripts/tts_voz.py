"""Voz de las tomas marcadas "cambia": true en cursos/<curso>/voz/<lección>.json (formato SAP/NOM-051).
Cada toma usa su propia marca (brands/<brand>/voice.json) y se escribe en cursos/<curso>/audio/<lección>/<file>.
Si hay un error, imprime el motivo real (no solo ERROR)."""
import argparse, json, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

def run(job):
    curso, lid, t, toolkit, out_base = job
    out = out_base / lid / t["file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    clone = json.load(open(REPO / "brands" / t["brand"] / "voice.json"))["qwen3"]["clone"]
    ref = REPO / "brands" / t["brand"] / clone["refAudio"]
    tmp = out.with_suffix(".nuevo.mp3")
    cmd = ["uv", "run", "tools/qwen3_tts.py", "--text", t["text"], "--ref-audio", str(ref),
           "--ref-text", clone["refText"], "--language", "spanish", "--max-wpm", "160",
           "--output", str(tmp), "--json"]
    r = subprocess.run(cmd, cwd=toolkit, capture_output=True, text=True)
    if r.returncode != 0 or not tmp.exists() or tmp.stat().st_size < 5000:
        return f"{lid} {t['id']} ERROR rc={r.returncode} :: {(r.stdout + r.stderr).strip()[-600:]}"
    tmp.replace(out)
    try:
        d = json.loads(r.stdout[r.stdout.index("{"):])
        return f"{lid} {t['id']} ok {t['brand']} {d.get('duration_seconds', 0):.1f}s {d.get('wpm')}wpm -> {out.name}"
    except Exception:
        return f"{lid} {t['id']} ok {t['brand']}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--curso", required=True)
    ap.add_argument("--toolkit", required=True)
    ap.add_argument("--only", required=True, help="lecciones separadas por coma")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    curso = REPO / "cursos" / a.curso
    toolkit = Path(a.toolkit).resolve()
    jobs = []
    for lid in a.only.split(","):
        for t in json.load(open(curso / "voz" / f"{lid}.json")):
            if t.get("cambia", True):
                jobs.append((a.curso, lid, t, toolkit, curso / "audio"))
    print(f"{len(jobs)} tomas a generar", flush=True)
    bad = 0
    with ThreadPoolExecutor(a.jobs) as ex:
        for msg in ex.map(run, jobs):
            print(msg, flush=True)
            bad += "ERROR" in msg
    if bad:
        raise SystemExit(f"{bad} tomas con error")

if __name__ == "__main__":
    main()
