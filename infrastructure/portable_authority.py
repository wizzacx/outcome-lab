"""Receiver-side RAR-shaped authority adapter for a new explicit JCS profile.

Sandbox-only access tokens with pinned issuer key; not an OAuth server,
not merchant acceptance, payment authorization or mature identity integration.
"""
import re,base64
import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from canonical_contract import digest,parse
DETAIL_TYPE='https://example.invalid/outcome/commitment/v1'
def check(contract,token,*,authority_public,issuer,resource,subject,action):
    try:
        if not isinstance(token,str) or not 0<len(token)<=8192:return False
        def decode(segment):
            if not re.fullmatch(r'[A-Za-z0-9_-]+',segment):raise ValueError('invalid JWS segment')
            return parse(base64.urlsafe_b64decode(segment+'='*(-len(segment)%4)))
        header,payload,_=token.split('.')
        if decode(header)!={'alg':'EdDSA','typ':'at+jwt'}:return False
        claimed=decode(payload)
        b=jwt.decode(token,Ed25519PublicKey.from_public_bytes(bytes.fromhex(authority_public)),algorithms=['EdDSA'],issuer=issuer,audience=resource,options={'require':['iss','aud','sub','exp','nbf','iat','authorization_details'],'strict_aud':True})
        if b!=claimed or b['sub']!=subject or not all(type(b[k]) is int for k in ('exp','nbf','iat')) or not b['iat']<=b['nbf']<b['exp'] or b['exp']-b['iat']>600:return False
        if contract['version']!='oc-portable-v1' or not re.fullmatch(r'[A-Z]{3}',contract['currency']) or type(contract['price_minor']) is not int or contract['price_minor']<0:return False
        ds=b['authorization_details']
        if type(ds) is not list or len(ds)!=1:return False
        d=ds[0]
        if set(d)!={'type','locations','actions','identifier','terms_sha256','currency','max_minor'}:return False
        if d['type']!=DETAIL_TYPE or d['locations']!=[resource] or d['identifier']!=contract['transaction'] or d['terms_sha256']!=digest(contract) or d['currency']!=contract['currency']:return False
        if type(d['actions']) is not list or len(set(d['actions']))!=len(d['actions']) or not set(d['actions'])<= {'commit','execute'} or action not in d['actions']:return False
        return type(d['max_minor']) is int and 0<=contract['price_minor']<=d['max_minor']
    except (jwt.PyJWTError,ValueError,TypeError,KeyError,AttributeError):return False
