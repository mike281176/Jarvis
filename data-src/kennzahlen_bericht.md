# Kennzahlen-Bericht — Standort-Tool (100-km-Radius um Troisdorf)

Stand: 2026-12-17. Datengrundlage: 1.418 Gemeinden (`gemeinden_roh.json`).
Ausgabe: `kennzahlen_roh.json` (ein Objekt je AGS; fehlende Werte = `null`, nie geschätzt).

Grundregel dieses Laufs: nur echte, belegbare Abrufe aus freien/amtlichen Quellen.
Werte, die von der Quelle als unsicher/supprimiert markiert sind, bleiben `null`
(Qualitätskennzeichen der amtlichen Statistik: nur `e` = „geschätzt, belastbar“
wurde übernommen; `-`/`.` = geheim/keine Angabe und `()` = eingeschränkter
Aussagewert wurden verworfen).

## Abdeckung je Kennzahl

| Kennzahl | gefüllt | Abdeckung | Quelle / Ebene |
|---|---|---|---|
| `miete_eur_m2` (Nettokaltmiete €/m²) | 1.394 | **98,3 %** | Zensus 2022, Gemeinde |
| `kaufpreis_eur_m2` (Wohnungseigentum €/m²) | 218 | **15,4 %** (nur NRW) | BORIS NRW GMD 2025, Gemeinde-/Kreisebene |
| `arbeitslosenquote_pct` | 1.418 | **100 %** | BA, Kreisebene (JahresØ 2025) |
| `leerstand_pct` | 947 | **66,8 %** | Zensus 2022, Gemeinde |
| `eigentumsquote_pct` (Bonus) | 1.414 | **99,7 %** | Zensus 2022, Gemeinde |
| `bevoelkerung_prognose_pct` | 0 | 0 % | nicht beschafft (s. u.) |

Hinweis: Von den 1.418 Gemeinden liegen 224 in NRW, 5 in Hessen und 1.189 in
Rheinland-Pfalz (überwiegend kleine Eifel-/Hunsrück-Gemeinden). NRW ist der
wertrelevante Kern (Köln, Bonn, Düsseldorf, Rhein-Sieg u. a.) und dort ist die
Kaufpreis-Quelle offen verfügbar — daher die hohe Miet-/Leerstandsabdeckung
bundesweit, aber Kaufpreis nur für NRW. Arbeitslosenquote ist nur auf Kreisebene
frei verfügbar und wird deshalb für alle Gemeinden eines Kreises einheitlich
angesetzt (58 Kreise im Radius).

## Verwendete Quellen im Detail

### 1. miete_eur_m2 — Zensus 2022, durchschnittliche Nettokaltmiete
- **URL:** `https://ergebnisse.zensus2022.de/datenbank/online/`
  (REST-API `https://ergebnisse.zensus2022.de/proxy/api/rest/tables/4000W-0004/data`)
- **Merkmal:** WHG012 „Durchschnittliche Nettokaltmiete“ (€/m²), Gebäude- und
  Wohnungszählung, Stichtag 15.05.2022. Definition: vermietete Wohnungen in
  Wohngebäuden (ohne Wohnheime), Bestandsmiete — **nicht** Angebotsmiete.
- **Ebene:** Gemeinde (Gebietsstand 15.05.2022, 10.786 Gemeinden bundesweit).
- **Gegenprobe (Plausibilität):** Köln 9,39 €/m², Bonn 9,09 €/m², Düsseldorf
  9,24 €/m², Troisdorf 7,01 €/m² — alle im erwarteten Korridor (8–13 €/m² für
  Großstadt-Bestandsmiete, 2022).
- **Abdeckung:** 1.394/1.418. Die 24 Lücken sind Geheimhaltungsfälle (`-`/`.` =
  17) bzw. „eingeschränkter Aussagewert“ (`()` = 7; sehr kleine Eifel-Gemeinden
  < 100 EW).

### 2. kaufpreis_eur_m2 — BORIS NRW Grundstücksmarktdaten (nur NRW)
- **URL:** `https://www.opengeodata.nrw.de/produkte/infrastruktur_bauen_wohnen/boris/GMD/GMDNRW_CSV.zip`
  (Datei `we.csv` = Wohnungseigentum; Lizenz Datenlizenz Deutschland – Zero 2.0)
- **Inhalt:** durchschnittlicher Kaufpreis €/m² Wohnfläche für
  Wohnungseigentum, „Weiterverkauf“ (Bestand), Berichtsjahr **2025**
  (Gutachterausschüsse NRW). Bevorzugt Spalte `we_euqm_w_z`
  (zusammengefasst, alle Baujahre), sonst `we_euqm_w_20xx` (Baujahr 2010–2018).
- **Ebene:** Gemeindeebene, wo vorhanden (79 Gemeinden), sonst Kreisebene/
  Gutachterausschuss (139 Gemeinden). Die verwendete Ebene + Spalte ist je
  Gemeinde im Feld `quellen.kaufpreis_eur_m2` ausgewiesen.
- **Gegenprobe:** Köln 5.290 €/m², Düsseldorf 6.299 €/m² (Weiterverkauf
  2010–2018) — plausibel; Köln-Bestand grob 2.500–6.000 €/m² bestätigt.
- **Abdeckung:** 218/224 NRW-Gemeinden (6 ohne Wohnungseigentums-Umsätze).

### 3. arbeitslosenquote_pct — Bundesagentur für Arbeit (Kreisebene)
- **URL:** `https://statistik.arbeitsagentur.de/Statistikdaten/Detail/202512/iiia4/gemeinde-arbeitslose-quoten/arbeitslose-quoten-dlk-0-202512-zip.zip`
  (Datei `202512_Heft_pol_SGBI_ArbeitslosenQuoten.xlsx`, Blatt `Übersicht_Kreise`)
