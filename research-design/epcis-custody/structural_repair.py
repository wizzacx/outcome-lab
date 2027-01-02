"""Generate a reviewable candidate patch for downloaded GS1 shapes; no vendor files vendored."""
import argparse,collections,difflib,json,re
from pathlib import Path
from rdflib import Graph,Namespace,RDF
from rdflib.compare import isomorphic
S=Namespace('http://www.w3.org/ns/shacl#')
def prepare(path,out):
    original=path.read_text();g=Graph().parse(path,format='turtle');expected=Graph();expected+=g
    typed={s for s in g.subjects(RDF.type,S.NodeShape) if (s,S.path,None) in g}
    nrefs={(s,o) for s,_,o in g.triples((None,S.node,None)) if (o,S.path,None) in g}
    prefs={(s,o) for s,_,o in g.triples((None,S.property,None)) if (o,S.path,None) not in g}
    def ep(x):return 'epcis:'+str(x).rsplit('/',1)[1]
    sections=original.splitlines(keepends=True);current=None;counts=collections.Counter()
    typed_by={ep(s) for s in typed};nrefs_by={(ep(s),ep(o)) for s,o in nrefs};prefs_by={(ep(s),ep(o)) for s,o in prefs}
    rewritten=[]
    for line in sections:
        m=re.match(r'^(epcis:[A-Za-z0-9_]+)\s*$',line)
        if m:current=m.group(1)
        if current in typed_by and re.search(r'\ba\s+sh:NodeShape\b',line):
            line=re.sub(r'(\ba\s+)sh:NodeShape\b',r'\1sh:PropertyShape',line);counts['typed']+=1
        m=re.search(r'\bsh:(node|property)\s+(epcis:[A-Za-z0-9_]+)\b',line)
        if m:
            key=(current,m.group(2))
            if m.group(1)=='node' and key in nrefs_by:line=line[:m.start(1)]+'property'+line[m.end(1):];counts['node_to_property']+=1
            elif m.group(1)=='property' and key in prefs_by:line=line[:m.start(1)]+'node'+line[m.end(1):];counts['property_to_node']+=1
        rewritten.append(line)
    rendered=''.join(rewritten);actual=Graph().parse(data=rendered,format='turtle')
    for s in typed:expected.remove((s,RDF.type,S.NodeShape));expected.add((s,RDF.type,S.PropertyShape))
    for s,o in nrefs:expected.remove((s,S.node,o));expected.add((s,S.property,o))
    for s,o in prefs:expected.remove((s,S.property,o));expected.add((s,S.node,o))
    assert dict(counts)=={'typed':len(typed),'node_to_property':len(nrefs),'property_to_node':len(prefs)},(counts,len(typed),len(nrefs),len(prefs))
    assert isomorphic(expected,actual)
    out.write_text(rendered)
    patch=''.join(difflib.unified_diff(sections,rewritten,fromfile='a/Ontology/EPCIS-SHACL.ttl',tofile='b/Ontology/EPCIS-SHACL.ttl',n=0))
    return dict(counts),patch
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--patch',type=Path);a=p.parse_args();c,d=prepare(a.input,a.output)
 if a.patch:a.patch.write_text(d)
 print(json.dumps(c,sort_keys=True))
