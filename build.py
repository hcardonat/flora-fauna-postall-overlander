#!/usr/bin/env python3
"""Genera site/index.html (autocontenido, offline) a partir de las fases 0, 1A, 1B y 4.
Regla: cualquier texto marcado [Sin verificar] que la revisión (fase 4) no confirme NO se publica."""
import json, re, pathlib

ROOT = pathlib.Path(__file__).parent
flora = json.loads((ROOT / "fase1a_flora.json").read_text(encoding="utf-8"))
fauna_doc = json.loads((ROOT / "fase1b_fauna.json").read_text(encoding="utf-8"))
rev_path = ROOT / "fase4_revision.json"
rev = json.loads(rev_path.read_text(encoding="utf-8")) if rev_path.exists() else {}
fauna = fauna_doc.get("fauna", [])
inter = fauna_doc.get("interacciones", [])

# Nombres comunes tal como aparecen en el inventario de campo (fase 0)
COMUN = {0:"Copa de oro",1:"Pino azul",2:"Pino tuya",3:"Camelia japonesa",4:"Mango",5:"Aguacate",
 6:"Limón Tahití",7:"Ciprés italiano",8:"Habano o azuceno",9:"Jazmín de Malabar",10:"Francesino",
 11:"Tulipán africano o miona",12:"Cedrillo o trompillo",13:"Balazo o filodendro",
 14:"Falsa lima o árbol del perfume chino",15:"Pero de agua",16:"Siete cueros",17:"Guamo",18:"Caracolí",
 19:"Cedro",20:"Tambor o acacio amarillo",21:"Árbol del pan",22:"Escobillón rojo",23:"Ceibo de agua",
 24:"Coral o ixora",25:"Palma payanesa",26:"Araucaria",27:"Guayabo",28:"Guayacán rosado",29:"Eugenio",
 30:"Flor de cera",31:"Pandurata",32:"Níspero japonés"}

UNVER = re.compile(r"\[(sin verificar|probable[^\]]*)\]", re.I)

def clean(v):
    if v in (None, "", [], {}): return ""
    s = ", ".join(map(str, v)) if isinstance(v, list) else str(v)
    if re.search(r"\[sin verificar\]", s, re.I): return ""   # no publicar lo no verificado
    return re.sub(r"\s*\[(seguro|probable[^\]]*)\]", "", s, flags=re.I).strip()

def reviewed(section, key, field, original):
    """Devuelve (es, en). Si hay revisión, manda la revisión; si no, se limpia el original."""
    r = rev.get(section, {}).get(str(key), {}).get(field)
    if r:
        if r.get("veredicto") == "eliminar": return "", ""
        return (r.get("texto") or "").strip(), (r.get("texto_en") or "").strip()
    return clean(original), ""

# Enlaces directos verificados en POWO (14-dic-2026) en lugar de búsquedas
POWO_FIX = {13: "https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:77306988-1",
            20: "https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:517988-1"}

items = []
for f in flora:
    if f.get("n") in POWO_FIX: f["fuente_url"] = POWO_FIX[f["n"]]
    n = f.get("n")
    estatus = str(f.get("estatus_colombia") or "").lower()
    tox, tox_en = reviewed("flora", n, "toxicidad", f.get("toxicidad"))
    fact, fact_en = reviewed("flora", n, "dato_curioso", f.get("dato_curioso"))
    assoc, assoc_en = reviewed("flora", n, "fauna_asociada", f.get("fauna_asociada"))
    inv, _ = reviewed("flora", n, "invasora", f.get("invasora"))
    if n in (9, 21):  # revisión: el texto describe compuestos/látex, no una toxicidad comprobada
        tox, tox_en = "", ""
    syn = clean(f.get("sinonimo_usado"))
    items.append({
        "kind": "flora", "native": "nativa" if estatus.startswith("nativa") else "introducida",
        "ev": "confirmada", "n": n, "common": COMUN.get(n, ""),
        "sci": clean(f.get("nombre_aceptado")), "syn": syn,
        "fam": clean(f.get("familia")), "origin": clean(f.get("origen_nativo")),
        "habit": clean(f.get("habito")),
        "tox": tox, "tox_en": tox_en, "fact": fact, "fact_en": fact_en,
        "assoc": assoc, "assoc_en": assoc_en,
        "inv": inv if re.match(r"s[ií]", inv or "", re.I) else "",
        "iucn": clean(f.get("iucn")) if re.match(r"(VU|EN|CR|NT)\b", str(f.get("iucn") or "")) else "",
        "src": clean(f.get("fuente_url")), "probable": "probable" in str(f.get("confianza","")).lower(),
    })

def gbif_species(u):
    m = re.search(r"taxon_?[kK]ey=(\d+)", u or "")
    return f"https://www.gbif.org/species/{m.group(1)}" if m else clean(u)

for a in fauna:
    sci = a.get("nombre_cientifico", "")
    fact, fact_en = reviewed("fauna", sci, "dato_curioso", a.get("dato_curioso"))
    cn = rev.get("fauna", {}).get(sci, {}).get("nombre_comun_es", {})
    common = cn.get("texto") if cn.get("veredicto") == "corregir" and cn.get("texto") else a.get("nombre_comun_es")
    items.append({
        "kind": "fauna", "group": clean(a.get("grupo")), "native": "nativa", "ev": "esperable",
        "common": clean(common), "common_en": clean(a.get("nombre_comun_en")), "sci": clean(sci),
        "where": clean(a.get("donde_verla")), "when": clean(a.get("mejor_hora")),
        "plants": clean(a.get("plantas_del_predio_que_usa")), "fact": fact, "fact_en": fact_en,
        "endemic": clean(a.get("endemismo")),
        # El enlace de búsqueda filtrada de GBIF abre vacío en su web: se enlaza la ficha de especie
        "src": gbif_species(a.get("fuente_url", "")),
        "recs": (re.search(r"(\d+)\s+registros", a.get("evidencia", "")) or [None, ""])[1],
    })

inter_out = []
rev_int = {x.get("indice"): x for x in rev.get("interacciones", [])}
for i, x in enumerate(inter):
    r = rev_int.get(i)
    if r and r.get("veredicto") == "eliminar": continue
    det = (r.get("texto") if r and r.get("texto") else x.get("detalle", ""))
    inter_out.append({"planta": x.get("planta", ""), "fauna": x.get("fauna", ""), "tipo": x.get("tipo", ""),
                      "detalle": clean(det), "fuente_url": (r or {}).get("fuente") or x.get("fuente_url", "")})

data_js = json.dumps({"items": items, "inter": inter_out}, ensure_ascii=False).replace("</", "<\\/")
tpl = (ROOT / "template.html").read_text(encoding="utf-8")
out = tpl.replace("/*__DATA__*/null", data_js)
site = ROOT / "site"; site.mkdir(exist_ok=True)
(site / "index.html").write_text(out, encoding="utf-8")
print("flora", len(flora), "fauna", len(fauna), "inter", len(inter_out), "bytes", len(out),
      "revision", "sí" if rev else "no")
