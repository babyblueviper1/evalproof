# A third-party verdict, composed through evalproof

`verdict_proof.json` is a synthetic proof in the shape a real invinoveritas `/review`
verdict proof takes — same schema, same fields, no live API pointers. invinoveritas is an
independent pre-action verification service: `/review` returns `approve` /
`approve_with_concerns` / `reject` on a proposed agent action, plus a signed, recomputable
proof so any third party can confirm the verdict without trusting invinoveritas's own API.

This demo composes that proof shape through `evalproof`'s own primitives — no adapter, no
special-casing — showing the README's "wraps any model or agent output" claim against an
output shape evalproof's authors didn't produce and weren't involved in shaping.

```bash
pip install git+https://github.com/MarkovianProtocol/evalproof
python3 demo.py
```

```
evalproof receipt: {
  "content_hash": "8d690b9390e77fbd203ef139edd7506c4c7dcd9ab96ea9a627da93bf34353f30",
  "prev": "0000000000000000000000000000000000000000000000000000000000000000",
  "head": "c9e8a5c95687eeb21e900042ef7f97fbaaa11892ab55089258edc98ba5062db4",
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
— it says nothing about whether the underlying `/review` verdict itself is genuine. A real
proof of this shape carries its own independent, signed fields (`verifier_pubkey`, a
`decision_ref` recomputable from the record's own preimage) that a third party can check
separately, entirely outside of evalproof — the two verification layers are independent
and don't need to trust each other.
