from pathlib import Path
import base64, json, html, argparse, zipfile, os
from math import hypot

W=(1000,525); E=(420,525)
args=argparse.ArgumentParser()
args.add_argument('snapshot',type=Path)
args.add_argument('output',type=Path)
opt=args.parse_args()
root=Path(__file__).resolve().parent
base=root
assets=Path(os.environ['MAPA_ASSETS'])
snapshot=json.loads(opt.snapshot.read_text())
reference={x['cca2']:x for x in json.loads((assets/'countries-reference.json').read_text())}
flags_archive=zipfile.ZipFile(assets/'flags-all.zip')
flag_root=next(x for x in flags_archive.namelist() if x.endswith('/flags/4x3/us.svg')).removesuffix('us.svg')

# Representative points within the countries. Label offsets leave room for nearby flags.
world=[]
eu=[]
def wp(lon,lat):return (28+(lon+180)*944/360,16+(84-lat)*3.14)
def ep(lon,lat):return (22+(lon+15)*6.7,22+(71-lat)*12)
expected=set(snapshot['countries'])
if any(not isinstance(code,str) or len(code)!=2 or code!=code.upper() for code in expected):
 raise ValueError('Conjunto de países vacío o no reconocido')
known={row[0].upper() for row in world+eu}
world=[row for row in world if row[0].upper() in expected]
eu=[row for row in eu if row[0].upper() in expected]
for code in sorted(expected-known):
 r=reference.get(code)
 if not r or len(r.get('latlng',[]))!=2:raise ValueError('No hay coordenadas de referencia para '+code)
 lat,lon=r['latlng'];name=r.get('translations',{}).get('spa',{}).get('common') or r['name']['common']
 p=ep if r['region']=='Europe' and -16<lon<43 and 33<lat<69 else wp
 selected=eu if p==ep else world;ww,hh=E if p==ep else W
 ax,ay=p(lon,lat)
 candidates=[(ax,ay)]+[(ax+dx,ay+dy) for dx in (0,-48,48,-96,96,-144,144) for dy in (0,-42,42,-84,84,-126,126)]
 candidates=[(x,y) for x,y in candidates if 23<x<ww-23 and 24<y<hh-24]
 if not candidates:raise ValueError('No hay espacio en el mapa para '+code)
 def penalty(q):
  x,y=q;distance=hypot(x-ax,y-ay)
  crowded=sum(max(0,1.1-hypot((x-other[0])/(88 if p==wp else 47),(y-other[1])/(75 if p==wp else 45))) for *_,other in selected)
  return distance+1000*crowded
 xy=min(candidates,key=penalty);selected.append((code.lower(),name,lon,lat,xy))
geo=json.loads((assets/'earth.geojson').read_text())
def coord(l,p):
 return p(l[0],l[1])
