"""Two matched extraction approaches; explicit crosswalk and normalization shared."""
import datetime as dt
import json
import re
from pathlib import Path
from jsonpointer import resolve_pointer, JsonPointerException
HERE=Path(__file__).resolve().parent
MAPS=json.loads((HERE/'mapping.json').read_text())
UTC=dt.timezone.utc
TIME_RE=re.compile(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)\Z')
class Hold(ValueError): pass
def manual(src, variant, role, version):
    """No JSON Pointer dependency here; direct field extraction by each vocabulary."""
    if variant=='A' and role=='buyer':
        x=src['request']; return x['equipment' if version==1 else 'assetRef'],x['window']['from'],x['window']['until'],'offset'
    if variant=='A' and role=='merchant':
        if version==1:return src['inventory']['sku'],src['start_s'],src['end_s'],'epoch'
        return src['inventory']['sku'],src['window']['startEpoch'],src['window']['endEpoch'],'epoch'
    if variant=='B' and role=='buyer':
        x=src['booking']['times'];return src['asset_id' if version==1 else 'equipment_id'],x[0],x[1],'epoch'
    if variant=='B' and role=='merchant':
        x=src['reservation'];p=x['period' if version==1 else 'slot'];return x['resource']['code'],p['begin' if version==1 else 'opens'],p['end' if version==1 else 'closes'],'offset'
    raise Hold('unknown vocabulary')
def compiled(src, variant, role, version):
    p=MAPS[f'{variant}-{role}-{version}']
    return *(resolve_pointer(src,p[k]) for k in ('alias','start','end')),p['codec']
def timestamp(v,codec):
    try:
        if codec=='epoch' and type(v) is int:x=dt.datetime.fromtimestamp(v,tz=UTC)
        elif codec=='offset' and isinstance(v,str) and TIME_RE.fullmatch(v):x=dt.datetime.fromisoformat(v.replace('Z','+00:00')).astimezone(UTC)
        else:raise Hold('invalid or timezone-ambiguous instant')
    except (OverflowError,OSError,ValueError) as e:raise Hold('invalid or timezone-ambiguous instant') from e
    if not 2027<=x.year<=2040:raise Hold('outside bounded fixture period')
    return x.strftime('%Y-%m-%dT%H:%M:%SZ')
def normalize(src, crosswalk, arm, role, adapter_version=None):
    try:
        variant=src['variant'];version=src['schema_version']
        if role!=src['role'] or variant not in ('A','B') or type(version) is not int or version not in (1,2) or (adapter_version is not None and version!=adapter_version):raise Hold('unsupported source schema or role')
        alias,start,end,codec={'manual':manual,'compiled':compiled}[arm](src,variant,role,version)
        if not isinstance(alias,str) or not alias:raise Hold('invalid local asset reference')
        candidates={row['asset'] for row in crosswalk['entries'] if row['variant']==variant and row['role']==role and row['alias']==alias}
        if len(candidates)!=1:raise Hold('ambiguous asset mapping' if candidates else 'missing asset mapping')
        asset=next(iter(candidates))
        if not re.fullmatch(r'urn:oc:asset:[a-z0-9-]+',asset):raise Hold('invalid agreed asset identifier')
        start,end=timestamp(start,codec),timestamp(end,codec)
        if start>=end:raise Hold('non-positive interval')
        return {'asset':asset,'start':start,'end':end,'interval':'[start,end)'}
    except (KeyError,IndexError,TypeError,JsonPointerException) as e:raise Hold('unmapped source field') from e
