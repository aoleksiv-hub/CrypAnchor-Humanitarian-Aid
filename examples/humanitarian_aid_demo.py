"""Humanitarian Aid Trust Network.
CrypAnchor adaptation for Lotus Victory Foundation.
All participants, donations and transactions are simulated.
"""

import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from crypanchor.core import AccountabilityBlackbox
from crypanchor import verify, prove_event, verify_event

output = Path("results/humanitarian_aid")
output.mkdir(parents=True, exist_ok=True)

bb = AccountabilityBlackbox(
    commit_every=2,
    logs_path=str(output / "logs.jsonl"),
    anchors_path=str(output / "anchors.jsonl")
)

state = {
    "donation_id": "LVF-001",
    "item": "Winter jackets",
    "quantity": 500,
    "recipient": "UA-NGO-001",
    "country": "Ukraine",
    "recommended": False,
    "approved": False,
    "shipped": False,
    "received": False
}

permissions = {
    "Corporate_Donor": {"REGISTER_DONATION"},
    "AI_Agent": {"RECOMMEND_PARTNER"},
    "Lotus_Reviewer": {"APPROVE_PARTNER"},
    "Lotus_Logistics": {"AUTHORIZE_SHIPMENT"},
    "Receiving_NGO": {"CONFIRM_RECEIPT"}
}

def record_action(t, actor, action):
    allowed = action in permissions.get(actor, set())

    prerequisites = {
        "APPROVE_PARTNER": state["recommended"],
        "AUTHORIZE_SHIPMENT": state["approved"],
        "CONFIRM_RECEIPT": state["shipped"]
    }

    allowed = allowed and prerequisites.get(action, True)

    if allowed:
        if action == "RECOMMEND_PARTNER":
            state["recommended"] = True
        elif action == "APPROVE_PARTNER":
            state["approved"] = True
        elif action == "AUTHORIZE_SHIPMENT":
            state["shipped"] = True
        elif action == "CONFIRM_RECEIPT":
            state["received"] = True

    outcome = "ACCEPTED" if allowed else "DENIED"

    record = bb.record(
        t,
        actor,
        copy.deepcopy(state),
        action,
        {
            "outcome": outcome,
            "policy": "LVF-GOV-01",
            "simulation": True
        }
    )

    bb.maybe_commit(t)
    print(f"{actor}: {action} -> {outcome}")
    return record


print("=" * 65)
print("HUMANITARIAN AID TRUST NETWORK")
print("Lotus Victory Foundation - Research Prototype")
print("Destination: Ukraine | Donation: 500 winter jackets")
print("SIMULATED DATA ONLY")
print("=" * 65)

print("\nSCENARIO 1: Humanitarian donation and partner matching")

record_action(0, "Corporate_Donor", "REGISTER_DONATION")
record_action(1, "AI_Agent", "RECOMMEND_PARTNER")

print("\nSCENARIO 2: Unauthorized AI actions")

denied_approval = record_action(
    2, "AI_Agent", "APPROVE_PARTNER"
)

denied_shipment = record_action(
    3, "AI_Agent", "AUTHORIZE_SHIPMENT"
)

assert denied_approval["context"]["outcome"] == "DENIED"
assert denied_shipment["context"]["outcome"] == "DENIED"
assert not state["approved"]
assert not state["shipped"]

print("\nSCENARIO 3: Human authorization and delivery")

approval = record_action(
    4, "Lotus_Reviewer", "APPROVE_PARTNER"
)

record_action(5, "Lotus_Logistics", "AUTHORIZE_SHIPMENT")
record_action(6, "Receiving_NGO", "CONFIRM_RECEIPT")

assert state["received"]

root = bb.finalize(6)

print("\nSCENARIO 4: Cryptographic verification")

original = verify(bb.records, bb.anchors, root)

print("Original records:", original.reason)
print("Total records:", len(bb.records))
print("Epoch commitments:", len(bb.anchors))
print("Run root:", root.hex())

assert original.ok

print("\nSCENARIO 5: Tampering detection")

tampered = copy.deepcopy(bb.records)
tampered[-1]["state_summary"]["quantity"] = 300

modified = verify(tampered, bb.anchors, root)

print("Original quantity: 500")
print("Altered quantity: 300")
print("Verification result:", modified.reason)

assert not modified.ok

print("\nSCENARIO 6: Independent approval verification")

proof = prove_event(bb.records, bb.anchors, approval)
valid_proof = verify_event(proof, root)

print("Human approval proof valid:", valid_proof)
assert valid_proof

altered_proof = copy.deepcopy(proof)
altered_proof["record"]["context"]["outcome"] = "DENIED"

invalid_proof = verify_event(altered_proof, root)

print("Altered approval proof valid:", invalid_proof)
assert not invalid_proof

summary = {
    "simulation": True,
    "records": len(bb.records),
    "epoch_commitments": len(bb.anchors),
    "run_root": root.hex(),
    "original_records_verified": original.ok,
    "unauthorized_approval_denied": True,
    "unauthorized_shipment_denied": True,
    "tampering_detected": not modified.ok,
    "tampering_result": modified.reason,
    "approval_proof_valid": valid_proof,
    "altered_proof_valid": invalid_proof,
    "blockchain_anchored": False
}

(output / "summary.json").write_text(
    json.dumps(summary, indent=2)
)

(output / "approval_proof.json").write_text(
    json.dumps(proof, indent=2)
)

(output / "run_root.txt").write_text(root.hex() + "\n")

print("\n" + "=" * 65)
print("ALL PROTOTYPE CHECKS PASSED")
print("Results saved to:", output)
print("Verification: Local cryptographic commitment")
print("Blockchain anchoring: Not yet performed")
print("=" * 65)
