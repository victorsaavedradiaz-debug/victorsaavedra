"""Read aggregate locations from the intended GoatCounter site, never log secrets."""
from datetime import datetime,date,time
from pathlib import Path
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
import argparse,json,os,re,unicodedata

TARGET='https://victorsaavedra.goatcounter.com'
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def plain(s):
    return ''.join(c for c in unicodedata.normalize("NFKD",s.casefold().strip()) if not unicodedata.combining(c))

def is_unknown(s):
    return s.strip().casefold() in ('','unknown','(unknown)','desconocido','(desconocido)','xx','zz')

def rows(get,path,params):
    for i in range(10):
        p=get(path,dict(params,limit=100,offset=i*100))
        raw=p.get('stats')
        if raw is None: raw=[]
        more=p.get('more')
        if not isinstance(raw,list) or not isinstance(more,bool) or (more and len(raw)!=100):
            raise ValueError('Respuesta geográfica incompleta')
        for row in raw:
            if (not isinstance(row,dict) or not isinstance(row.get('name'),str)
                or type(row.get('count')) is not int or row['count']<0):
                raise ValueError('Respuesta geográfica no reconocida')
            if row['count']>0: yield row
        if not more: return
    raise ValueError('No se pudo completar la paginación')

def collect(get,countries,state_names,today):
    try: start=today.replace(year=today.year-1)
    except ValueError: start=today.replace(year=today.year-1,day=28)
    zone=ZoneInfo('Atlantic/Canary')
    query={'start':datetime.combine(start,time.min,zone).isoformat(),
           'end':datetime.combine(today,time(23),zone).isoformat()}
    country_codes=set()
    for r in rows(get,'locations',query):
        raw=r.get('id','')
        if not isinstance(raw,str):raise ValueError('Código de país no válido')
        if is_unknown(raw) and is_unknown(r['name']):continue
        code=countries.get(raw.upper()) or countries.get(plain(r['name']))
        if not code and is_unknown(r['name']):continue
        if not code:raise ValueError('País sin equivalencia cartográfica; se conserva el mapa anterior')
        if code in country_codes:raise ValueError('País duplicado en la consulta')
        country_codes.add(code)

    state_codes=set(); unknown=False
    if 'US' in country_codes:
        regions=list(rows(get,'locations/US',query))
        unknown=not regions
        for r in regions:
            name=r['name']
            if is_unknown(name):unknown=True;continue
            k=r.get('id','')
            k=k.upper() if isinstance(k,str) else ''
            state=k if k in state_names else state_names.get(plain(name))
            if not state:
                # A non-state territory must not be assigned to any state.
                if plain(name) in ('puerto rico','guam','american samoa','us virgin islands','northern mariana islands'):
                    unknown=True;continue
                raise ValueError('Región estadounidense sin equivalencia; se conserva el mapa anterior')
            state_codes.add(state)
    return dict(period_start=start.isoformat(),period_end=today.isoformat(),countries=sorted(country_codes),
                us_states=sorted(state_codes),us_unknown=unknown)

def get_secure(token,path,params):
    if path not in ('locations','locations/US'):raise ValueError('Ruta fuera del alcance autorizado')
    req=Request(f'{TARGET}/api/v0/stats/{path}?'+urlencode(params),
                headers={'Authorization':'Bearer '+token,'Accept':'application/json','Content-Type':'application/json','User-Agent':'Mapa de visitas (lectura semanal)'})
    with build_opener(NoRedirect()).open(req,timeout=20) as res:
        if res.headers.get_content_type()!='application/json':raise ValueError('La API no devolvió JSON')
        body=res.read(2_000_001)
        if len(body)>2_000_000:raise ValueError('Respuesta demasiado grande')
        return json.loads(body)

def lookup(assets):
    countries={'UK':'GB','United States':'US','republic of moldova':'MD'}
    countries={plain(k) if len(k)>2 else k:v for k,v in countries.items()}
    for c in json.loads((assets/'countries-reference.json').read_text()):
        code=c["cca2"];countries[code]=code
        for name in (c["name"]["common"],c["name"]["official"]):countries[plain(name)]=code
    states={}
    for f in json.loads((assets/'states-world.geojson').read_text())['features']:
        p=f['properties']
        if p.get('adm0_a3')=='USA' and re.fullmatch(r'US-[A-Z]{2}',p.get('iso_3166_2','')):
            code=p['iso_3166_2'];states[code]=code;states[plain(p['name'])]=code
    return countries,states
def main():
    p=argparse.ArgumentParser();p.add_argument('assets',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
    secret=os.environ.get('GOATCOUNTER_MAP_READ')
    if not secret:raise SystemExit('Falta el secreto de solo lectura en GitHub.')
    try:
        country,state=lookup(args.assets)
        actual=collect(lambda endpoint,params:get_secure(secret,endpoint,params),country,state,datetime.now(ZoneInfo('Atlantic/Canary')).date())
        args.output.write_text(json.dumps(actual,ensure_ascii=False)+'\n')
    except Exception as e:
        # Never include headers, credentials, or raw responses in build logs.
        raise SystemExit('Lectura sin completar: '+(str(e) if isinstance(e,ValueError) and str(e).startswith(('País','Región','Código','No ','Respuesta','La API')) else type(e).__name__)) from None
if __name__=='__main__':main()
