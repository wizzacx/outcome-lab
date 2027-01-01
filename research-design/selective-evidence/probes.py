"""Unscored upstream/property and privacy probes, all synthetic."""
import argparse,json,secrets,time
from pathlib import Path
from run import *
def main(out):
    now=int(time.time());issuer,holder=key(),key();aud='urn:reviewer:a';nonce=secrets.token_hex(16)
    c={'kind':'reservation','terms':DOMAINS['reservation']};facts=source(c,'valid');meta={'iss':ISS,'iat':now,'nbf':now-1,'exp':now+300,'kind':c['kind'],'contract_sha256':sha(canonical(c))}
    issue=SDJWTIssuer({**meta,**{SDObj(k):v for k,v in facts.items()}},issuer,holder,extra_header_parameters={'typ':STYP})
    def present(names,a=aud,n=nonce):
        h=SDJWTHolder(issue.sd_jwt_issuance);h.create_presentation({k:True for k in names},n,a,holder);return h.sd_jwt_presentation
    def bare(t,a=aud,n=nonce):
        try:return {'accepted':True,'claims':SDJWTVerifier(t,lambda iss,h:issuer,a,n).get_verified_payload()}
        except (ValueError,KeyError,TypeError) as e:return {'accepted':False,'error':type(e).__name__}
        except Exception as e:
            from jwcrypto.common import JWException
            if isinstance(e,JWException):return {'accepted':False,'error':type(e).__name__}
            raise
    required=set(c['terms']);pa=present(required);pb=present({'bin_code'},'urn:reviewer:b','other-'+nonce)
    ctx={'now':now,'aud':aud,'nonce':nonce}
    a=bare(pa);b=bare(pb,'urn:reviewer:b','other-'+nonce)
    assert a['accepted'] and b['accepted'] and 'bin_code' not in a['claims'] and b['claims']['bin_code']=='0427'
    # Same issuer JWS retained, even when audience and disclosures change.
    assert pa.split('~')[0]==pb.split('~')[0]
    # Compare pre-issued full JWT vs two distinct issuer projections. No claim
    # that pre-issued projections cannot support known future audiences.
    proj1=signed({**meta,'cnf':{'jwk':pub(holder)},**{k:facts[k] for k in required}},issuer,TYP)
    proj2=signed({**meta,'cnf':{'jwk':pub(holder)},'bin_code':facts['bin_code']},issuer,TYP)
    assert proj1!=proj2
    # Construct one unrelated valid JSON disclosure with holder re-binding; the
    # strict flat application profile checks membership explicitly.
    unrelated=b64(canonical([b64(secrets.token_bytes(16)),'unmatched','synthetic']))
    pref=pa.rsplit('~',1)[0]+'~'+unrelated+'~';unmatched=pref+kb(pref,holder,aud,nonce,now)
    bare_unmatched=bare(unmatched);strict_unmatched=strict('sd',unmatched,issuer,holder,c,ctx,set())[0]
    expired=make('sd',c,facts,'expired-issuer',issuer,holder,key(),now,aud,nonce)
    bare_expired=bare(expired);strict_expired=strict('sd',expired,issuer,holder,c,ctx,set())[0]
    used=set();strict_first=strict('sd',pa,issuer,holder,c,ctx,used)[0];strict_repeat=strict('sd',pa,issuer,holder,c,ctx,used)[0]
    bare_repeat=[bare(pa)['accepted'],bare(pa)['accepted']]
    no_kb=pa.rsplit('~',1)[0]+'~'
    # Offline dictionary search of synthetic four-digit claim. The salted
    # disclosure is not received by verifier A. A single known guessed salt is
    # a bounded negative control, not a proof against all attacks.
    target=sha(b'0427');matches=[f'{i:04d}' for i in range(10000) if sha(f'{i:04d}'.encode())==target]
    hidden=next(x for x in issue.ii_disclosures if loads(dec(x.b64))[1]=='bin_code')
    htarget=digest(hidden.b64.encode());guessed=b64(bytes(16))
    candidates=[f'{i:04d}' for i in range(10000) if digest(b64(json.dumps([guessed,'bin_code',f'{i:04d}']).encode()).encode())==htarget]
    r={'one_issuance_two_presentations':{'issuer_jws_equal':True,'audiences_distinct':True,'a_business_claims':sorted(set(a['claims'])-META),'b_business_claims':sorted(set(b['claims'])-META),'issuer_jws_sha256':sha(pa.split('~')[0].encode()),'projected_distinct_issuer_signatures':proj1!=proj2},'unmatched_disclosure':{'bare_upstream_accepts':bare_unmatched['accepted'],'strict':strict_unmatched},'expired_issuer':{'bare_upstream_accepts':bare_expired['accepted'],'strict':strict_expired},'same_nonce_replay':{'bare_upstream_accepts':bare_repeat,'strict':[strict_first,strict_repeat]},'missing_binding':{'bare_without_expected_context_accepts':bare(no_kb,None,None)['accepted'],'strict':strict('sd',no_kb,issuer,holder,c,ctx,set())[0]},'low_entropy':{'guesses':10000,'unsalted_matches':matches,'salted_fixed_guessed_salt_matches':candidates,'salt_length_bytes':len(dec(loads(dec(hidden.b64))[0])),'salted_commitment':htarget,'unsalted_hash':target}}
    wr(out,r);print(json.dumps(r,indent=2,sort_keys=True))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);main(p.parse_args().out)
