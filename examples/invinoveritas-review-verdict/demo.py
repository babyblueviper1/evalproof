#!/usr/bin/env python3
"""demo.py — a real, third-party verdict proof composed through evalproof, end to end.

`verdict_proof.json` is a genuine invinoveritas /review verdict proof, captured live
(2026-07-03) from a real API call -- not synthetic test data. invinoveritas is an
independent pre-action verification service: `/review` returns approve/approve_with_concerns/
reject on a proposed agent action, plus this proof, so any third party can confirm the
verdict wasn't altered without trusting invinoveritas's own API
(https://api.babyblueviper.com/verify-proof does the same check server-side; this shows
it working through evalproof's own primitives instead).

This demonstrates the exact composition claim from evalproof's README ("wraps any model or
agent output"): a real third-party verdict proof needs no adapter, no special-casing --
it's just another attestable output.

Run: python3 demo.py
"""
from __future__ import annotations

import json
from pathlib import Path

import evalproof

HERE = Path(__file__).resolve().parent


def main() -> None:
    verdict_proof = json.loads((HERE / "verdict_proof.json").read_text())

    print("=" * 78)
    print("A real invinoveritas /review verdict proof, composed through evalproof")
    print("=" * 78)
    print(f"\nverdict: {verdict_proof['verdict']}  (confidence {verdict_proof['confidence']})")
    print(f"decision_ref: {verdict_proof['decision_ref']}")

    # 1. attest — wrap the real verdict proof as an evalproof-tracked output
    receipt = evalproof.attest(verdict_proof)
    print(f"\nevalproof receipt: {json.dumps(receipt, indent=2)}")

    # 2. verify — unmodified content must verify true
    assert evalproof.verify(verdict_proof, receipt) is True
    print("\nverify(unmodified) -> True")

    # 3. tamper-sensitivity — flip a single field, verification must fail
    tampered = dict(verdict_proof, verdict="approve")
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
    print("PASS -- a real, independently-issued verdict proof composes through")
    print("        attest/verify/Ledger with zero adapter code.")


if __name__ == "__main__":
    main()
