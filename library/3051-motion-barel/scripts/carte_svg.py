"""Local SVG map of a region (Natural Earth 50m via world-atlas, public domain), equirectangular projection.

One <path> per country (id="pays-<name>", data-nom="<French name>"), class "region" for the listed countries, optional city position.
Downloads the data once (cdn.jsdelivr.net/npm/world-atlas@2); the resulting SVG loads nothing at render time.
Usage: python -I carte_svg.py output.svg [--cadre LON0 LON1 LAT0 LAT1] [--ville NAME LON LAT] [--region "Togo,Benin,..."]
Default: West Africa, ECOWAS countries and neighbors; no city without --ville.
"""
import argparse, json, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("sortie")
ap.add_argument("--cadre", nargs=4, type=float, default=[-18.5, 16.5, 2.5, 25.5], metavar=("LON0", "LON1", "LAT0", "LAT1"))
ap.add_argument("--ville", nargs=3, default=None, metavar=("NAME", "LON", "LAT"))
ap.add_argument("--region", default="Togo,Benin,Ghana,Burkina Faso,Côte d'Ivoire,Nigeria,Niger,Mali,Senegal,Gambia,Guinea,Guinea-Bissau,Sierra Leone,Liberia,Mauritania")
ap.add_argument("--largeur", type=int, default=1920)
ap.add_argument("--hauteur", type=int, default=1080)
a = ap.parse_args()
FR = {"Togo": "Togo", "Benin": "Bénin", "Ghana": "Ghana", "Burkina Faso": "Burkina Faso", "Côte d'Ivoire": "Côte d'Ivoire",
      "Nigeria": "Nigeria", "Niger": "Niger", "Mali": "Mali", "Senegal": "Sénégal", "Gambia": "Gambie", "Guinea": "Guinée",
      "Guinea-Bissau": "Guinée-Bissau", "Sierra Leone": "Sierra Leone", "Liberia": "Liberia", "Mauritania": "Mauritanie",
      "Cameroon": "Cameroun", "Chad": "Tchad", "Algeria": "Algérie", "Morocco": "Maroc", "W. Sahara": "Sahara occidental",
      "Central African Rep.": "Centrafrique", "Eq. Guinea": "Guinée équatoriale", "Gabon": "Gabon", "Libya": "Libye",
      "Sudan": "Soudan", "Congo": "Congo", "Dem. Rep. Congo": "RD Congo", "Cabo Verde": "Cap-Vert"}
region = {x.strip() for x in a.region.split(",") if x.strip()}
topo = json.loads(urllib.request.urlopen("https://cdn.jsdelivr.net/npm/world-atlas@2/countries-50m.json", timeout=60).read())
sx, sy = topo["transform"]["scale"]; tx, ty = topo["transform"]["translate"]
arcs = []
for arc in topo["arcs"]:
    x = y = 0; pts = []
    for dx, dy in arc:
        x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
    arcs.append(pts)
def arc(i): return arcs[i] if i >= 0 else arcs[~i][::-1]
LON0, LON1, LAT0, LAT1 = a.cadre; W, H = a.largeur, a.hauteur
k = min(W / (LON1 - LON0), H / ((LAT1 - LAT0) * 1.02))
def P(lon, lat): return ((lon - LON0) * k, (LAT1 - lat) * k * 1.02)
def ident(nom):
    s = nom.lower()
    for x, y in (("é", "e"), ("è", "e"), ("ô", "o"), ("'", ""), (" ", "-"), (".", "")): s = s.replace(x, y)
    return s
paths = []
for g in topo["objects"]["countries"]["geometries"]:
    name = g.get("properties", {}).get("name")
    if not name: continue
    polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]] if g["type"] == "Polygon" else []
    d = []
    for poly in polys:
        for ring in poly:
            pts = []
            for i in ring: pts.extend(arc(i)[:-1] if pts else arc(i))
            xy = [P(*p) for p in pts]
            if not any(-200 < x < W + 200 and -200 < y < H + 200 for x, y in xy): continue
            d.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in xy) + "Z")
    if d:
        fr = FR.get(name, name)
        cls = "pays region" if name in region else "pays"
        paths.append(f'  <path id="pays-{ident(fr)}" data-nom="{fr}" class="{cls}" d="{"".join(d)}"/>')
if a.ville:
    vn, vlon, vlat = a.ville[0], float(a.ville[1]), float(a.ville[2])
    vx, vy = P(vlon, vlat)
    ville = f"{vn}: x={vx:.1f} y={vy:.1f}. "
    ville_msg = f"{vn} at ({vx:.1f}, {vy:.1f})"
else:
    ville, ville_msg = "", "no city"
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
       f'  <!-- Natural Earth 50m (public domain) via world-atlas, equirectangular projection. {ville}Class "region" = countries of the region. -->\n'
       + "\n".join(paths) + "\n</svg>\n")
open(a.sortie, "w", encoding="utf-8").write(svg)
print(f"{len(paths)} countries; {ville_msg}; {len(svg)//1024} KB → {a.sortie}")