- **Inhalt:** Arbeitslosenquote (Rechtskreis Insgesamt), **Jahresdurchschnitt
  2025**, in %, Kreise und kreisfreie Städte.
- **Ebene:** Kreis. Auf alle Gemeinden des jeweiligen Kreises übertragen.
- **Gegenprobe:** Köln 9,1 %, Rhein-Sieg-Kreis 5,9 %, Düsseldorf 8,0 %, Bonn
  7,4 % — plausibel.

### 4. leerstand_pct + eigentumsquote_pct — Zensus 2022
- **URL:** gleiche Zensus-API, Tabelle `4000W-0001` (Merkmale WHG009
  „Leerstandsquote“ in % und WHG007 „Eigentumsquote“ in %).
- **Ebene:** Gemeinde. **Abdeckung:** Leerstand 947 (66,8 %), Eigentumsquote
  1.414 (99,7 %). Die Leerstandsquote ist bei kleinen Gemeinden häufig nur mit
  eingeschränktem Aussagewert verfügbar (415 Fälle `()` wurden verworfen).

## Nicht beschafft — und warum

- **kaufpreis_eur_m2 für Hessen (5 Kreise) und Rheinland-Pfalz (13 Kreise):**
  Diese Länder stellen — anders als NRW — keine maschinenlesbaren
  Grundstücksmarktdaten als offene CSV bereit. Verfügbar wären nur die
  Grundstücksmarktberichte der jeweiligen Gutachterausschüsse (PDF je Kreis)
  bzw. BORIS-Hessen/BORIS-RLP (Bodenrichtwerte, keine Wohnungs-Kaufpreise).
  PDF-Parsing je Kreis wurde in diesem Lauf nicht durchgeführt. Für einen
  bundesweiten Kaufpreis bleibt sonst nur eine Lizenz (z. B. PriceHubble, wie
  beim Vorbild immocation).
- **bevoelkerung_prognose_pct:** Quelle Wegweiser Kommune (Bertelsmann
  Stiftung), `https://www.wegweiser-kommune.de/daten` — REST-API
  (`/data-api/rest/statistics/data`, Modell `de.init.bstwk.rest.model.RestDataRequest`)
  wurde identifiziert, aber das exakte Request-Schema (Indikator-Slugs,
  Regions-/Zeitparameter) konnte in diesem Lauf nicht entschlüsselt werden.
  Alternativ: BBSR Raumordnungsprognose 2040 (Bevölkerungsentwicklung je Kreis,
  Excel-Download).

## Fallstricke für einen späteren Neu-Lauf

1. **AGS vs. ARS:** Der Zensus 2022 adressiert Gemeinden über den 12-stelligen
   Amtlichen Regionalschlüssel (ARS), nicht den 8-stelligen AGS. Mapping
   AGS→ARS muss aus GV100AD (Destatis) erzeugt werden
   (`ARS = AGS[:5] + Gemeindeverband(4) + AGS[5:]`). Ohne diese Zuordnung laufen
   Zensus-Abrufe ins Leere.
2. **Zensus-Qualitätskennzeichen:** Werte haben Status `e` (belastbar),
   `-`/`.` (geheim), `()` (eingeschränkter Aussagewert). Für Miet-/Leerstands-
   Kennzahlen kleiner Gemeinden treten `()`/Geheimhaltung häufig auf — vor
   Übernahme filtern, sonst landen 0,0-Werte oder statistisch unsichere
   Mittelwerte in der Tabelle.
3. **Zensus-Tabelle 4000W-0001 enthält 2011 UND 2022:** Das Leerstands-/Eigen-
   tumsquoten-Ergebnis enthält zwei Stichtage (2011-05-09, 2022-05-15). Immer
   explizit den Stichtag 2022-05-15 auswählen; der Default liefert sonst 2011.
4. **Kaufpreis-Metrik-Inkonsistenz:** In `we.csv` ist „Weiterverkauf
   zusammengefasst“ (`we_euqm_w_z`) die fachlich korrekte Bestandskennzahl,
   aber lückenhaft; der Rückgriff auf „Baujahr 2010–2018“ (`we_euqm_w_20xx`)
   liefert eine *andere* (neuere) Teilmenge. Köln (5.290, w_20xx) und Bonn
   (3.220, w_z) sind daher nicht 1:1 vergleichbar. Für eine saubere
   Mietrendite sollte man sich auf EINE Spalte festlegen oder die Metrik je
   Gemeinde explizit ausweisen (hier im Quellenfeld vermerkt).
5. **BORIS-NRW-URLs:** Die CSV liegt unter `.../boris/GMD/GMDNRW_CSV.zip`
   (mit Verzeichnis `GMD/`); die HTML-Übersicht ist ein JSON-Verzeichnis
   (`{datasets:[{files:[...]}]}`). Dateiname/Struktur können sich jährlich
   ändern (historische Dateien `GMDNRW_YYYY_CSV.zip`).
6. **Kaufpreis nur NRW:** Für bundesweite Abdeckung existiert keine freie
   amtliche Quelle auf Gemeinde-/Kreisebene; das ist eine strukturelle Lücke,
   keine technische — ggf. Lizenz (PriceHubble) oder PDF-Extraktion aus den
   Grundstücksmarktberichten je Kreis einplanen.
7. **BA-Arbeitslosenquote:** Das „dlk“-Heft (Deutschland/Länder/Kreise) wird
   rückwirkend veröffentlicht — im Dezember 2026 war das neueste Jahresheft
   202512 (Dez. 2025). URL-Muster
   `arbeitslose-quoten-dlk-0-{YYYYMM}-zip.zip`; künftige Monate ggf. unter
   anderem Namen verfügbar.
