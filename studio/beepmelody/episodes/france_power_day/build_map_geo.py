# builds france_power_day/map_geo.json (art-space 180x320) from world-atlas 50m + geonamescache (run once)
import json, math, random, sys
import numpy as np
from PIL import Image, ImageDraw
import geonamescache
EU = json.load(open(sys.argv[1])); OUT = sys.argv[2]
LON0, LON1, LAT0, LAT1 = -5.4, 9.8, 41.2, 51.4
K = math.cos(math.radians(46.3)); S = 180 / ((LON1 - LON0) * K); Y0 = 60
def P(lon, lat): return ((lon - LON0) * K * S, Y0 + (LAT1 - lat) * S)
SS = 4
def rings(g):
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for poly in polys:
        for ring in poly[:1]:
            if all(LON0 - 6 < x < LON1 + 6 and LAT0 - 5 < y < LAT1 + 5 for x, y in ring[:5]) or any(LON0 < x < LON1 and LAT0 < y < LAT1 for x, y in ring):
                yield ring
def mask(names):
    im = Image.new("L", (180 * SS, 320 * SS)); d = ImageDraw.Draw(im)
    for n in names:
        for r in rings(EU[n]): d.polygon([(P(x, y)[0] * SS, P(x, y)[1] * SS) for x, y in r], fill=255)
    a = np.array(im.resize((180, 320), Image.BOX)); return (a > 110).astype(np.uint8)
fr = mask(["France"]); nb = mask([n for n in EU if n != "France"]) * (1 - fr)
g = geonamescache.GeonamesCache()
cities = []
for c in g.get_cities().values():
    if c["countrycode"] != "FR" or not (LAT0 < c["latitude"] < LAT1 and LON0 < c["longitude"] < LON1): continue
    x, y = P(c["longitude"], c["latitude"])
    cities.append([round(x, 2), round(y, 2), c["population"], c["name"]])
cities.sort(key=lambda c: -c[2])
# rural speckle: random land pixels of France
rng = random.Random(7); ys, xs = np.nonzero(fr); idx = list(range(len(xs))); rng.shuffle(idx)
speck = [[int(xs[i]), int(ys[i])] for i in idx[:900]]
json.dump({"proj": [LON0, LON1, LAT0, LAT1, Y0, S, K], "fr": fr.tolist(), "nb": nb.tolist(), "cities": cities, "speck": speck,
           "src": "world-atlas@2.0.2 countries-50m (Natural Earth) + geonamescache (GeoNames cities >15k)"}, open(OUT, "w"))
print(len(cities), fr.sum(), nb.sum(), "y range", np.nonzero(fr.any(1))[0][[0, -1]], "x range", np.nonzero(fr.any(0))[0][[0, -1]])
