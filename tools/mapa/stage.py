"""Insert the map block in a staging copy, never in the source index."""
import json,re,sys
from pathlib import Path
here=Path(__file__).resolve().parent
out, mapfile, snapshot=map(Path,sys.argv[1:])
site_index=out/'index.html'
current=site_index.read_bytes().decode('utf-8')
markup=mapfile.read_text()
data=json.loads(snapshot.read_text())
assert len(re.findall(r'<button class="flag"[^>]+data-country=',markup))==len(data['countries'])
assert len(re.findall(r'<path class="state observed"',markup))==len(data['us_states'])
assert 'GOATCOUNTER_MAP_READ' not in markup
match=re.search(r'<g class="land">(.*?)</g>',markup,re.S)
if not match:raise SystemExit('No se generó la cartografía')
body=(here/'portada.html').read_text().replace('%%SILUETA%%',match[1])
css=(here/'portada.css').read_text()
before='<section id="contacto">'
if current.count(before)!=1 or current.count('</style>')!=1 or 'id="mapa-visitas"' in current:
 raise SystemExit('La portada cambió. No se inserta el bloque automáticamente.')
cut=current.index(before)
if current.rfind('<section id="trayectoria">',0,cut)<0:raise SystemExit('No se encontró el punto acordado después de Trayectoria.')
revised=current.replace(before,body+'\n'+before,1).replace('</style>',css+'</style>',1)
if data.get('demo'):
    # Do not let a test opened through any HTTP server count as a real visit.
    revised=re.sub(r'<script\b[^>]*>\s*window\.goatcounter[\s\S]*?</script>','',revised)
    revised=re.sub(r'<script\b[^>]*data-goatcounter=[^>]+>[\s\S]*?</script>','',revised)

assets=out/'assets'
assets.mkdir(exist_ok=True)
public={k:data[k] for k in ('period_start','period_end','countries','us_states','us_unknown')}
if data.get('demo'):public['demo']=True
(assets/'mapa-visitas-corte.json').write_text(json.dumps(public, ensure_ascii=False)+'\n')
(out/'mapa-visitas.html').write_text(markup)
site_index.write_text(revised)
