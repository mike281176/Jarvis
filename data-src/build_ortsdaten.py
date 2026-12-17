"""Baut flip-deal/public/ortsdaten.json aus Zensus-/BORIS-Gemeindedaten und dem Mietspiegel."""
import json
import os

BASIS = "/home/mike/projects"
st = json.load(open(f"{BASIS}/jarvis/public/standorte_tabelle.json", encoding="utf-8"))
ms = json.load(open(f"{BASIS}/jarvis/public/mietspiegel.json", encoding="utf-8"))

gemeinden = []
for g in st["gemeinden"]:
    e = {"n": g["n"], "p": g.get("p"), "e": g.get("e"), "m": g.get("m"), "kp": g.get("kp")}
    if g.get("v"):
        e["v"] = g["v"]
    gemeinden.append(e)
nach_name = {g["n"]: g for g in gemeinden}

stadtteile = {}
for key, reg in ms["regions"].items():
    if not reg.get("stadtteile"):
        continue
    # Vergleichsbasis muss der Mietspiegel-Durchschnitt sein, nicht die Zensus-Bestandsmiete
    basis = (reg.get("mieter", {}).get("gesamt", {}) or {}).get("mittel")
    teile = []
    for sid, s in reg["stadtteile"].items():
        mw = s.get("mieter_wohnung")
        abw = round((mw / basis - 1) * 100, 1) if basis and mw else None
        lage = None if abw is None else ("A" if abw >= 3 else ("C" if abw <= -3 else "B"))
        teile.append({
            "id": sid,
            "name": s["name"],
            "miete_wohnung": mw,
            "miete_haus": s.get("mieter_haus"),
            "kauf_wohnung": s.get("kauf_wohnung"),
            "kauf_haus": s.get("kauf_haus"),
            "abw_prozent": abw,
            "lage": lage,
        })
    teile.sort(key=lambda t: t["miete_wohnung"] or 0, reverse=True)
    stadtteile[key] = {
        "gemeinde": reg["name"],
        "teile": teile,
        "mieter": reg.get("mieter"),
        "kaufpreise": reg.get("kaufpreise"),
        "basis_mietspiegel": basis,
        "basis_miete_zensus": nach_name.get(reg["name"], {}).get("m"),
    }

out = {
    "stand": "2026-12-17",
    "lageDefinition": ("A ab +3 % über dem Mietspiegel-Durchschnitt der Gemeinde, B im Band ±3 %, "
                       "C ab −3 % darunter. Vergleichsbasis ist allein der Mietspiegel "
                       "(Angebotsmieten), nicht die Zensus-Bestandsmiete."),
    "hinweis": ("m = Zensus 2022 Nettokaltmiete (Bestand) je m², kp = BORIS NRW Kaufpreis je m² "
                "Wohnfläche. Mietspiegel-Werte sind Angebotsmieten und liegen systematisch höher — "
                "beide getrennt ausweisen."),
    "gemeinden": gemeinden,
    "stadtteile": stadtteile,
    "mietspiegelQuellen": ms["quellen"],
    "mietspiegelHinweise": ms["hinweise"],
}

ziel = f"{BASIS}/flip-deal/public/ortsdaten.json"
with open(ziel, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))

print("Bytes:", os.path.getsize(ziel), "| Gemeinden:", len(gemeinden))
for _, v in stadtteile.items():
    print(f"{v['gemeinde']}: Mietspiegel-Basis {v['basis_mietspiegel']} €/m² "
          f"(Zensus-Bestand {v['basis_miete_zensus']} €/m²)")
    for t in v["teile"]:
        print(f"   {t['lage']}  {t['name']:16s} {t['miete_wohnung']:5.2f} €/m² "
              f"({t['abw_prozent']:+.1f} %) · Haus {t['miete_haus']} · Kauf {t['kauf_wohnung']}/{t['kauf_haus']}")
