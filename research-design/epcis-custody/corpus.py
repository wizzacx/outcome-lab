import argparse,collections,concurrent.futures,hashlib,json,subprocess,tempfile
from pathlib import Path
from rdflib import Graph,Namespace,RDF
from rdflib.compare import isomorphic
from pyshacl import validate
from jsonschema import Draft7Validator,FormatChecker
S=Namespace('http://www.w3.org/ns/shacl#')
def inline(doc,context):
    # Permit only the named GS1 remote context. Inline dictionaries preserved.
    def walk(x):
        if isinstance(x,dict):
            for k,v in list(x.items()):
                if k=='@context':
                    def cv(z):
                        if isinstance(z,str):
                            if z!='https://ref.gs1.org/standards/epcis/epcis-context.jsonld':raise ValueError('unexpected remote context')
                            return context
                        if isinstance(z,list):return [cv(q) for q in z]
                        return z
                    x[k]=cv(v)
                else:walk(v)
        elif isinstance(x,list):
            for v in x:walk(v)
    walk(doc);return doc
def check(path,context,schema,shapes,jena):
    row={'name':path.name}
    try:
        doc=json.loads(path.read_text());row['schema_valid']=schema.is_valid(doc)
        doc=inline(doc,context)
        with tempfile.TemporaryDirectory() as td:
            b=Path(td);source=b/'data.jsonld';source.write_text(json.dumps(doc));data=b/'data.ttl'
            r=subprocess.run([str(jena/'riot'),'--output=TURTLE',str(source)],capture_output=True,text=True,timeout=30)
            row['jsonld_exit']=r.returncode
            if r.returncode:
                row['error']='Jena JSON-LD conversion failed';return row
            data.write_text(r.stdout);g=Graph().parse(data,format='turtle')
            rd=Graph().parse(data=json.dumps(doc),format='json-ld',publicID='https://example.invalid/document')
            row['rdf_isomorphic']=isomorphic(g,rd);row['rdf_triples']=len(g)
            r=subprocess.run([str(jena/'shacl'),'validate','--shapes',str(shapes),'--data',str(data)],capture_output=True,text=True,timeout=30)
            row['jena_exit']=r.returncode
            if r.returncode in (0,1):
                report=Graph().parse(data=r.stdout,format='turtle');v=list(report.objects(None,S.conforms))
                assert len(v)==1;row['jena_conforms']=bool(v[0].toPython())
                row['jena_violations']=len(list(report.triples((None,RDF.type,S.ValidationResult))))
            else:row['jena_error']='shape/data parse error'
            try:
                c,report,_=validate(g,shacl_graph=str(shapes),inference='none');row['pyshacl_conforms']=bool(c);row['pyshacl_violations']=len(list(report.triples((None,RDF.type,S.ValidationResult))))
            except Exception as e:row['pyshacl_error']=type(e).__name__
    except Exception as e:row['error']=type(e).__name__
    return row
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--resources',type=Path,required=True);p.add_argument('--official-example',type=Path,required=True);p.add_argument('--epcis',type=Path,required=True);p.add_argument('--shapes',type=Path,required=True);p.add_argument('--jena',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 context=json.loads((a.epcis/'epcis-context.jsonld').read_text())['@context'];schema=Draft7Validator(json.loads((a.epcis/'epcis-json-schema.json').read_text()),format_checker=FormatChecker())
 files=sorted((a.resources/'core/src/main/resources/2.0/EPCIS/JSON/Capture/Documents').glob('*.json'))+[a.official_example]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  rows=list(pool.map(lambda f:check(f,context,schema,a.shapes,a.jena),files))
 a.out.write_text(json.dumps(rows,indent=2)+'\n')
 for r in rows:print(r)
