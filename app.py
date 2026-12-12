import copy
import json
import streamlit as st
from partner_matching import match_partners

from crypanchor.core import AccountabilityBlackbox
from crypanchor import verify, prove_event, verify_event

st.set_page_config(
    page_title="Humanitarian Aid Trust Network",
    page_icon="🌍",
    layout="wide"
)

st.markdown("""
<style>
.stApp {background-color: #f4f7fa; color: #142c43;}
[data-testid="stHeader"] {background-color: #f4f7fa;}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #dce5ec;
    padding: 20px;
    border-radius: 12px;
}
.stButton button {
    border-radius: 8px;
    min-height: 42px;
}
.hero {
    background: #142c43;
    color: white;
    padding: 35px;
    border-radius: 14px;
    margin-bottom: 25px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <small>RESEARCH PROTOTYPE | BAN 671</small>
    <h1>Humanitarian Aid Trust Network</h1>
    <p>AI Governance · Supply Chain Transparency · Cryptographic Accountability</p>
    <p>Lotus Victory Foundation Case Study</p>
    <small>Angelina Oleksiv | Quinnipiac University</small>
</div>
""", unsafe_allow_html=True)

st.info(
    "Research simulation only. All donations, nonprofit partners "
    "and participant identities are fictional."
)

workflow = [
    ("Corporate_Donor", "REGISTER_DONATION", "Register donation"),
    ("AI_Agent", "RECOMMEND_PARTNER", "Recommend nonprofit"),
    ("Lotus_Reviewer", "APPROVE_PARTNER", "Approve nonprofit"),
    ("Lotus_Logistics", "AUTHORIZE_SHIPMENT", "Authorize shipment"),
    ("Receiving_NGO", "CONFIRM_RECEIPT", "Confirm receipt")
]

permissions = {
    actor: {action}
    for actor, action, label in workflow
}

if "bb" not in st.session_state:
    st.session_state.bb = AccountabilityBlackbox(commit_every=2)
    st.session_state.stage = 0
    st.session_state.denied = 0
    st.session_state.root = None
    st.session_state.last_result = ""
    st.session_state.donation = None

def execute(actor, action):
    s = st.session_state

    if s.root is not None:
        return

    expected = workflow[s.stage][:2] if s.stage < 5 else None

    allowed = (
        action in permissions.get(actor, set())
        and (actor, action) == expected
    )

    if allowed:
        s.stage += 1
    else:
        s.denied += 1

    t = len(s.bb.records)

    s.bb.record(
        t,
        actor,
        {
            **s.donation,
            "workflow_stage": s.stage
        },
        action,
        {
            "outcome": "ACCEPTED" if allowed else "DENIED",
            "policy": "LVF-GOV-01",
            "simulation": True
        }
    )

    s.bb.maybe_commit(t)

    s.last_result = (
        f"{actor}: {action} — "
        + ("ACCEPTED" if allowed else "DENIED")
    )

with st.sidebar:
    st.header("Research configuration")

    item = st.selectbox(
        "Donation type",
        ["Winter jackets", "Blankets", "Clothing", "Hygiene kits"],
        disabled=st.session_state.donation is not None
    )

    quantity = st.number_input(
        "Donation quantity",
        min_value=1,
        max_value=100000,
        value=500,
        disabled=st.session_state.donation is not None
    )

    country = st.selectbox(
        "Destination",
        ["Ukraine", "Poland", "Romania", "Kenya"],
        disabled=st.session_state.donation is not None
    )

    st.divider()
    st.caption("Powered by CrypAnchor")

    st.link_button(
        "View GitHub repository",
        "https://github.com/aoleksiv-hub/CrypAnchor-Humanitarian-Aid"
    )

    if st.button("Reset simulation"):
        st.session_state.clear()
        st.rerun()

s = st.session_state

a, b, c, d = st.columns(4)

