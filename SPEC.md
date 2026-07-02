# evalproof — specification

Status: 0.1.0 (reference). Part of the Markovian Protocol verification stack.

## Purpose

A minimal, dependency-free way to make an AI or agent output **independently recomputable**:
a receipt anyone can rebuild from the output to confirm it was not altered, composable into a
single tamper-evident eval log, optionally anchored to Bitcoin.

Design goal: adoption. `pip install`, three lines, works on any JSON-serializable output, no
account or key. The Bitcoin anchor is an optional backend, never a prerequisite.

## Canonicalization

`content_hash(output) = sha256(canonical_json(output))` where `canonical_json` is
`json.dumps(output, sort_keys=True, separators=(",", ":"), default=str)`. Key order and
insignificant whitespace do not change the hash; the same output yields the same hash on any
machine.

## Receipt

```
attest(output, meta=None, prev=GENESIS) -> {
  content_hash : sha256 of the canonical output
  prev         : head this receipt links to (GENESIS = 64 zeros for a standalone receipt)
  head         : sha256(content_hash + "|" + prev)        # the chain tip
  meta         : caller-supplied, not hashed into the head
  ts           : unix seconds (informational, not hashed)
  v            : evalproof version
}
```

`verify(output, receipt) -> bool`: recompute `content_hash(output)`, require it equals
`receipt.content_hash`, and require `sha256(content_hash + "|" + prev) == receipt.head`.

## Ledger (eval-log integrity)

`Ledger.attest(output)` sets `prev` to the running `head`, so entries hash-link into one chain.
`Ledger.verify_chain()` recomputes the chain end to end. `Ledger.head` is the single history.

Non-equivocation: two divergent outputs at the same `prev` produce distinguishable heads, so a
forked or rewritten log is detectable, never silently accepted.

## Anchoring

`anchor(head)` returns the digest to stamp to Bitcoin via OpenTimestamps. Anchor the **head**,
not each entry: one stamp per head, batched, so cost is O(heads) not O(outputs). The head-anchor
is the checkpoint that gives existence-in-time and order without trusting the producer. Compose
with a real-time public log (e.g. Nostr) for cheap enumeration between anchors.

## Scope and honesty

`evalproof` proves an output was recorded and unaltered (integrity + recomputability). It does
not assert the output is correct. For deterministic *outcome* verification (was the claim true,
by replaying public data) see Markovian RESOLVE.

## Roadmap

- 0.1.x: core (this), tests, PyPI.
- 0.2.x: framework callbacks (eval harnesses / agent frameworks) so a run is attested inline.
- 0.3.x: optional live OpenTimestamps anchoring of the head + a verifier CLI.
