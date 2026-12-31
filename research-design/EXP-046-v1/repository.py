"""Actual TUF metadata API and loopback HTTP fixture, not a custom verifier."""
import contextlib,functools,http.server,json,threading
from datetime import datetime,timedelta,timezone
from pathlib import Path
from securesystemslib.signer import CryptoSigner
from tuf.api.metadata import Metadata,Root,Targets,Snapshot,Timestamp,MetaFile,TargetFile
from tuf.api.serialization.json import JSONSerializer
from tuf.ngclient import Updater
TARGET="reservation-policy.json"
SER=JSONSerializer(compact=True)
class Repo:
    def __init__(self,root):
        self.root=Path(root);(self.root/"metadata").mkdir(parents=True);(self.root/"targets").mkdir()
        self.keys={r:[CryptoSigner.generate_ed25519() for _ in range(2 if r=="targets" else 1)] for r in ("root","targets","snapshot","timestamp")}
        self.expiry=datetime.now(timezone.utc)+timedelta(days=1)
        md=Metadata(Root(version=1,expires=self.expiry,consistent_snapshot=False))
        for role,signers in self.keys.items():
            for signer in signers:md.signed.add_key(signer.public_key,role)
        md.signed.roles["targets"].threshold=2
        self.bootstrap=self.sign(md,"root");(self.root/"metadata"/"1.root.json").write_bytes(self.bootstrap)
    def sign(self,m,role,one=False):
        for signer in self.keys[role][:1 if one else None]:m.sign(signer,append=True)
        return m.to_bytes(SER)
    def make(self,version,policy,mode="valid"):
        content=json.dumps(policy,separators=(",",":"),sort_keys=True).encode()
        metadata=Metadata(Targets(version=version,expires=self.expiry,targets={} if mode=="missing" else {TARGET:TargetFile.from_data(TARGET,content,["sha256"])}))
        tgt=self.sign(metadata,"targets",mode=="single")
        snap=self.sign(Metadata(Snapshot(version=version,expires=self.expiry,meta={"targets.json":MetaFile.from_data(version,tgt,["sha256"])})),"snapshot")
        ts=self.sign(Metadata(Timestamp(version=version,expires=datetime.now(timezone.utc)-timedelta(seconds=10) if mode=="expired" else self.expiry,snapshot_meta=MetaFile.from_data(version,snap,["sha256"]))),"timestamp")
        return {"metadata/1.root.json":self.bootstrap.decode(),"metadata/targets.json":tgt.decode(),"metadata/snapshot.json":snap.decode(),"metadata/timestamp.json":ts.decode(),"targets/"+TARGET:(content+b" " if mode=="tampered" else content).decode()}
    def publish(self,files):
        for name,body in files.items():(self.root/name).write_text(body)
@contextlib.contextmanager
def server(root):
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    s=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(root)));t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
    try:yield "http://127.0.0.1:"+str(s.server_port)
    finally:s.shutdown();s.server_close();t.join()
def direct(url,cache,bootstrap):
    cache.mkdir(parents=True,exist_ok=True)
    u=Updater(str(cache),url+"/metadata/",str(cache),url+"/targets/",bootstrap=bootstrap)
    u.refresh();target=u.get_targetinfo(TARGET)
    if target is None:raise LookupError("target absent")
    return Path(u.download_target(target,str(cache/"explicit-download.json"))).read_bytes()
