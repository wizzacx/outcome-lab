"""Source-grounded representability audit; not an AEP full validator."""
import argparse,collections,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument("upstream",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    plan=json.loads((HERE/"fit-plan.json").read_text())
    path=ROOT/"experiments/EXP-043-v1/semantic-reservation-trace.json"
    trace=json.loads(path.read_text());b=json.loads((a.upstream/"vectors/v1.0.3/b-chain.json").read_text())
    bytype={x["artifact_type"]:x["hash_input"]["payload"] for x in b["artifacts"]}
    fields=plan["required_field_subset"]
    subset=[f"{t}.{f}" for t,fs in fields.items() for f in fs]
    control={f"{t}.{f}":f in bytype[t] and bytype[t][f] is not None for t,fs in fields.items() for f in fs}
    rows=[]; false_pickup=[]; missing_observation=[]; tampered=[]
    for group in trace["groups"]:
        local={r["tx"]:r for r in group["rows"]}
        race={r["contract"]["transaction"]:r["contract"] for pair in group["race_pairs"] for r in pair["requests"]}
        for db in group["scheduler_rows"]:
            tx=db[0]
            if tx.startswith("seed-"):continue
            # All records are bounded equipment reservation, never a shipping service.
            if tx in race: assert race[tx]["service"]=="equipment-reservation"
            else:
                r=local[tx];assert r["assessment"]["pickup"]=="not-established"
                assert "equipment" in json.dumps(r["buyer"]).lower()
                if r["mode"]=="false-pickup":false_pickup.append(r["assessment"]["enforcement"])
                if r["mode"]=="missing-observation":missing_observation.append(r["assessment"]["enforcement"])
                if r["mode"]=="tampered-observation":tampered.append(r["assessment"]["enforcement"])
            # The actual database row contains reservation id/resource, hashes, interval, active marker.
            # None is a shipping address, carrier, tracking number or shipping address equality fact.
            rows.append({"arm":group["style"],"transaction":tx,"resource":db[1],"start":db[5],"end":db[6],"active":db[7],
                         "shipment_fields_with_truthful_values":[],"missing_shipment_fields":subset,"handover":"not-established"})
    summary={"source_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"parcel_control_subset_present":sum(control.values()),"parcel_control_subset_total":len(control),
             "durable_nonseed_rows":len(rows),"per_arm":dict(collections.Counter(r["arm"] for r in rows)),
             "truthful_required_shipment_subset_complete":sum(not r["missing_shipment_fields"] for r in rows),
             "missing_by_field":dict(collections.Counter(f for r in rows for f in r["missing_shipment_fields"])),
             "false_pickup_attempts":len(false_pickup),"false_pickup_blocked":false_pickup.count("block"),
             "missing_observation_attempts":len(missing_observation),"missing_observation_dispositions":dict(collections.Counter(missing_observation)),
             "tampered_observation_attempts":len(tampered),"tampered_observation_dispositions":dict(collections.Counter(tampered)),
             "verified_pickup":sum(r["handover"]=="verified" for r in rows)}
    a.output.mkdir(exist_ok=True,parents=True)
    for name,v in [("fit-raw.json",{"positive_control":control,"rows":rows}),("fit-metrics.json",summary)]:
        (a.output/name).write_text(json.dumps(v,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
