"""Unscored second client implementation check. No independent organization."""
import datetime,json,subprocess,sys,tempfile
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from run import ROOT,OLD,keyfile,info,grant,port,ready,finish,dbrows,witness_and_verify
from sdk_agency import pub
from contract_verifier import digest
def main():
    out=Path(sys.argv[1]);keys=[Ed25519PrivateKey.generate() for _ in range(5)];auth,mer,owner,provider,witness=keys;doc={"records":[{"id":"a","score":9},{"id":"b","score":1}]}
    inner={"version":1,"transaction":"peer-smoke","kind":"eligible-records","input_sha256":digest(doc),"parameters":{"minimum":7}}
    c={"version":"oc-portable-v1","transaction":"peer-smoke","service":"eligible-records","price_minor":200,"currency":"CAD","buyer":"buyer-a","accepted":{"contract":inner,"keys":{"owner":info(owner),"provider":info(provider),"witness":info(witness)},"expiry":(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")}}
    g=grant(c,auth)
    with tempfile.TemporaryDirectory() as t:
        base=Path(t);keyfile(base/"merchant.key",mer);keyfile(base/"provider.key",provider);pport,rport=port(),port()
        cmd=[sys.executable,str(ROOT/"infrastructure"/"portable_lifecycle.py")];rp=subprocess.Popen(cmd+["receiver","--db",str(base/"r.db"),"--port",str(rport),"--authority",pub(auth),"--merchant",pub(mer),"--provider-key",str(base/"provider.key"),"--sign-role",str(OLD/"sign_role.py"),"--role-script",str(OLD/"role.py")],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        mp=None
        try:
            ready(rport,rp);mp=subprocess.Popen(cmd+["provider","--db",str(base/"m.db"),"--port",str(pport),"--authority",pub(auth),"--merchant-key",str(base/"merchant.key"),"--receiver",f"http://127.0.0.1:{rport}/mcp","--wire",str(base/"mcp.jsonl")],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);ready(pport,mp)
            node=json.loads(subprocess.check_output(["node",str(Path(__file__).with_name("client.cjs"))],input=json.dumps({"origin":f"http://127.0.0.1:{pport}","contract":c,"grant":g,"merchant_public":pub(mer),"document":doc}),text=True,timeout=40))
            assessment,evidence=witness_and_verify(c,doc,node["exec"]["result"],"valid",owner,provider,witness)
            assert assessment["enforcement"]=="approve" and len(dbrows(base/"r.db","effects"))==1
            out.write_text(json.dumps({"client":node,"assessment":assessment,"evidence":evidence,"contract":c,"authority_public":pub(auth),"merchant_public":pub(mer)},indent=2)+"\n")
            print("Independent Node JSON-RPC client smoke: one committed, recorded, independently assessed digital effect")
        finally:
            if mp:finish(mp)
            finish(rp)
if __name__=="__main__":main()