a.metric("Donation units", s.donation["quantity"] if s.donation else 0)
b.metric("Workflow progress", f"{s.stage}/5")
c.metric("Decision records", len(s.bb.records))
d.metric("Unauthorized actions denied", s.denied)

st.progress(s.stage / 5)

tab1, tab2, tab3, tab4 = st.tabs([
    "Donation workflow",
    "AI governance",
    "Cryptographic audit",
    "Decision history"
])

with tab1:
    st.header("Humanitarian donation workflow")

    st.write(
        "Follow a simulated donation from corporate registration "
        "to nonprofit receipt confirmation."
    )

    st.subheader("Nonprofit partner matching")

    candidates = match_partners(item, int(quantity), country)
    eligible = [p for p in candidates if p["eligible"]]
    recommended = eligible[0] if eligible else None

    st.caption(
        "Rule-based screening using fictional nonprofit data. "
        "Human approval is required."
    )

    for partner in candidates:
        with st.container(border=True):
            st.markdown(f"**{partner['name']}**")

            col1, col2, col3 = st.columns(3)
            col1.metric("Requested units", partner["demand"])
            col2.metric("Storage capacity", partner["capacity"])
            col3.metric("Screening score", f"{partner['score']:.0f}/100")

            st.caption(
                "Requested items: " + ", ".join(partner["needs"])
            )

            if partner["eligible"]:
                if recommended and partner["id"] == recommended["id"]:
                    st.success("Recommended — human approval required")
                else:
                    st.success("Eligible alternative")
            else:
                st.error(partner["reason"])

    if recommended is None:
        st.warning(
            "No eligible nonprofit found. "
            "The donation remains unallocated."
        )
    else:
        st.info(
            f"Recommended recipient: {recommended['name']}"
        )

    st.divider()
    st.subheader("Donation approval and shipment")

    for i, (actor, action, label) in enumerate(workflow):
        left, right = st.columns([3, 1])

        with left:
            status = "Completed" if s.stage > i else "Pending"
            st.markdown(f"**{i+1}. {label}**")
            st.caption(f"{actor.replace('_', ' ')} | {status}")

        with right:
            if st.button(
                label,
                key=f"step_{i}",
                disabled=(
                    s.stage != i
                    or s.root is not None
                    or (i == 1 and recommended is None)
                )
            ):
                if i == 0:
                    s.donation = {
                        "donation_id": "LVF-001",
                        "item": item,
                        "quantity": int(quantity),
                        "country": country,
                        "recipient": None
                    }

                if i == 1:
                    s.donation["recipient"] = recommended["id"]
                    s.donation["recipient_name"] = recommended["name"]
                    s.donation["screening_score"] = recommended["score"]

                execute(actor, action)
                st.rerun()

        st.divider()

    if s.stage == 5:
        st.success("Simulated humanitarian workflow completed.")

with tab2:
    st.header("AI agent governance")

    st.write(
        "The AI agent may recommend nonprofit partners but cannot "
        "independently approve partners or authorize shipments."
    )

    st.table([
        {"Action": "Recommend nonprofit", "Permission": "Allowed"},
        {"Action": "Approve nonprofit", "Permission": "Denied"},
        {"Action": "Authorize shipment", "Permission": "Denied"}
    ])

    disabled = s.donation is None or s.root is not None

    if st.button("AI attempts to approve partner", disabled=disabled):
        execute("AI_Agent", "APPROVE_PARTNER")
        st.rerun()

    if st.button("AI attempts to authorize shipment", disabled=disabled):
        execute("AI_Agent", "AUTHORIZE_SHIPMENT")
        st.rerun()

    if s.last_result:
        if "DENIED" in s.last_result:
            st.error(s.last_result)
        else:
            st.success(s.last_result)

