from pathlib import Path
from math import sin,cos,tan,radians,log,pi
import argparse,html,json,re,os
p=argparse.ArgumentParser()
p.add_argument('--snapshot',type=Path)
p.add_argument('--output',type=Path,default=Path('mapa-borrador.html'))
p.add_argument('--base',type=Path,default=Path('../mapa/Mapamundi interactivo.html'))
args=p.parse_args()
data=json.loads((Path(os.environ['MAPA_ASSETS'])/'states-world.geojson').read_text())
us={f['properties']['iso_3166_2']:f for f in data['features'] if f['properties'].get('adm0_a3')=='USA'}
assert len(us)==51
visit=None; value={}
if args.snapshot is not None:
 value=json.loads(args.snapshot.read_text());visit=set(value.get('us_states',[]))
 if visit-us.keys():raise ValueError('Códigos de estados no reconocidos')
def paths(f,proj):
 g=f['geometry']
 polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
 return ' '.join('M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in map(lambda a:proj(*a[:2]),ring[:-1]))+'Z' for poly in polys for ring in poly)
lat1,lat2,lat0,lon0=map(radians,[33,45,38,-96])
n=log(cos(lat1)/cos(lat2))/log(tan(pi/4+lat2/2)/tan(pi/4+lat1/2))
F=cos(lat1)*tan(pi/4+lat1/2)**n/n
rho0=F/tan(pi/4+lat0/2)**n
def project(lon,lat):
 lon,lat=map(radians,[lon,lat]);r=F/tan(pi/4+lat/2)**n;t=n*(lon-lon0)
 return (r*sin(t),rho0-r*cos(t))
def contiguous(lon,lat):
 x,y=project(lon,lat);return 395+790*x,246-790*y
def ak(lon,lat):
 if lon>0:lon-=360
 return 20+4.0*(lon+195),568-5.3*(lat-50)
def hi(lon,lat):return 310+11.5*(lon+162),567-12.5*(lat-18)
elements=[]; names_by_code={}
for code,f in us.items():
 name={'US-HI':'Hawái','US-NY':'Nueva York','US-NM':'Nuevo México','US-NC':'Carolina del Norte','US-SC':'Carolina del Sur','US-ND':'Dakota del Norte','US-SD':'Dakota del Sur','US-DC':'Distrito de Columbia','US-PA':'Pensilvania','US-OR':'Oregón'}.get(code,f['properties']['name'])
 names_by_code[code]=name
 href=f'<title>{html.escape(name)}</title>' if visit is not None and code in visit else ''
 elements.append(f'<path class="state{" observed" if href else ""}" data-state="{code}" d="{paths(f,{"US-HI":hi,"US-AK":ak}.get(code,contiguous))}">{href}</path>')
status = ('Pendiente de conectar con GoatCounter. No hay estados confirmados en este borrador.' if visit is None else 'Estados identificados por GoatCounter. No se muestran cifras.' if visit else 'GoatCounter no ha devuelto estados identificados para el período consultado.')
if value.get('us_unknown'):status+=' Algunas visitas no tenían estado identificado.'
names=[names_by_code[c] for c in sorted(visit or [])]
details=''.join(f'<li>{html.escape(x)}</li>' for x in sorted(names))
panel=f'''<section id="estados-unidos" class="panel" hidden tabindex="-1" aria-labelledby="tit-eeuu">
 <div class="panelbar"><h2 id="tit-eeuu">Estados Unidos</h2><button id="close-eeuu" type="button">Cerrar detalle</button></div>
 <p class="state-status">{status}</p>
 <svg class="states-map" viewBox="0 0 790 585" role="img" aria-label="Mapa de Estados Unidos por estados, con Alaska y Hawái en recuadros">
 <rect x="15" y="448" width="270" height="128" rx="8"/><rect x="303" y="501" width="137" height="75" rx="8"/>
 {''.join(elements)}
 </svg>
 {'<ul class="state-list">'+details+'</ul>' if details else ''}
 </section>'''
css='''#estados-unidos{margin-top:16px}.states-map{display:block;width:min(100%,850px);height:auto;margin:auto;background:#e5efee}.states-map rect{fill:none;stroke:#9bada0}.states-map .state{fill:#cad7ca;stroke:#758a7a;stroke-width:.7}.states-map .observed{fill:#2c6e60;stroke:#163b32;stroke-width:1.3}.states-map .observed:hover{fill:#1b4f43}.state-status{margin:12px 15px;color:#4b6469}.state-list{display:flex;flex-wrap:wrap;gap:7px 25px;margin:12px 15px;padding-left:22px}#close-eeuu{cursor:pointer;background:#f6faf8;color:#204d44;border:1px solid #9bada0;border-radius:20px;padding:4px 11px}.states-action{font-size:.77rem}'''
js='''<script>(()=>{const b=document.querySelector('[data-country="us"]');const s=document.getElementById('estados-unidos');if(!b)return;b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls',s.id);b.addEventListener('click',()=>{s.hidden=false;b.setAttribute('aria-expanded','true');s.focus();s.scrollIntoView({block:'start'});});document.getElementById('close-eeuu').addEventListener('click',()=>{s.hidden=true;b.setAttribute('aria-expanded','false');b.focus();});})();</script>'''
out=args.base.read_text().replace('</style>',css+'</style>',1).replace('<footer>',panel+'<footer>',1).replace('</body>',js+'</body>',1)
if value.get('period_end'):
 date=value['period_end']; parts=[int(a) for a in date.split('-')]; stamp=f'{parts[2]:02}/{parts[1]:02}/{parts[0]}'
 out=re.sub(r'<span class="period">[^<]*</span>',f'<span class="period">Últimos 12 meses · {stamp}</span>',out,count=1)
 first=value.get('first_day_available')
 if first and first>value.get('period_start',''):
  fp=[int(a) for a in first.split('-')]; stamp2=f'{fp[2]:02}/{fp[1]:02}/{fp[0]}'
  out=out.replace('GoatCounter, a partir de la lista facilitada.',f'GoatCounter. El panel muestra datos desde el {stamp2}.')
 else:
  out=out.replace('GoatCounter, a partir de la lista facilitada.','GoatCounter.')
out=out.replace('Pasa el ratón sobre una bandera o tócala para ver el país.','Pasa el ratón sobre una bandera para ver el país. Pulsa la de Estados Unidos para ver sus estados.')
args.output.write_text(out)
