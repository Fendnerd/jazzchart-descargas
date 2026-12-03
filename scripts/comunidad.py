#!/usr/bin/env python3
"""Sube al repo las listas que publicó la gente desde la app (Publicar lista…) y las suma al catálogo.

Las listas ya vienen revisadas por el servidor (solo texto con formato de JazzChart). Acá se vuelven a mirar
lo básico, se guarda cada una en paquetes/comunidad/<id>.json y se arma su entrada en paquetes/catalogo.json.
Las que se sacaron (link del mail) se borran. Los paquetes oficiales del catálogo no se tocan."""
import json, os, re, sys, urllib.request

API = "https://aqtfbzrdwbdymaoskxpt.supabase.co/functions/v1/jazzchart-publish?list=1"
RAW = "https://raw.githubusercontent.com/gualicho10/jazzchart-descargas/main/paquetes/comunidad/"
DIR = "paquetes/comunidad"
CAT = "paquetes/catalogo.json"
SAFE_ID = re.compile(r"^[a-z0-9]{6,40}$")

with urllib.request.urlopen(API, timeout=60) as r:
    listas = json.load(r)["listas"]

def peso(n):
    return f"{max(1, round(n / 1024))} KB"

wanted, entries = set(), []
for l in listas:
    lid = str(l.get("id", ""))
    c = l.get("content") or {}
    if not SAFE_ID.match(lid) or c.get("format") != "jazzchart-temas/1" or not isinstance(c.get("songs"), list) or not c["songs"]:
        print("salteo", lid, file=sys.stderr)
        continue
    text = json.dumps(c, ensure_ascii=False, separators=(",", ":"))
    path = f"{DIR}/{lid}.json"
    wanted.add(f"{lid}.json")
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != text:
        open(path, "w", encoding="utf-8").write(text)
    entries.append({
        "id": f"c-{lid}", "nombre": l["title"], "descripcion": l.get("description") or "",
        "temas": len(c["songs"]), "peso": peso(len(text.encode())), "version": 1, "lista": l["title"],
        "url": RAW + f"{lid}.json", "aviso": c.get("aviso", ""), "autor": l.get("author") or "Anónimo",
        "comunidad": True, "fecha": str(l.get("created_at", ""))[:10],
    })

for f in os.listdir(DIR):
    if f.endswith(".json") and f not in wanted:
        os.remove(f"{DIR}/{f}")

cat = json.load(open(CAT, encoding="utf-8"))
cat["paquetes"] = [p for p in cat.get("paquetes", []) if not p.get("comunidad")] + entries
new = json.dumps(cat, ensure_ascii=False, indent=2) + "\n"
if open(CAT, encoding="utf-8").read() != new:
    open(CAT, "w", encoding="utf-8").write(new)
print(f"{len(entries)} listas de la comunidad")
