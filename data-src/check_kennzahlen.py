"""Prüft die vom Subagenten gelieferten Kennzahlen gegen Plausibilität und Abdeckung."""
import json, statistics

KZ = "/home/mike/projects/jarvis/data-src/kennzahlen_roh.json"
GEM = "/home/mike/projects/jarvis/data-src/gemeinden_roh.json"

kz = json.load(open(KZ, encoding="utf-8"))
gem = json.load(open(GEM, encoding="utf-8"))
print("Einträge:", len(kz), "| Gemeinden:", len(gem))

felder = set()
for v in kz.values():
    felder.update(v.keys())
print("Felder:", sorted(felder))

namen = {g["ags"]: g["name"] for g in gem}
print("\n--- Stichproben ---")
for label, ags in [("Troisdorf", "05382068"), ("Köln", "05315000"), ("Siegburg", "05382060"),
                   ("Bonn", "05314000"), ("Remagen", "07131070"), ("Aachen", "05334002")]:
    e = kz.get(ags)
    name = namen.get(ags, "?")
    print(f"  {label:10s} ({name[:22]:22s}) {json.dumps(e, ensure_ascii=False)[:200] if e else 'FEHLT'}")

print("\n--- Abdeckung ---")
for f in ["miete_eur_m2", "kaufpreis_eur_m2", "arbeitslosenquote_pct", "leerstand_pct",
          "eigentumsquote_pct", "bevoelkerung_prognose_pct"]:
    vals = [v.get(f) for v in kz.values() if isinstance(v, dict) and v.get(f) is not None]
    med = statistics.median(vals) if vals else None
    print(f"  {f:28s} {len(vals):5d} ({len(vals)/len(kz)*100:5.1f} %)  Median {med}")

print("\n--- Plausibilitaetskorridore ---")
pruef = []
koeln = kz.get("05315000", {})
pruef.append(("Köln Miete 8–13 €/m²", koeln.get("miete_eur_m2"), lambda v: 8 <= v <= 13))
pruef.append(("Köln Kaufpreis 2.500–6.000", koeln.get("kaufpreis_eur_m2"), lambda v: 2500 <= v <= 6000))
troi = kz.get("05382068", {})
pruef.append(("Troisdorf Miete 8–14 €/m²", troi.get("miete_eur_m2"), lambda v: 8 <= v <= 14))
for name, wert, test in pruef:
    if wert is None:
        print(f"  OFFEN {name}: kein Wert")
    else:
        print(f"  {'OK   ' if test(wert) else 'PRUEF'} {name}: {wert}")

# Renditeverteilung dort, wo beides vorhanden ist
rend = []
for ags, v in kz.items():
    m, k = v.get("miete_eur_m2"), v.get("kaufpreis_eur_m2")
    if m and k:
        rend.append((round(m * 12 / k * 100, 2), namen.get(ags, ags)))
rend.sort(reverse=True)
print(f"\n--- Rendite berechenbar für {len(rend)} Gemeinden ---")
print("  Top 5:", rend[:5])
print("  Flop 5:", rend[-5:])
if rend:
    print("  Median:", statistics.median(r[0] for r in rend), "%")