with tab3:
    st.header("Cryptographic verification laboratory")

    st.write(
        "Use CrypAnchor to commit decision records and test "
        "whether subsequent modifications can be detected."
    )

    if s.root is None:
        if st.button(
            "Finalize cryptographic commitment",
            disabled=s.stage != 5
        ):
            s.root = s.bb.finalize(len(s.bb.records) - 1)
            st.rerun()

    if s.root is not None:
        st.success("Local cryptographic commitment created.")

        st.caption("SHA-256 run root")
        st.code(s.root.hex())

        st.metric("Epoch commitments", len(s.bb.anchors))

        tamper = st.checkbox("Simulate record manipulation")

        records = copy.deepcopy(s.bb.records)

        original_quantity = s.donation["quantity"]

        altered_quantity = st.number_input(
            "Disclosed donation quantity",
            min_value=0,
            value=max(0, original_quantity - 200),
            disabled=not tamper
        )

        if tamper:
            receipt = next(
                r for r in records
                if r["intent"] == "CONFIRM_RECEIPT"
                and r["context"]["outcome"] == "ACCEPTED"
            )
            receipt["state_summary"]["quantity"] = int(altered_quantity)

        x, y = st.columns(2)
        x.metric("Original quantity", original_quantity)
        y.metric(
            "Disclosed quantity",
            altered_quantity if tamper else original_quantity
        )

        if st.button("Verify record integrity"):
            result = verify(records, s.bb.anchors, s.root)

            if result.ok:
                st.success("VERIFIED: Records match the commitment.")
            else:
                st.error(f"TAMPERING DETECTED: {result.reason}")

        st.divider()
        st.subheader("Individual human approval proof")

        approval = next(
            r for r in s.bb.records
            if r["intent"] == "APPROVE_PARTNER"
            and r["context"]["outcome"] == "ACCEPTED"
        )

        proof = prove_event(s.bb.records, s.bb.anchors, approval)

        alter_proof = st.checkbox("Manipulate approval proof")

        if alter_proof:
            proof = copy.deepcopy(proof)
            proof["record"]["context"]["outcome"] = "DENIED"

        if st.button("Verify individual approval"):
            if verify_event(proof, s.root):
                st.success("Valid approval inclusion proof.")
            else:
                st.error("Invalid approval inclusion proof.")

        st.download_button(
            "Download approval proof",
            json.dumps(proof, indent=2),
            file_name="approval_proof.json",
            mime="application/json"
        )

    else:
        st.warning("Complete the donation workflow before finalizing.")

    st.caption(
        "Local cryptographic verification only. "
        "No Bitcoin blockchain transaction has been performed."
    )

with tab4:
    st.header("Decision audit history")

    if s.bb.records:
        rows = [
            {
                "Step": r["t"] + 1,
                "Participant": r["agent_id"],
                "Action": r["intent"],
                "Outcome": r["context"]["outcome"],
                "Recipient": r["state_summary"].get("recipient") or "Unallocated"
            }
            for r in s.bb.records
        ]

        st.dataframe(rows, use_container_width=True)

        st.download_button(
            "Download decision records",
            json.dumps(s.bb.records, indent=2),
            file_name="humanitarian_decision_log.json",
            mime="application/json"
        )

        with st.expander("View raw decision records"):
            st.json(s.bb.records)

    else:
        st.info("Register a donation to begin recording decisions.")

st.divider()

with st.expander("About this research and its limitations"):
    st.write("""
    This prototype explores the application of AI agent governance
    and cryptographic decision logging to humanitarian supply chains.

    The authorization layer restricts simulated AI actions.
    CrypAnchor provides cryptographic integrity verification.

    The system does not authenticate real participant identities,
    perform live AI partner screening, verify physical deliveries,
    establish regulatory compliance, or detect false information
    entered before commitment.

    This is an academic proof of concept, not a deployed
    humanitarian logistics system.
    """)

st.caption(
    "Angelina Oleksiv | Quinnipiac University | "
    "Humanitarian Aid Trust Network | Powered by CrypAnchor"
)
