# evalproof

**Tamper-evident, independently recomputable receipts for AI outputs and eval runs.**

`evalproof` wraps any model or agent output and returns a receipt anyone can recompute to
check the output was not altered. Chain outputs into a single verifiable eval log, and
optionally anchor the log head to Bitcoin so existence-in-time and order are checkable
without trusting the party that produced them. No account, no key, no setup.

A signature proves *who* produced a receipt. A recomputable receipt proves the *output itself*:
anyone rebuilds the hash from the output and checks it, with no trust in the signer.

## Install

```bash
pip install git+https://github.com/MarkovianProtocol/evalproof
# PyPI release coming soon: pip install evalproof
```

## 30-second quickstart

```python
import evalproof

r = evalproof.attest({"answer": "42", "model": "gpt-x"})

evalproof.verify({"answer": "42", "model": "gpt-x"}, r)   # True
evalproof.verify({"answer": "43", "model": "gpt-x"}, r)   # False  (one char changed)
```

## Eval-log integrity

Hash-link a whole eval run into one head, so the log is a single history, not a bag of
independently-editable rows.

```python
log = evalproof.Ledger()
for out in eval_outputs:
    log.attest(out)

log.verify_chain()   # True
log.head             # anchor this to Bitcoin (one stamp per head, batched)
```

## Why chain + anchor

Per-output receipts prove each output existed and was not altered. Chaining them and
anchoring only the head turns *"each output existed"* into *"this is the one eval history"*,
the property that survives a dishonest producer (it makes a rewritten or forked log
detectable, not just a tampered row).

## What it is not

`evalproof` proves an output was recorded and unaltered. It makes no claim that the output
is *correct*. Recomputability and integrity, not truth.

---

Apache-2.0. Part of the [Markovian Protocol](https://markovianprotocol.com) verification stack.
