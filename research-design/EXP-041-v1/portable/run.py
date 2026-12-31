import argparse,copy,itertools,json,re,sys,time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
import jwt
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'infrastructure'))
from portable_authority import check,DETAIL_TYPE
from canonical_contract import digest
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 issuer='https://authority.example.invalid';rs='https://merchant.example.invalid';subject='buyer-a';key=Ed25519PrivateKey.generate();wrong=Ed25519PrivateKey.generate()
 pub=key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
 # Exhaustive 2-level fault factors, not population sample: 128 per service.
 factors=['wrong_signer','wrong_actor','wrong_action','over_budget','wrong_digest','expired','wrong_audience']
 rows=[]
 for service in ('digital-data-normalization','equipment-reservation'):
  contract={'version':'oc-portable-v1','transaction':'tx-'+service,'service':service,'price_minor':200,'currency':'CAD'}
  for bits in itertools.product([False,True],repeat=len(factors)):
   f=dict(zip(factors,bits));now=int(time.time())
   d={'type':DETAIL_TYPE,'locations':[rs],'actions':['commit'] if f['wrong_action'] else ['execute'],'identifier':contract['transaction'],'terms_sha256':'0'*64 if f['wrong_digest'] else digest(contract),'currency':'CAD','max_minor':199 if f['over_budget'] else 200}
   b={'iss':issuer,'aud':'https://other.example.invalid' if f['wrong_audience'] else rs,'sub':'buyer-b' if f['wrong_actor'] else subject,'iat':now-100 if f['expired'] else now,'nbf':now-100 if f['expired'] else now,'exp':now-1 if f['expired'] else now+300,'authorization_details':[d]}
   token=jwt.encode(b,wrong if f['wrong_signer'] else key,algorithm='EdDSA',headers={'typ':'at+jwt'})
   observed=check(contract,token,authority_public=pub,issuer=issuer,resource=rs,subject=subject,action='execute')
   expected=not any(bits)
   rows.append({'domain':service,'factors':f,'contract':contract,'token':token,'expected':expected,'observed':observed})
   assert observed==expected,(service,f,observed)
 # NIST IR 7878 simple coverage: distinct feasible pairwise combinations in frozen binary matrix.
 combos=set()
 for row in rows:
  f={'domain':row['domain'],**row['factors']}
  for x,y in itertools.combinations(f,2):combos.add((x,y,f[x],f[y]))
 feasible=4*len(list(itertools.combinations(['domain',*factors],2)))
 assert len(combos)==feasible
 a.output.mkdir();(a.output/'portable-results.json').write_text(json.dumps({'rows':rows,'pairwise_covered':len(combos),'pairwise_feasible':feasible,'authority_public':pub,'wrong_public':wrong.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex(),'profile':DETAIL_TYPE},indent=2)+'\n')
 print(len(rows),'actual signed-token cases;',sum(x['observed'] for x in rows),'approved;',len(combos),'/',feasible,'pairwise factor combinations covered')
if __name__=='__main__':main()
