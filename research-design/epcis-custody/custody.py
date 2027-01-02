"""Narrow rental custody contract; format mapping is not a truth oracle."""
import copy,datetime as dt,json,uuid
from pathlib import Path
from lxml import etree as E
CONTEXT='https://ref.gs1.org/standards/epcis/epcis-context.jsonld'
NS='urn:epcglobal:epcis:xsd:2'
CBV='urn:epcglobal:cbv:'
ASSET='urn:epc:id:grai:0614141.12345.400'
SITE='urn:epc:id:sgln:0614141.00001.0'
SELLER='urn:epc:id:pgln:0614141.00001'
BUYER='urn:epc:id:pgln:0614141.00002'
REF='urn:epc:id:gdti:0614141.00001.1618034'
DOMAIN='rental-custody'
def dump(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def contract(case):
    return {'domain':DOMAIN,'order':REF,'state':'canceled' if case=='canceled' else 'due','asset':ASSET,'site':SITE,
      'seller':SELLER,'buyer':BUYER,'pickup_window':['2030-06-01T14:00:00Z','2030-06-01T14:15:00Z'],
      'return_window':['2030-06-01T15:00:00Z','2030-06-01T15:15:00Z']}
def events(case):
    c=contract(case)
    def event(leg,time,src,dst):
        return {'id':'urn:uuid:'+str(uuid.uuid5(uuid.NAMESPACE_URL,REF+'/'+leg)),'asset':c['asset'],'site':c['site'],'reference':c['order'],
          'at':time,'source':src,'destination':dst,'step':'accepting','action':'OBSERVE'}
    p=event('pickup','2030-06-01T14:05:00Z',c['seller'],c['buyer'])
    r=event('return','2030-06-01T15:05:00Z',c['buyer'],c['seller'])
    if case=='pickup-only':return [p]
    changes={'wrong-asset':('asset','urn:epc:id:grai:0614141.12345.401'),
      'wrong-site':('site','urn:epc:id:sgln:0614141.00002.0'),
      'wrong-window':('at','2030-06-01T14:30:00Z'),
      'wrong-party':('destination','urn:epc:id:pgln:0614141.00003'),
      'wrong-order':('reference','urn:epc:id:gdti:0614141.00001.1618035')}
    if case in changes:k,v=changes[case];p[k]=v
    if case=='return-before-pickup':return [r,p]
    if case in ('booking-only','canceled','missing-source'):return None
    return [p,r]
def jsondoc(evs):
    return {'@context':[CONTEXT],'type':'EPCISDocument','schemaVersion':'2.0','creationDate':'2030-06-01T15:16:00Z',
      'epcisBody':{'eventList':[{'type':'ObjectEvent','eventTime':x['at'],'eventTimeZoneOffset':'+00:00','eventID':x['id'],
        'epcList':[x['asset']],'action':x['action'],'bizStep':x['step'],'readPoint':{'id':x['site']},
        'bizTransactionList':[{'type':'po','bizTransaction':x['reference']}],
        'sourceList':[{'type':'possessing_party','source':x['source']}],
        'destinationList':[{'type':'possessing_party','destination':x['destination']}]} for x in evs]}}
def xmlbytes(evs):
    a=E.Element('{'+NS+'}EPCISDocument',nsmap={'epcis':NS},schemaVersion='2.0',creationDate='2030-06-01T15:16:00Z')
    el=E.SubElement(E.SubElement(a,'EPCISBody'),'EventList')
    def add(parent,name,text=None,**attrs):
        n=E.SubElement(parent,name,**attrs);n.text=text;return n
    for x in evs:
        n=add(el,'ObjectEvent')
        add(n,'eventTime',x['at']);add(n,'eventTimeZoneOffset','+00:00');add(n,'eventID',x['id'])
        add(add(n,'epcList'),'epc',x['asset']);add(n,'action',x['action'])
        add(n,'bizStep',CBV+'bizstep:'+x['step'])
        add(add(n,'readPoint'),'id',x['site'])
        add(add(n,'bizTransactionList'),'bizTransaction',x['reference'],type=CBV+'btt:po')
        add(add(n,'sourceList'),'source',x['source'],type=CBV+'sdt:possessing_party')
        add(add(n,'destinationList'),'destination',x['destination'],type=CBV+'sdt:possessing_party')
    return E.tostring(a,xml_declaration=True,encoding='UTF-8',pretty_print=True)
def encode(arm,evs):
    if evs is None:return None
    if arm=='direct':return dump(evs)
    if arm=='epcis-json':return (json.dumps(jsondoc(evs),indent=2)+'\n').encode()
    if arm=='epcis-xml':return xmlbytes(evs)
    raise ValueError('unknown format')
def exactly(xs):
    if not isinstance(xs,list) or len(xs)!=1:raise ValueError('cardinality')
    return xs[0]
def unprefix(v,p):
    if not v.startswith(p):raise ValueError('invalid CBV identifier')
    return v[len(p):]
def normalize(arm,data):
    if arm=='direct':
        rows=json.loads(data)
        if not isinstance(rows,list):raise ValueError('not event list')
        return rows
    if arm=='epcis-json':
        j=json.loads(data)
        if j['@context']!=[CONTEXT] or j['type']!='EPCISDocument':raise ValueError('document/context')
        rows=[]
        for x in j['epcisBody']['eventList']:
            b,s,d=map(exactly,(x['bizTransactionList'],x['sourceList'],x['destinationList']))
            if x['type']!='ObjectEvent' or b['type']!='po' or s['type']!='possessing_party' or d['type']!='possessing_party':raise ValueError('type')
            rows.append({'id':x['eventID'],'asset':exactly(x['epcList']),'site':x['readPoint']['id'],'reference':b['bizTransaction'],
                'at':x['eventTime'],'source':s['source'],'destination':d['destination'],'step':x['bizStep'],'action':x['action']})
        return rows
    x=E.fromstring(data,parser=E.XMLParser(resolve_entities=False,no_network=True))
    if x.tag!='{'+NS+'}EPCISDocument':raise ValueError('document')
    rows=[]
    for ev in x.findall('EPCISBody/EventList/*'):
        b,s,d=[exactly(ev.findall(p)) for p in ('bizTransactionList/bizTransaction','sourceList/source','destinationList/destination')]
        if ev.tag!='ObjectEvent' or b.get('type')!=CBV+'btt:po' or s.get('type')!=CBV+'sdt:possessing_party' or d.get('type')!=CBV+'sdt:possessing_party':raise ValueError('type')
        rows.append({'id':ev.findtext('eventID'),'asset':exactly(ev.findall('epcList/epc')).text,'site':ev.findtext('readPoint/id'),'reference':b.text,
            'at':ev.findtext('eventTime'),'source':s.text,'destination':d.text,'step':unprefix(ev.findtext('bizStep'),CBV+'bizstep:'),'action':ev.findtext('action')})
    return rows
def at(t):
    a=dt.datetime.fromisoformat(t.replace('Z','+00:00'))
    if a.utcoffset() is None:raise ValueError('no zone')
    return a.astimezone(dt.timezone.utc)
def predicate(c,rows):
    if not 1<=len(rows)<=2:raise ValueError('wrong count')
    ids=set();previous=None
    for i,x in enumerate(rows):
        src,dst=(c['seller'],c['buyer']) if i==0 else (c['buyer'],c['seller'])
        window=c['pickup_window'] if i==0 else c['return_window']
        when=at(x['at']);lo,hi=map(at,window)
        if not (lo<=when<hi) or previous is not None and when<=previous:raise ValueError('custody event time')
        previous=when
        if x['id'] in ids or not x['id'].startswith('urn:uuid:'):raise ValueError('event id')
        ids.add(x['id'])
        if x!={'id':x['id'],'asset':c['asset'],'site':c['site'],'reference':c['order'],'at':x['at'],'source':src,'destination':dst,'step':'accepting','action':'OBSERVE'}:raise ValueError('custody mismatch')
    return 'confirmed' if len(rows)==2 else 'pickup-confirmed'
