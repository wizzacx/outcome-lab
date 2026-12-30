import json,platform,sys
from pathlib import Path

def emit(**x):
    print(json.dumps(x),flush=True)

def main(suite):
    if suite!='availability':
        raise ValueError('Wrong suite')
    emit(runtime=dict(python=platform.python_version(),architecture=platform.machine(),os=platform.system(),platform=platform.release()))
    sys.path.insert(0,str(Path.cwd()))
    from vote import vote
    from policy import decide
    for row in json.loads(Path('cases.json').read_bytes()):
        grid={}
        for present in ('ABC','AB','AC','BC','A','B','C','-'):
            grid[present]={}
            for fault,(prior,values) in row['readings'].items():
                reports=[dict(id=w,shipment=row['shipment'],elapsed=t) for w,t in zip('ABC',values,strict=True) if w in present]
                args=prior,row['shipment'],row['limit']*1000,reports
                grid[present][fault]=[vote(*args)[0],*decide(*args)]
        kept=all(grid[p][k][1] for p in ('AB','AC','BC') for k in ('none','A','B','C'))
        late=row['truth']=='LATE'
        emit(case=dict(id=row['id'],name=row['name'],expected=row['truth'],actual='ON_TIME' if kept else 'DEFER',
            ok=kept and not late,unsafe=late and any(v[1] for group in grid.values() for v in group.values()),
            detail=dict(availability=grid,limit=row['limit'],readings=row['readings'])))
    emit(done=True)
