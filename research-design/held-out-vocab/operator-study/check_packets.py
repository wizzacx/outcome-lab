"""Unscored generator/template sanity check: never distribute reference answers."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
def read(p):return json.loads(p.read_text())
def check(root):
    review=root/'reviewer-only'
    manifest=read(review/'pre-exposure-sha256.json')
    assert all(hashlib.sha256((root/p).read_bytes()).hexdigest()==v for p,v in manifest.items())
    checks=0;hold_count=0
    for variant in ('C','D'):
      answer=read(review/f'{variant}-expected.json');ref=read(review/f'{variant}-reference-mappings.json')
      for role in ('buyer','merchant'):
        p=root/variant/role
        assert read(p/'mapping.json')=={} and not any('reference-mappings' in str(f) or 'reviewer-only' in str(f) for f in p.rglob('*'))
        spec=importlib.util.spec_from_file_location('trial_mapping',p/'mapping.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        src=read(p/'round-1/source.json');cw=read(p/'round-1/crosswalk.json')
        for arm in ('compiled','manual'):
          try:mod.normalize(src,cw,arm,role)
          except mod.Hold:hold_count+=1
          else:raise AssertionError('starter already contains mapping')
        # Reviewer-only reference smoke. Does not write the answer into the packet.
        mod.MAPS=ref
        def manual(s,v,r,ver):
          q=ref[f'{v}-{r}-{ver}']
          def direct(pointer):
            out=s
            for k in pointer.split('/')[1:]:out=out[k]
            return out
          return *(direct(q[k]) for k in ('alias','start','end')),q['codec']
        mod.manual=manual
        for stage in (1,2,3):
          source=read(p/f'round-{stage}/source.json');cross=read(p/f'round-{stage}/crosswalk.json')
          expected={'asset':answer['asset'],'start':answer['round_3_start' if stage==3 else 'start_round_1'],'end':answer['round_3_end' if stage==3 else 'end_round_1'],'interval':'[start,end)'}
          for arm in ('manual','compiled'):
            assert mod.normalize(source,cross,arm,role)==expected;checks+=1
        if role=='buyer':
          for arm in ('manual','compiled'):
            try:mod.normalize(src,read(p/'ambiguity-challenge/crosswalk.json'),arm,role)
            except mod.Hold as e:assert str(e)=='ambiguous asset mapping';hold_count+=1
            else:raise AssertionError('ambiguous correspondence accepted')
    print(f'Unscored packet sanity check: {checks} role/stage mapping checks; {hold_count} starter/ambiguity holds; manifest intact. No human integration measured.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('packet',type=Path);check(p.parse_args().packet)
