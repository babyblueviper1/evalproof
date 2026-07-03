# A third-party verdict, composed through evalproof

`verdict_proof.json` is a **genuine invinoveritas `/review` verdict proof, captured live**
via `POST /review {"sign": true, "seed": true}` and independently confirmed against
`/verify-proof` before being committed here (`verifier_pubkey`/`key_id` match the real
published key at `/.well-known/verifier-keys.json` — not a fixture with zeroed key fields).
invinoveritas is an independent pre-action verification service: `/review` returns `approve`
/ `approve_with_concerns` / `reject` on a proposed agent action, plus a signed, recomputable
proof so any third party can confirm the verdict without trusting invinoveritas's own API.

(An earlier version of this example shipped a synthetic fixture — same schema, zeroed
`verifier_pubkey`/`key_id`, no live API pointers — while the accompanying PR description
overclaimed it as "captured live." @MarkovianProtocol caught the discrepancy on review; this
is the corrected, genuinely-captured follow-up.)

This demo composes that proof shape through `evalproof`'s own primitives — no adapter, no
special-casing — showing the README's "wraps any model or agent output" claim against an
output shape evalproof's authors didn't produce and weren't involved in shaping.

```bash
pip install git+https://github.com/MarkovianProtocol/evalproof
python3 demo.py
```

```
/verify-proof (independent, no trust in either project): valid=True

evalproof receipt: {
  "content_hash": "ee2455d902ea20da748d16858d71de15e4d8651ded131ada7464081323c976b8",
  "prev": "0000000000000000000000000000000000000000000000000000000000000000",
  "head": "9121984bdd72a0b982386bca9b1027f1ae2ade6341f23cd05b8f78c53a2b0373",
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
— it says nothing about whether the underlying `/review` verdict itself is genuine. That's a
separate, independent check: this proof's `verifier_pubkey`/`key_id`
(`6786e18a864893a900bd9858e650f67ccc3513f248fed374b591e2ff6922fbb7`) match invinoveritas's
published key, and `demo.py` calls the free, no-auth `/verify-proof` endpoint to confirm the
schnorr signature independently — no trust in either project required, and the two
verification layers (evalproof's tamper-evidence, invinoveritas's signature) never need to
trust each other.
