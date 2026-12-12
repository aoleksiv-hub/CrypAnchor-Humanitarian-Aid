# Humanitarian Aid Trust Network

**Author:** Angelina Oleksiv
**Institution:** Quinnipiac University
**Course:** BAN 671

## Use Case

This prototype applies CrypAnchor to humanitarian
supply chains using Lotus Victory Foundation as a
case study. It explores nonprofit partner matching,
human oversight of AI agents, and tamper-evident
donation records.

## What the Prototype Does

The adapted demo demonstrates cryptographic
verification of humanitarian decision records and
detects changes made after commitment.

The interactive website extends this demonstration
with simulated nonprofit screening, human approval,
shipment authorization, receipt confirmation,
and AI permission controls.

## How to Run

Run the standalone demonstration:

    python examples/humanitarian_aid_demo.py

Run the interactive website:

    pip install -r requirements.txt
    python -m streamlit run app.py

## Experimental Results

The interactive prototype successfully verified
an unchanged donation quantity of 500 units.
Changing the disclosed quantity to 300 units
after commitment produced an epoch root mismatch,
indicating tampering.

## Limitations

All donation and participant data are fictional.
Verification is performed locally without a live
Bitcoin transaction. Cryptographic verification
establishes record integrity relative to the
original commitment, not the truth of the
information when it was recorded.

## Original Source

Adapted from CrypAnchor:
https://github.com/tangur/CrypAnchor

Original MIT license retained.