def path(poly,p):
 chunks=[]
 for ring in poly:
  if len(ring)<4:continue
  pts=[coord(l,p) for l in ring[:-1]]
  if pts:chunks.append('M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'Z')
 return ''.join(chunks)
def draw_land(p,view):
 paths=[]
 for feature in geo['features']:
  geom=feature['geometry']
  if not geom: continue
  polys=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
  for polygon in polys:
   outline=[coord(ll,p) for ll in polygon[0]]
   xs,ys=zip(*outline)
   if max(xs)<0 or min(xs)>view[0] or max(ys)<0 or min(ys)>view[1]:continue
   if p==wp and feature['properties'].get('ADM0_A3')=='ATA':continue
   paths.append(f'<path d="{path(polygon,p)}"/>')
 return ''.join(paths)
def number(v):return f'{v:.2f}'.rstrip('0').rstrip('.')
def hr(x1,y1,x2,y2,cl=''):
 return f'<path class="{cl}" d="M {number(x1)} {number(y1)} L {number(x2)} {number(y2)}"/>'
def map_content(data,project,view,worldpanel):
 width,height=view
 out=[]
 if worldpanel:
  for lon in range(-150,180,30):
   x=project(lon,0)[0];out.append(hr(x,23,x,height-22,'gridline'))
  for lat in range(-60,61,30):
   y=project(0,lat)[1];out.append(hr(28,y,width-28,y,'gridline'))
 else:
  for lon in range(-10,46,10):
   x=project(lon,0)[0];out.append(hr(x,0,x,height,'gridline'))
  for lat in range(35,71,10):
   y=project(0,lat)[1];out.append(hr(0,y,width,y,'gridline'))
 out.append('<g class="land">'+draw_land(project,view)+'</g>')
 if worldpanel:
  l,t=project(-13,70);r,b=project(38,35)
  out.append(f'<rect class="locator" x="{l:.1f}" y="{t:.1f}" width="{r-l:.1f}" height="{b-t:.1f}" rx="7"/>')
 buttons=[]
 for code,name,lon,lat,pos in data:
  x,y=project(lon,lat);bx,by=pos
  if hypot(x-bx,y-by)>13:
   out.append(hr(x,y,bx,by,'leader'))
   out.append(f'<circle class="anchor" cx="{x:.2f}" cy="{y:.2f}" r="{2.7 if worldpanel else 2.2}"/>')
  raw=flags_archive.read(flag_root+code+'.svg')
  assert b'<svg' in raw and not any(z in raw.lower() for z in [b'<script',b'onload=',b'http-equiv'])
  image=base64.b64encode(raw).decode('ascii')
  buttons.append(f'<button class="flag" type="button" aria-label="{html.escape(name)}" data-country="{code}" style="--x:{bx/width*100:.3f}%;--y:{by/height*100:.3f}%"><img alt="" draggable="false" width="32" height="24" src="data:image/svg+xml;base64,{image}"></button>')
 if worldpanel:
  buttons.append('<a class="europe-jump" href="#europa" aria-label="Ir a la ampliación de Europa" style="--x:53%;--y:15%">Europa <span aria-hidden="true">↗</span></a>')
 return f'<div class="mapbox {"world" if worldpanel else "europe"}"><svg aria-hidden="true" focusable="false" viewBox="0 0 {width} {height}">' + ''.join(out) + '</svg>' + ''.join(buttons) + '</div>'

badge='<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.25"/><path d="M3 12h18M12 3c2 2.5 3.2 5.5 3.2 9S14 18.5 12 21c-2-2.5-3.2-5.5-3.2-9S10 5.5 12 3Z" stroke="currentColor" stroke-width="1.25"/></svg>'
body=f"""
<main>
 <header class="hero">
  <a class="return-home" href="index.html">← Volver a la portada</a>
  <div class="eyebrow">{badge}<span>Mi web, en el mapa</span></div>
  <h1>¿Desde dónde me visitan?</h1>
  <div class="subtitle"><p>Pasa el ratón sobre una bandera o tócala para ver el país. {("Pulsa la bandera de Estados Unidos para ver sus estados." if "US" in expected else "")}</p><span class="period">Dic. 2025 – dic. 2026</span></div>
 {('<p class="demo-banner">Vista de prueba: datos ficticios. No son visitas reales.</p>' if snapshot.get('demo') else '')}
 </header>
 <div class="atlas">
  <section class="panel global" aria-labelledby="tit-mundo">
   <div class="panelbar"><h2 id="tit-mundo">Mapamundi</h2><span>Vista general</span></div>
   {map_content(world,wp,W,True)}
  </section>
  <section class="panel inset" id="europa" tabindex="-1" aria-labelledby="tit-europa">
   <div class="panelbar"><h2 id="tit-europa">Europa</h2><span>Ampliación</span></div>
   {map_content(eu,ep,E,False)}
  </section>
 </div>
 <footer><span>Datos de origen: GoatCounter.</span><span>Cartografía: <a href="https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/" target="_blank" rel="noopener noreferrer">Natural Earth</a></span></footer>
 <div id="country-tooltip" class="tooltip" aria-hidden="true" hidden></div>
</main>
"""
css=(base/'map.css').read_text()
js=(base/'map.js').read_text()
license=(assets/'flag-license.txt').read_text() if (assets/'flag-license.txt').exists() else 'Flag assets: flag-icons by Lipis, MIT License (https://github.com/lipis/flag-icons).'
doc='<!doctype html>\n<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light"><title>¿Desde dónde me visitan? · Mapamundi interactivo</title><style>'+css+'</style></head><body>'+body+'<script>'+js+'</script><!-- Flags: https://github.com/lipis/flag-icons\n'+license.replace('--','—')+'\n--></body></html>'
opt.output.write_text(doc)
