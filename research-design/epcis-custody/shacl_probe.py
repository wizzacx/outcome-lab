import json,sys,hashlib
from pathlib import Path
from rdflib import Graph,Namespace,RDF,URIRef,Literal
from pyshacl import validate
from pyshacl.errors import ShapeLoadError
S=Namespace('http://www.w3.org/ns/shacl#');E=Namespace('https://ref.gs1.org/epcis/')
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
g=Graph().parse(root/'epcis-shacl.ttl',format='turtle');p=Graph();p+=g
ta=sorted({s for s in g.subjects(RDF.type,S.NodeShape) if (s,S.path,None) in g},key=str)
refs=sorted([(s,o) for s,_,o in g.triples((None,S.node,None)) if (o,S.path,None) in g],key=lambda x:(str(x[0]),str(x[1])))
for x in ta:p.remove((x,RDF.type,S.NodeShape));p.add((x,RDF.type,S.PropertyShape))
for s,o in refs:p.remove((s,S.node,o));p.add((s,S.property,o))
p.serialize(out/'candidate-shapes.ttl',format='turtle')
doc=json.load(open(Path(__file__).parent/'fixtures/RentalCustodyPickupReturn.json'));doc['@context']=json.load(open(root/'epcis-context.jsonld'))['@context']
data=Graph().parse(data=json.dumps(doc),format='json-ld')
# A concrete wrong-shape control, not an application agreement test:
bad=Graph();bad+=data
one=next(bad.subjects(RDF.type,E.ObjectEvent));bad.remove((one,E.eventTime,None))
graphs={'empty':Graph(),'pickup-return':data,'missing-eventTime':bad}
result={'shape_sha256':hashlib.sha256((root/'epcis-shacl.ttl').read_bytes()).hexdigest(),'node_shape_with_path':[str(x) for x in ta],
 'node_reference_to_property_shape':[[str(x),str(y)] for x,y in refs],'removed':len(g-p),'added':len(p-g),'cases':[]}
for name,d in graphs.items():
    d.serialize(out/(name+'.ttl'),format='turtle')
    for variant,shapes in [('official',g),('candidate',p)]:
        try:
            ok,_,report=validate(d,shacl_graph=shapes,inference='none')
            r={'loaded':True,'conforms':bool(ok),'report':str(report)}
        except Exception as e:r={'loaded':False,'type':type(e).__name__,'message':str(e)}
        result['cases'].append({'data':name,'variant':variant,**r})
(out/'pyshacl.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('node_shape_with_path','node_reference_to_property_shape','cases')},indent=2))
for r in result['cases']: print(r['data'],r['variant'],r.get('loaded'),r.get('conforms'),r.get('type'),str(r.get('report',''))[:280])
