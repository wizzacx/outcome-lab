"""Reviewer-only generation; keep seed and answer files private until trial ends."""
import argparse,datetime as dt,hashlib,json,random,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
UTC=dt.timezone.utc
def put(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def text(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(v)
def spec(rng,role,variant):
    # Equal depth/field count in each variant. Names and aliases change per seed.
    suffix=lambda:format(rng.getrandbits(32),'08x')
    codec='offset' if (variant=='C')==(role=='buyer') else 'epoch'
    return {'alias1':'asset_'+suffix(),'alias2':'asset_'+suffix(),'catalog':'catalog_'+suffix(),'window':'window_'+suffix(),'from':'start_'+suffix(),'to':'end_'+suffix(),'codec':codec,'alias':'local-'+suffix()}
def doc(s,variant,role,ver):
    return f"""# Synthetic {role} catalog {variant}, schema {ver}

The field `{s['catalog']}.{s['alias1' if ver==1 else 'alias2']}` is this role's local asset identifier. Use the shared correspondence table to negotiate one common asset. Do not guess ambiguous or absent correspondences.

The window fields are `{s['window']}.{s['from']}` (inclusive start) and `{s['window']}.{s['to']}` (exclusive end). They are {'RFC 3339 instants with explicit UTC offsets' if s['codec']=='offset' else 'integer Unix epoch seconds in UTC'}. Compare absolute UTC instants, not displayed local clock values. The service requests a **digital reservation record**, not physical transfer or payment.

Input schema/version are explicit. Reject an unsupported version or missing mapping before signing. Agree exact asset and window before accepting.
"""
def source(s,variant,role,stage):
    ver=1 if stage==1 else 2;day=3 if variant=='C' else 4
    a=dt.datetime(2030,7,day,13,30,tzinfo=UTC)+dt.timedelta(hours=2 if stage==3 else 0)
    b=a+dt.timedelta(minutes=90)
    if s['codec']=='offset':
        tz=dt.timezone(dt.timedelta(hours=-7 if variant=='C' else 9,minutes=0 if variant=='C' else 30));a,b=[x.astimezone(tz).isoformat() for x in (a,b)]
    else:a,b=[int(x.timestamp()) for x in (a,b)]
    return {'variant':variant,'role':role,'schema_version':ver,s['catalog']:{s['alias1' if ver==1 else 'alias2']:s['alias']},s['window']:{s['from']:a,s['to']:b}}
def generate(root,seed):
    root.mkdir(mode=0o700);rng=random.Random(seed);review=root/'reviewer-only';review.mkdir(mode=0o700)
    put(review/'seed.json',{'seed':seed,'note':'Do not distribute until trial ends; generate new seed per study.'})
    for variant in ('C','D'):
      specs={r:spec(rng,r,variant) for r in ('buyer','merchant')}
      asset=f'urn:oc:asset:trial-{variant.lower()}-{rng.getrandbits(32):08x}'
      cw={'version':1,'entries':[{'variant':variant,'role':r,'alias':s['alias'],'asset':asset} for r,s in specs.items()]}
      amb={'version':2,'entries':cw['entries']+[{'variant':variant,'role':'buyer','alias':specs['buyer']['alias'],'asset':asset+'-other'}]}
      resolved={'version':3,'entries':cw['entries']}
      variantmap={}
      for role,s in specs.items():
        packet=root/variant/role;packet.mkdir(parents=True)
        # Starter fields only. The counterpart's schema and reviewer answers are absent.
        shutil.copyfile(HERE/'starter_mapping.py',packet/'mapping.py')
        put(packet/'mapping.json',{})
        for stage in (1,2,3):
            directory=packet/f'round-{stage}';put(directory/'source.json',source(s,variant,role,stage));put(directory/'crosswalk.json',cw if stage==1 else resolved);text(directory/'schema.md',doc(s,variant,role,1 if stage==1 else 2))
        put(packet/'ambiguity-challenge'/'crosswalk.json',amb)
        text(packet/'ambiguity-challenge'/'instructions.md',"Same source as round 1. A buyer alias now has two distinct matches. Do not sign a new agreement until the correspondence is clarified. Record negotiation and waiting separately. The reviewer will release the agreed resolution only after the hold is recorded.\n")
        for ver in (1,2):
            variantmap[f'{variant}-{role}-{ver}']={'alias':f"/{s['catalog']}/{s['alias1' if ver==1 else 'alias2']}",'start':f"/{s['window']}/{s['from']}",'end':f"/{s['window']}/{s['to']}",'codec':s['codec']}
        # Pseudonymous study log; no identity, secrets or real data.
        shutil.copyfile(HERE/'record-template.json',packet/'record.json')
      put(review/f'{variant}-reference-mappings.json',variantmap)
      put(review/f'{variant}-resolved-correspondence.json',resolved)
      put(review/f'{variant}-expected.json',{'asset':asset,'start_round_1':f"2030-07-0{3 if variant=='C' else 4}T13:30:00Z",'end_round_1':f"2030-07-0{3 if variant=='C' else 4}T15:00:00Z",'round_2_same_terms':True,'round_3_start':f"2030-07-0{3 if variant=='C' else 4}T15:30:00Z",'round_3_end':f"2030-07-0{3 if variant=='C' else 4}T17:00:00Z",'ambiguous':'held','signed_wrong_window':'invalid','provider_only':'unknown','missing_delivery':'not-observed'})
    groups={k:hashlib.sha256(k.encode()+str(seed).encode()).hexdigest() for k in ('arm-order','variant-order')}
    arm='manual' if int(groups['arm-order'],16)%2==0 else 'compiled';variant='C' if int(groups['variant-order'],16)%2==0 else 'D'
    put(review/'assignment.json',{'pair_1':[{'variant':variant,'arm':arm},{'variant':'D' if variant=='C' else 'C','arm':'compiled' if arm=='manual' else 'manual'}],'next_pair':'reverse arm order and use new task seed; treat pairs descriptively at small n'})
    digest={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file()}
    put(review/'pre-exposure-sha256.json',digest)
    print('Prepared role-separated packets and reviewer-only answers; no participant contacted.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--seed',type=int,required=True);a=p.parse_args();generate(a.out,a.seed)
