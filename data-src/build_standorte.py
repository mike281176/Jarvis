"""Baut public/neu/standort/standorte.json aus Gemeindebasis + Kennzahlen (falls vorhanden)."""
import json, os

BASE = "/home/mike/projects/jarvis/data-src"
OUT_DIR = "/home/mike/projects/jarvis/public"
os.makedirs(OUT_DIR, exist_ok=True)


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return None


def kurz(name):
    """'Troisdorf, Stadt' -> 'Troisdorf'"""
    n = name.split(",")[0].strip()
    for suf in (" Stadt", " (Sieg)", " (Rheinland)", " (Rhein)", " (Rheinland-Pfalz)"):
        pass
    return n


def main():
    gem = load(f"{BASE}/gemeinden_roh.json")
    kz = load(f"{BASE}/kennzahlen_roh.json") or {}
    if isinstance(kz, dict) and "gemeinden" in kz:
        kz = kz["gemeinden"]
    out = []
    for g in gem:
        k = kz.get(g["ags"], {}) or {}
        miete = k.get("miete_eur_m2")
        kauf = k.get("kaufpreis_eur_m2")
        rendite = None
        if miete and kauf:
            rendite = round(miete * 12 / kauf * 100, 2)
        # Geometrie kompakt: Liste von Ringen (aeusserer Ring je Polygon)
        rings = []
        geom = g.get("geom")
        if geom:
            for poly in geom["coordinates"]:
                if poly and poly[0]:
                    rings.append([[round(x, 5), round(y, 5)] for x, y in poly[0]])
        out.append({
            "a": g["ags"], "n": kurz(g["name"]), "v": g["name"],
            "p": g.get("plz") or "", "e": g.get("einwohner"), "f": g.get("flaeche_km2"),
            "la": g["lat"], "lo": g["lon"], "km": g["km"],
            "m": miete, "kp": kauf, "r": rendite,
            "pr": k.get("bevoelkerung_prognose_pct"), "al": k.get("arbeitslosenquote_pct"),
            "ls": k.get("leerstand_pct"), "eq": k.get("eigentumsquote_pct"),
            "g": rings,
        })
    payload = {
        "stand": "2026-12-17",
        "zentrum": {"name": "Troisdorf", "lat": 50.8136, "lon": 7.1578},
        "radius_km": 100,
        "anzahl": len(out),
        "hinweis_miete": ("Miete = amtliche Nettokaltmiete (Bestandsmiete, Zensus 2022), nicht die "
                          "Angebotsmiete bei Neuvermietung — die liegt typisch 30–60 % höher. Die Rendite "
                          "taugt zum Vergleich zwischen Gemeinden, nicht als erzielbare Rendite im Einzelfall."),
        "quellen": {
            "gemeinden_einwohner_flaeche": "Destatis, Gemeindeverzeichnis GV100AD, Stand 31.12.2024",
            "grenzen": "BKG VG250 (WFS), Verwaltungsgebiete 1:250.000",
            "miete": "Zensus 2022, durchschnittliche Nettokaltmiete je m², Gemeindeebene",
            "kaufpreis": "BORIS NRW / Gutachterausschüsse, Wohnungseigentum 2025 — nur NRW",
            "arbeitslosigkeit": "Statistik der Bundesagentur für Arbeit, Ø 2025, Kreisebene",
            "leerstand_eigentumsquote": "Zensus 2022, Gemeindeebene",
        },
        "gemeinden": out,
    }
    # Version ohne Geometrie — gleiche Huelle wie die volle Datei, nur ohne Ringe
    klein = {k: v for k, v in payload.items() if k != "gemeinden"}
    klein["gemeinden"] = [{k: v for k, v in g.items() if k != "g"} for g in out]
    for name, data in (("standorte.json", payload), ("standorte_tabelle.json", klein)):
        p = f"{OUT_DIR}/{name}"
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
        print(f"{p}: {os.path.getsize(p)//1024} KB")
    mit_geom = sum(1 for g in out if g["g"])
    mit_rendite = sum(1 for g in out if g["r"])
    print(f"Gemeinden: {len(out)} | mit Grenzen: {mit_geom} | mit Rendite: {mit_rendite}")
    print("Top 5 nach Einwohnern:", [(g["n"], g["e"]) for g in sorted(out, key=lambda x: -(x["e"] or 0))[:5]])


if __name__ == "__main__":
    main()
