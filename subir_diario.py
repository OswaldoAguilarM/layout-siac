#!/usr/bin/env python3
"""Publica el diario más reciente en la página de Layout SIAC.

Uso:
  1. Guarda el Excel en Escritorio/paginaLayouts con el nombre diario_DD_MM.xlsx
     (por ejemplo diario_04_12.xlsx para el 4 de diciembre).
  2. Ejecuta:  python3 subir_diario.py
     (o haz doble clic en "Subir diario.command").

El script toma el diario con la fecha más reciente, guarda solo las columnas
que usa la página (Folio, Fecha, Tienda, Promotor, Estrategia) en diario.json
y lo sube a GitHub. La página se actualiza sola en 1 o 2 minutos.

Opciones:
  python3 subir_diario.py ruta/al/diario_04_12.xlsx   usa ese archivo
  python3 subir_diario.py --sin-subir                 solo genera diario.json
"""
import datetime
import json
import pathlib
import re
import subprocess
import sys

BASE = pathlib.Path(__file__).resolve().parent
CARPETA = pathlib.Path.home() / "Desktop" / "paginaLayouts"  # aquí se guardan los Excel
SALIDA = BASE / "diario.json"
NOMBRE = re.compile(r"^diario_(\d{1,2})_(\d{1,2})\b.*\.xlsx$", re.I)
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def salir(msg):
    print("\n✗ " + msg)
    sys.exit(1)


def fecha_del_nombre(p):
    m = NOMBRE.match(p.name)
    if not m:
        return None
    dia, mes = int(m.group(1)), int(m.group(2))
    hoy = datetime.date.today()
    anio = hoy.year - 1 if mes > hoy.month + 1 else hoy.year  # diario de diciembre subido en enero
    try:
        return datetime.date(anio, mes, dia)
    except ValueError:
        return None


def elegir_archivo(args):
    rutas = [a for a in args if not a.startswith("--")]
    if rutas:
        p = pathlib.Path(rutas[0]).expanduser().resolve()
        if not p.exists():
            salir(f"No existe el archivo {p}")
        f = fecha_del_nombre(p)
        if not f:
            salir(f'El nombre "{p.name}" debe ser diario_DD_MM.xlsx, por ejemplo diario_04_12.xlsx')
        return p, f
    CARPETA.mkdir(exist_ok=True)
    candidatos = [(fecha_del_nombre(p), p) for p in CARPETA.glob("*.xlsx") if not p.name.startswith("~$")]
    malos = [p.name for f, p in candidatos if not f]
    candidatos = [(f, p) for f, p in candidatos if f]
    if not candidatos:
        extra = f" (encontré {', '.join(malos)}, pero no tienen el nombre diario_DD_MM.xlsx)" if malos else ""
        salir(f"No hay diarios en {CARPETA}{extra}")
    f, p = max(candidatos, key=lambda x: (x[0], x[1].stat().st_mtime))
    return p, f


def texto(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).replace("|", " ").replace("\n", " ").strip()


def fecha_iso(v):
    if isinstance(v, datetime.datetime):
        return v.date().isoformat()
    if isinstance(v, datetime.date):
        return v.isoformat()
    s = texto(v)
    m = re.search(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})", s)
    if m:
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m = re.search(r"\d{4}-\d{2}-\d{2}", s)
    return m.group(0) if m else ""


def leer(p):
    try:
        import openpyxl
    except ImportError:
        salir("Falta openpyxl. Instálalo una vez con:  pip3 install openpyxl")
    wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    for ws in wb.worksheets:
        filas = ws.iter_rows(values_only=True)
        for _ in range(15):  # busca el encabezado en las primeras filas
            h = next(filas, None)
            if h is None:
                break
            h = [texto(c) for c in h]
            if "Folio" in h and "Fecha" in h:
                ix = {k: (h.index(k) if k in h else None) for k in ("Folio", "Fecha", "Tienda", "Promotor", "Estrategia")}
                out = []
                for r in filas:
                    get = lambda k: r[ix[k]] if ix[k] is not None and ix[k] < len(r) else None
                    folio = texto(get("Folio"))
                    if not folio:
                        continue
                    out.append("|".join([folio, fecha_iso(get("Fecha")), texto(get("Tienda")),
                                         texto(get("Promotor")), texto(get("Estrategia"))]))
                return out
    salir("No encontré las columnas Folio y Fecha en el Excel.")


def git(*a):
    return subprocess.run(["git", *a], cwd=BASE, capture_output=True, text=True)


def main():
    args = sys.argv[1:]
    p, f = elegir_archivo(args)
    print(f"Diario: {p.name}  →  {f.day} de {MESES[f.month - 1]} de {f.year}")
    filas = leer(p)
    SALIDA.write_text(json.dumps({"d": f.isoformat(), "n": len(filas), "r": "\n".join(filas)},
                                 ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"✓ {len(filas):,} ventas guardadas en diario.json")
    if "--sin-subir" in args:
        return
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        salir("Esta carpeta no es el repositorio de GitHub de la página. Revisa LEEME.md.")
    git("add", "diario.json")
    if git("diff", "--cached", "--quiet").returncode != 0:
        c = git("commit", "-m", f"Diario {f.day:02d}/{f.month:02d}/{f.year}")
        if c.returncode != 0:
            salir("No se pudo guardar el cambio:\n" + c.stdout + c.stderr)
    git("fetch", "-q")
    if git("rev-list", "--count", "@{u}..HEAD").stdout.strip() == "0":
        print("✓ El diario ya estaba publicado, no hubo cambios.")
        return
    git("pull", "--rebase", "-q")
    s = git("push")
    if s.returncode != 0:
        salir("No se pudo subir a GitHub (revisa tu internet y vuelve a correrlo; "
              "el diario queda guardado y se sube en el siguiente intento):\n" + s.stderr)
    print(f"✓ Publicado. En 1 o 2 minutos la página dirá: "
          f"Información actualizada al diario del {f.day} de {MESES[f.month - 1]}")


if __name__ == "__main__":
    main()
