# A real third-party verdict, composed through evalproof

`verdict_proof.json` is a genuine [invinoveritas](https://api.babyblueviper.com) `/review`
verdict proof, captured live (2026-07-03) from a real API call — not synthetic test data.
invinoveritas is an independent pre-action verification service: `/review` returns
`approve` / `approve_with_concerns` / `reject` on a proposed agent action, plus a signed,
recomputable proof so any third party can confirm the verdict without trusting
invinoveritas's own API.

This demo composes that real proof through `evalproof`'s own primitives — no adapter, no
special-casing — proving the README's "wraps any model or agent output" claim against an
output evalproof's authors didn't produce and weren't involved in shaping.

```bash
pip install git+https://github.com/MarkovianProtocol/evalproof
python3 demo.py
```

```
evalproof receipt: {
  "content_hash": "9670c1d0571449d189d18482d22ee29ee731f0a78bfe59f7d3d2d5044e80c3e0",
  "prev": "0000000000000000000000000000000000000000000000000000000000000000",
  "head": "be5559a64e4f58ac4c324085056eca338ff65891010692f974878485cbf80f9f",
  ...
}

verify(unmodified) -> True
verify(tampered verdict field) -> False  (tamper caught)

Ledger with 2 entries, chain verifies: True
```

## Why this pairing makes sense

- **invinoveritas answers "should this action happen"** — a judgment call (leverage risk,
  position sizing, policy compliance), not decidable from public data alone.
- **evalproof answers "did this output happen unaltered, and in what order"** — the
  tamper-evidence and history-integrity layer underneath any output, including a verdict.

The verdict is the *subjective* judgment layer; evalproof is the *provenance* layer under
it. Composing them means a `/review` verdict gets the same tamper-evidence and
fork-detectable history as any other tracked output, with zero coupling between the two
projects — `evalproof.attest()` doesn't know or care that its input came from a
verification service rather than a model completion.

## What this does NOT claim

`evalproof.verify()` here confirms the *evalproof receipt* wasn't altered after attestation
— it says nothing about whether the underlying `/review` verdict itself is genuine.
For that, `verdict_proof.json` carries its own independent, signed proof
(`verify_url`, `verifier_pubkey`) that anyone can check separately via
[invinoveritas's own recompute path](https://github.com/babyblueviper1/preaction-governance-conformance)
— the two verification layers are independent and don't need to trust each other.
