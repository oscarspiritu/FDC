"""Spending brake for Modal.

Every Modal call made through cloud_gpu.py asks check_budget() first. It reads
the workspace's own billing report and refuses to continue once the day or the
month is over its cap, so no chat or batch script can overspend by accident.

Caps (USD) come from .env and default to the values Oscar agreed to:
    MODAL_TOPE_DIA=3
    MODAL_TOPE_MES=25

If the billing report cannot be read, the call is refused (fail closed).
The report is cached for 5 minutes in _internal/.modal_gasto.json.

    uv run tools/modal_guard.py          # show today's and this month's spend
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "_internal" / ".modal_gasto.json"
CACHE_SECONDS = 300


def _caps() -> tuple[float, float]:
    return (float(os.environ.get("MODAL_TOPE_DIA", "3")),
            float(os.environ.get("MODAL_TOPE_MES", "25")))


def _report(period: str) -> float:
    out = subprocess.run(
        [sys.executable, "-m", "modal", "billing", "report", "--for", period, "--json"],
        capture_output=True, text=True, timeout=90, cwd=ROOT,
    )
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip()[-300:] or "modal billing report failed")
    rows = json.loads(out.stdout or "[]")
    return sum(float(r["cost"]) for r in rows)


def spend(fresh: bool = False) -> dict:
    """Today's and this month's Modal spend in USD (UTC day/month)."""
    if not fresh and CACHE.exists():
        data = json.loads(CACHE.read_text())
        if time.time() - data.get("at", 0) < CACHE_SECONDS:
            return data
    data = {"at": time.time(), "day": _report("today"), "month": _report("this month")}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(data))
    return data


def check_budget() -> str | None:
    """Return None if Modal may be used, or the reason (in Spanish) why not."""
    cap_day, cap_month = _caps()
    try:
        s = spend()
    except Exception as e:  # fail closed
        return f"No pude leer el gasto de Modal ({e}); por seguridad no se usa Modal."
    if s["month"] >= cap_month:
        return (f"Tope del mes alcanzado en Modal: ${s['month']:.2f} de ${cap_month:.2f} USD. "
                "No se usa Modal hasta que Oscar lo autorice.")
    if s["day"] >= cap_day:
        return (f"Tope del día alcanzado en Modal: ${s['day']:.2f} de ${cap_day:.2f} USD. "
                "No se usa Modal hasta mañana o hasta que Oscar lo autorice.")
    return None


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    cap_day, cap_month = _caps()
    try:
        s = spend(fresh=True)
    except Exception as e:
        sys.exit(f"No pude leer el gasto de Modal: {e}")
    print(f"Hoy:  ${s['day']:.2f} de ${cap_day:.2f} USD")
    print(f"Mes:  ${s['month']:.2f} de ${cap_month:.2f} USD")
    print(check_budget() or "Dentro de los topes.")
