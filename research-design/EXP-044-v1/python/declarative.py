"""Generic data-only mapping; clients cannot authorize their own map."""
import json
from pathlib import Path
from validation import Invalid


ROOT = Path(__file__).resolve().parent
APPROVED = {
    version: json.loads((ROOT / f"profile_{version}.json").read_text())
    for version in ("v1", "v2")
}


def translate(version, record, submitted):
    if version not in APPROVED or submitted != APPROVED[version]:
        raise Invalid("unapproved profile")
    mapping = APPROVED[version]["fields"]
    if not isinstance(record, dict) or record.keys() != set(mapping.values()):
        raise Invalid("record fields")
    if record[mapping["action"]] != APPROVED[version]["action_value"]:
        raise Invalid("unknown action")
    terms = {key: record[value] for key, value in mapping.items()}
    terms["action"] = "reserve"
    return terms
