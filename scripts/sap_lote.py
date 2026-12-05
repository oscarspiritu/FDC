#!/usr/bin/env python3
"""Arma el montaje de todas las lecciones de un curso SAP.
Uso: python3 scripts/sap_lote.py <narraciones.md> cursos/<slug> <carpeta-ocr> "<Nombre del curso>" """
import re, subprocess, sys
from pathlib import Path
md, curso, ocr, nombre = sys.argv[1:5]
lids = []
for line in Path(md).read_text().splitlines():
    m = re.match(r"## C\d_(M\d+)_(L\d+\w?) · (.+?) \(\d", line)
    if m: lids.append((f"{m.group(1)}-{m.group(2)}", m.group(3), int(m.group(1)[1:])))
lids = [x for x in lids if Path(f"{ocr}/{x[0]}.json").exists()]  # solo lecciones con grabación
for lid, titulo, mod in lids:
    titulo = re.sub(r"\s*[—-]\s*ambiente de pruebas.*", "", titulo)
    subprocess.run(["python3","-I","scripts/sap_auto.py",curso,lid,f"{ocr}/{lid}.json",nombre,f"Módulo {mod}",titulo],check=True)
    subprocess.run(["python3","-I","scripts/sap_montar.py",curso,lid],check=True)
imps = "\n".join(f'import l{i} from "./data/{lid}.json";' for i, (lid, _, _) in enumerate(lids))
Path(f"{curso}/src/lessons/index.ts").write_text('import type { SapLesson } from "../sap";\n' + imps + "\n\nexport const LESSONS: SapLesson[] = [" + ", ".join(f"l{i} as SapLesson" for i in range(len(lids))) + "];\n")
