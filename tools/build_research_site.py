"""Sync the checked snapshot; install the deterministic, static Vite build into site/."""
import argparse,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sync(root=ROOT):
    src=root/"site/research-snapshot.json";target=root/"web/public/research-snapshot.json"
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,target)
def stage(root=ROOT,check=False):
    dist=root/"web/dist";site=root/"site";asset=dist/"ui-assets"
    assert (dist/"research-snapshot.json").read_bytes()==(site/"research-snapshot.json").read_bytes(),"Build contains stale evidence snapshot"
    assert asset.is_dir() and not asset.is_symlink()
    files={p.relative_to(asset):p for p in asset.rglob("*") if p.is_file()}
    assert files and all(not p.is_symlink() and p.suffix in (".js",".css",".svg",".png",".webp",".woff2",".woff",".ico") for p in files.values())
    index=dist/"index.html";html=index.read_text();assert 'ui-assets/' in html and "<title>" in html
    target=site/"ui-assets"
    if check:
        assert (site/"index.html").read_bytes()==(site/"archive.html").read_bytes()==index.read_bytes()
        assert {p.relative_to(target) for p in target.rglob("*") if p.is_file()}==set(files)
        assert all((target/name).read_bytes()==p.read_bytes() for name,p in files.items())
    else:
        assert not target.is_symlink()
        if target.exists():shutil.rmtree(target)
        shutil.copytree(asset,target)
        for name in ("index.html","archive.html"):shutil.copyfile(index,site/name)
    print("Research portal: static build, authoritative data and archive route verified.")
if __name__=="__main__":
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--sync",action="store_true");g.add_argument("--stage",action="store_true");g.add_argument("--check",action="store_true")
    a=p.parse_args()
    if a.sync:sync()
    else:stage(check=a.check)
