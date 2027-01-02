"""Exploratory shape-graph structural repair, not official GS1 conformance."""
from pathlib import Path
import json,sys
from rdflib import Graph,Namespace,RDF
from pyshacl import validate
S=Namespace('http://www.w3.org/ns/shacl#');E=Namespace('https://ref.gs1.org/epcis/')
g=Graph().parse(sys.argv[1],format='turtle');out=Path(sys.argv[2])
# Correct the one additional parse-error reference observed in Jena.
fix=[(s,o) for s,_,o in g.triples((None,S.property,None)) if (o,S.path,None) not in g]
assert len(fix)==1
for s,o in fix:g.remove((s,S.property,o));g.add((s,S.node,o))
g.serialize(out/'candidate-v2.ttl',format='turtle')
d=Graph().parse(sys.argv[3],format='turtle')
bad=Graph();bad+=d;one=next(bad.subjects(RDF.type,E.ObjectEvent));bad.remove((one,E.eventTime,None))
bad.serialize(out/'jena-missing-eventTime.ttl',format='turtle')
results=[]
for name,data in [('empty',Graph()),('pickup-return',d),('missing-eventTime',bad)]:
 try:
  ok,_,report=validate(data,shacl_graph=g,inference='none')
  r={'loaded':True,'conforms':bool(ok),'report':str(report)}
 except Exception as e:r={'loaded':False,'type':type(e).__name__,'error':str(e)}
 results.append({'name':name,**r})
(out/'candidate-v2-results.json').write_text(json.dumps({'additional_edge_changes':[[str(s),str(o)] for s,o in fix],'results':results},indent=2)+'\n')
for r in results:print(r['name'],r.get('loaded'),r.get('conforms'),r.get('type'),str(r.get('report',''))[:200])
