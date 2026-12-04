"""Recover a previously published geographic cut without credentials."""
from datetime import date
import json,re,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
v=json.loads(src.read_text())
if not isinstance(v,dict) or set(v)!={'period_start','period_end','countries','us_states','us_unknown'}:
    raise SystemExit('La versión anterior no tiene el formato esperado.')
if type(v['us_unknown']) is not bool:
    raise SystemExit('Indicador desconocido.')
a,b=date.fromisoformat(v['period_start']),date.fromisoformat(v['period_end'])
if a>=b or b>date.today():raise SystemExit('Fechas del corte anterior no válidas.')
for field,pattern in (('countries',r'[A-Z]{2}'),('us_states',r'US-[A-Z]{2}')):
    values=v[field]
    if not isinstance(values,list) or any(not isinstance(x,str) or not re.fullmatch(pattern,x) for x in values) or len(set(values))!=len(values):
        raise SystemExit('Códigos geográficos no válidos.')
if v['us_states'] and 'US' not in v['countries']:raise SystemExit('Los estados no coinciden con la lista de países.')
dst.write_text(json.dumps(v,ensure_ascii=False)+'\n')
