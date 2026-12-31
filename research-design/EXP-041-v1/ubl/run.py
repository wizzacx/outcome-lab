"""Actual UBL 2.5 XSD validation and independent relationship appraisal.
The local profile uses XML document references, not legal/commercial proof.
No claim of Peppol validation; Peppol Ordering is a separate versioned profile.
"""
import argparse,json,hashlib
from pathlib import Path
from lxml import etree as E
B='urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'
A='urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2'
def ns(k):return f'urn:oasis:names:specification:ubl:schema:xsd:{k}-2'
def add(p,n,k,value=None):
    v=E.SubElement(p,f'{{{n}}}{k}');v.text=value;return v
def cb(p,k,v):return add(p,B,k,str(v))
def ca(p,k):return add(p,A,k)
def party(p,role,name):
    r=ca(p,role);a=ca(r,'Party');b=ca(a,'PartyIdentification');cb(b,'ID',name)
def doc(kind,id):
    p=E.Element(f'{{{ns(kind)}}}{kind}',nsmap={None:ns(kind),'cbc':B,'cac':A});cb(p,'ID',id);cb(p,'IssueDate','2026-12-31');return p
def order(id,service):
    p=doc('Order',id);party(p,'BuyerCustomerParty','buyer-example');party(p,'SellerSupplierParty','merchant-example')
    l=ca(ca(p,'OrderLine'),'LineItem');cb(l,'ID','1');it=ca(l,'Item');cb(it,'Name',service);return p
def response(id,ref,code):
    p=doc('OrderResponse',id);cb(p,'OrderResponseCode',code);cb(ca(p,'OrderReference'),'ID',ref)
    party(p,'SellerSupplierParty','merchant-example');party(p,'BuyerCustomerParty','buyer-example');return p
def receipt(id,ref,quantity):
    p=doc('ReceiptAdvice',id);cb(ca(p,'OrderReference'),'ID',ref);party(p,'DeliveryCustomerParty','buyer-example');party(p,'DespatchSupplierParty','merchant-example')
    line=ca(p,'ReceiptLine');cb(line,'ID','1');cb(line,'ReceivedQuantity',quantity);return p
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--schema-dir',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    xs={k:E.XMLSchema(E.parse(str(a.schema_dir/f'UBL-{k}-2.5.xsd'))) for k in ('Order','OrderResponse','ReceiptAdvice')}
    rows=[]
    for domain in ('digital-data-normalization','equipment-reservation'):
        oid='ORDER-'+domain;svc=domain
        for tag,ref,code,receipt_ref,qty in [('accepted_no_receipt',oid,'AP',None,None),('wrong_order_reference','OTHER','AP',None,None),('rejected',oid,'RE',None,None),('received_claim',oid,'AP',oid,1),('mismatched_receipt',oid,'AP','OTHER',1),('zero_received',oid,'AP',oid,0)]:
            docs=[('Order',order(oid,svc)),('OrderResponse',response('RESP-'+tag,ref,code))]
            if receipt_ref:docs.append(('ReceiptAdvice',receipt('RCPT-'+tag,receipt_ref,qty)))
            wire=[{'kind':k,'xml':E.tostring(p,encoding='unicode'), 'schema_valid':xs[k].validate(p),'errors':[str(x) for x in xs[k].error_log]} for k,p in docs]
            # A correctly referenced accepted order response is evidence of a response
            # claim, not authority or fulfillment; no signature/witness in this test.
            disposition='accepted-response-claim' if ref==oid and code=='AP' else 'refused-or-unbound'
            observed_receipt='matching-receipt-claim' if receipt_ref==oid and qty==1 else 'missing-or-inadequate'
            rows.append({'domain':domain,'case':tag,'documents':wire,'order_response':disposition,'receipt':observed_receipt,'verified_fulfillment':'not-established'})
    a.output.mkdir();(a.output/'ubl-results.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('schema-valid documents',sum(x['schema_valid'] for r in rows for x in r['documents']),'/',sum(len(r['documents']) for r in rows))
    if not all(x['schema_valid'] for r in rows for x in r['documents']):raise SystemExit(1)
if __name__=='__main__':main()
