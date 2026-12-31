"""New typed profile only. Never rehash a previously accepted v0.2 contract."""
import json,hashlib
import rfc8785
def parse(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError("duplicate member")
            out[k]=v
        return out
    def invalid(_):raise ValueError("non-finite JSON")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)
def canonical(value):return rfc8785.dumps(value)
def digest(value):return hashlib.sha256(canonical(value)).hexdigest()
