"""Standort-Tool Datenbasis: Gemeinden im Radius + Kennzahlen.
Quellen: Destatis GV100AD (Einwohner/Fläche/PLZ/Koordinaten), BKG VG250 (Gemeindegrenzen).
"""
import json, math, os, ssl, urllib.request

BASE = "/home/mike/projects/jarvis/data-src"
TROISDORF = (50.8136, 7.1578)
RADIUS_KM = 100.0
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def fetch(url, timeout=240):
    req = urllib.request.Request(url, headers={"User-Agent": "WohnAnker-Standorttool/1.0"})
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.read()


def hav(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def fnum(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(".", "").replace(",", ".") if str(v).count(",") else str(v).strip()
    try:
        return float(s)
    except Exception:
        return None


def parse_gv():
    import openpyxl
    wb = openpyxl.load_workbook(f"{BASE}/gv100ad.xlsx", read_only=True, data_only=True)
    ws = wb["Onlineprodukt_Gemeinden31122024"]
    out = {}
    for r in ws.iter_rows(min_row=9, values_only=True):
        if r[0] is None or str(r[0]).strip() not in ("60", "60.0"):
            continue
        parts = [str(r[i]).strip() if r[i] is not None else "" for i in (2, 3, 4, 5, 6)]
        if any(p in ("", "None") for p in parts):
            continue
        ars = "".join(p.zfill(w) for p, w in zip(parts, (2, 1, 2, 4, 3)))
        ags = ars[0:5] + ars[9:12]
        name = str(r[7]).strip() if r[7] else ""
        out[ags] = {
            "ags": ags, "ars": ars, "name": name,
            "flaeche_km2": fnum(r[8]), "einwohner": int(fnum(r[9]) or 0) or None,
            "plz": str(r[13]).strip() if r[13] else "",
            "lat": fnum(r[15]), "lon": fnum(r[14]),
        }
    print("Gemeinden in GV100AD:", len(out))
    return out


def fetch_geo():
    bbox = "5.60,49.90,8.80,51.80"
    url = ("https://sgx.geodatenzentrum.de/wfs_vg250?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
           f"&TYPENAMES=vg250:vg250_gem&COUNT=3000&SRSNAME=EPSG:4326&OUTPUTFORMAT=application/json&BBOX={bbox},EPSG:4326")
    data = json.loads(fetch(url).decode("utf-8"))
    print("WFS-Features:", len(data.get("features", [])))
    return data


def simplify_ring(ring, tol=0.0012):
    """Douglas-Peucker auf offener Linie. Wichtig: geschlossene Ringe zuerst oeffnen —
    sonst ist die Basislinie ein Punkt und alle Abstaende werden 0 (Ring kollabiert)."""
    def dp(pts, eps):
        if len(pts) < 3:
            return pts
        dmax, idx = 0.0, 0
        x1, y1 = pts[0]
        x2, y2 = pts[-1]
        dx, dy = x2 - x1, y2 - y1
        norm = math.hypot(dx, dy)
        for i in range(1, len(pts) - 1):
            x0, y0 = pts[i]
            if norm < 1e-12:
                d = math.hypot(x0 - x1, y0 - y1)
            else:
                d = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / norm
            if d > dmax:
                dmax, idx = d, i
        if dmax > eps and idx > 0:
            return dp(pts[:idx + 1], eps)[:-1] + dp(pts[idx:], eps)
        return [pts[0], pts[-1]]

    if len(ring) < 4:
        return ring
    geschlossen = len(ring) > 2 and ring[0] == ring[-1]
    pts = [list(p) for p in (ring[:-1] if geschlossen else ring)]
    if len(pts) < 3:
        return ring
    # Startpunkt in die Mitte der laengsten Kante legen, damit DP nicht an einer Ecke klebt
    simp = dp(pts + [pts[0]], tol) if not geschlossen else dp(pts + [pts[0]], tol)
    if len(simp) < 4:
        # zu stark vereinfacht -> Originalring mit duenner Ausduennung
        simp = pts[::max(1, len(pts) // 24)] + [pts[0]]
    if geschlossen and simp[0] != simp[-1]:
        simp.append(simp[0])
    return simp


def main():
    gv = parse_gv()
    geo = fetch_geo()
    feats = []
    used = set()
    for f in geo.get("features", []):
        p = f.get("properties", {})
        ags = str(p.get("ags") or "").strip()
        g = gv.get(ags)
        if not g:
            continue
        lat, lon = g["lat"], g["lon"]
        if lat is None or lon is None:
            continue
        km = hav(TROISDORF[0], TROISDORF[1], lat, lon)
        if km > RADIUS_KM:
            continue
        used.add(ags)
        geom = f["geometry"]
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        simp = []
        for poly in polys:
            rings = [simplify_ring(r) for r in poly[:1]]
            simp.append(rings)
        feats.append({
            "ags": ags, "name": g["name"], "plz": g["plz"],
            "einwohner": g["einwohner"], "flaeche_km2": g["flaeche_km2"],
            "lat": rel(lat), "lon": rel(lon), "km": round(km, 1),
            "geom": {"type": "MultiPolygon", "coordinates": simp},
        })
    # Gemeinden ohne VG250-Treffer (z.B. Grenzfaelle) ueber Koordinaten ergaenzen, ohne Geometrie
    fehlend = 0
    for ags, g in gv.items():
        if ags in used or not g["lat"] or not g["lon"]:
            continue
        km = hav(TROISDORF[0], TROISDORF[1], g["lat"], g["lon"])
        if km <= RADIUS_KM:
            fehlend += 1
            feats.append({"ags": ags, "name": g["name"], "plz": g["plz"], "einwohner": g["einwohner"],
                          "flaeche_km2": g["flaeche_km2"], "lat": rel(g["lat"]), "lon": rel(g["lon"]),
                          "km": round(km, 1), "geom": None})
    feats.sort(key=lambda x: x["km"])
    out = f"{BASE}/gemeinden_roh.json"
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(feats, fh, ensure_ascii=False, separators=(",", ":"))
    mit = sum(1 for f in feats if f["geom"])
    print(f"Gemeinden im Radius: {len(feats)} (mit Grenzen {mit}, ohne {fehlend})")
    print(f"Datei: {os.path.getsize(out)//1024} KB")
    print("Naechste 6:", [(f['name'], f['km'], f['einwohner']) for f in feats[:6]])


def rel(v, nd=5):
    return round(v, nd)


if __name__ == "__main__":
    main()
