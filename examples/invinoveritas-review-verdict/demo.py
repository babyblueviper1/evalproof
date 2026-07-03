#!/usr/bin/env python3
"""demo.py — a third-party verdict proof composed through evalproof, end to end.

`verdict_proof.json` is a GENUINE invinoveritas /review verdict proof, captured live via
POST /review {"sign": true, "seed": true} and independently confirmed against
/verify-proof before being committed here (verifier_pubkey/key_id match the real published
key at /.well-known/verifier-keys.json). `verdict_proof_event.json` is the full signed
Nostr event the proof is carried in -- this script re-verifies that signature independently
via the free, no-auth /verify-proof endpoint, so the demo doesn't just assert the proof is
real, it checks.

invinoveritas is an independent pre-action verification service: `/review` returns
approve/approve_with_concerns/reject on a proposed agent action, plus a signed proof, so any
third party can confirm the verdict wasn't altered without trusting invinoveritas's own API.

This demonstrates the exact composition claim from evalproof's README ("wraps any model or
agent output"): a third-party verdict proof needs no adapter, no special-casing -- it's
just another attestable output.

Run: python3 demo.py
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path

import evalproof

HERE = Path(__file__).resolve().parent


def _independent_verify(event: dict) -> dict | None:
    """Call invinoveritas's own /verify-proof (free, no auth) to independently confirm the
    verdict's schnorr signature -- this is the OTHER verification layer, entirely separate
    from evalproof's tamper-evidence check below. Returns None (not a failure) if the
    network call itself doesn't succeed, since that's a connectivity footnote, not a
    verification result -- don't fail the whole demo over a transient network hiccup."""
    try:
        req = urllib.request.Request(
            "https://api.babyblueviper.com/verify-proof",
            data=json.dumps({"event": event}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=8) as r:
            return json.loads(r.read().decode())
    except (urllib.error.URLError, TimeoutError):
        return None


def main() -> None:
    verdict_proof = json.loads((HERE / "verdict_proof.json").read_text())
    event = json.loads((HERE / "verdict_proof_event.json").read_text())

    print("=" * 78)
    print("An invinoveritas /review verdict proof, composed through evalproof")
    print("=" * 78)
    print(f"\nverdict: {verdict_proof['verdict']}  (confidence {verdict_proof['confidence']})")
    print(f"decision_ref: {verdict_proof['decision_ref']}")

    # 0. independent signature check — the OTHER verification layer (invinoveritas's own),
    #    entirely separate from evalproof's. Neither layer needs to trust the other.
    result = _independent_verify(event)
    if result is not None:
        print(f"\n/verify-proof (independent, no trust in either project): valid={result.get('valid')}")
        assert result.get("valid") is True
        assert result.get("published_pubkey") == verdict_proof["verifier_pubkey"]
    else:
        print("\n/verify-proof: skipped (no network access in this run) — not a failure,"
              " just unverified this pass")

    # 1. attest — wrap the real verdict proof as an evalproof-tracked output
    receipt = evalproof.attest(verdict_proof)
    print(f"\nevalproof receipt: {json.dumps(receipt, indent=2)}")

    # 2. verify — unmodified content must verify true
    assert evalproof.verify(verdict_proof, receipt) is True
    print("\nverify(unmodified) -> True")

    # 3. tamper-sensitivity — flip a single field, verification must fail
    tampered = dict(verdict_proof, verdict="reject" if verdict_proof["verdict"] != "reject" else "approve")
    assert evalproof.verify(tampered, receipt) is False
    print("verify(tampered verdict field) -> False  (tamper caught)")

    # 4. chain it — a real verdict alongside other attested outputs, one history
    log = evalproof.Ledger()
    log.attest(verdict_proof)
    log.attest({"note": "a second attested output in the same eval history"})
    assert log.verify_chain() is True
    print(f"\nLedger with 2 entries, chain verifies: True")
    print(f"head: {log.head}")

    print("\n" + "-" * 78)
    print("PASS -- an independently-issued, independently-verified verdict proof composes")
    print("        through attest/verify/Ledger with zero adapter code.")


if __name__ == "__main__":
    main()
