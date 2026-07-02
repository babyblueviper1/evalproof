"""
evalproof — tamper-evident, independently recomputable receipts for AI outputs and eval runs.

Wrap any model or agent output and get a receipt anyone can recompute to check the output was
not altered. Chain outputs into a single verifiable eval log; optionally anchor the log head to
Bitcoin (OpenTimestamps) so existence-in-time and order are checkable without trusting the party
that produced them. No account, no key, no setup.

    import evalproof

    r = evalproof.attest({"answer": "42", "model": "gpt-x"})
    evalproof.verify({"answer": "42", "model": "gpt-x"}, r)   # True
    evalproof.verify({"answer": "43", "model": "gpt-x"}, r)   # False, tampered

    log = evalproof.Ledger()
    for out in eval_outputs:
        log.attest(out)
    log.verify_chain()   # True
    log.head             # anchor this to Bitcoin, one stamp per head
"""
import hashlib, json, time

__version__ = "0.1.0"
GENESIS = "0" * 64


def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode()


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def content_hash(output):
    """Canonical SHA-256 of an output. Reproducible: same output, same hash, anywhere."""
    return _sha(_canon(output))


def attest(output, meta=None, prev=GENESIS):
    """Return a recomputable receipt for `output`. `prev` links it to a prior head (chaining)."""
    ch = content_hash(output)
    return {
        "content_hash": ch,
        "prev": prev,
        "head": _sha((ch + "|" + prev).encode()),
        "meta": meta or {},
        "ts": int(time.time()),
        "v": __version__,
    }


def verify(output, receipt):
    """True iff `output` recomputes to this receipt (output was not altered and the head is consistent)."""
    if content_hash(output) != receipt.get("content_hash"):
        return False
    expect = _sha((receipt["content_hash"] + "|" + receipt.get("prev", GENESIS)).encode())
    return expect == receipt.get("head")


def anchor(head):
    """Digest to stamp to Bitcoin via OpenTimestamps. One stamp per head, batched, not per entry."""
    return {"digest": head, "how": "ots stamp (one per head, batched)"}


class Ledger:
    """A hash-linked eval log. Each attest() commits to the prior; `head` is the single history."""

    def __init__(self):
        self.head = GENESIS
        self.entries = []

    def attest(self, output, meta=None):
        r = attest(output, meta=meta, prev=self.head)
        self.head = r["head"]
        self.entries.append(r)
        return r

    def verify_chain(self):
        prev = GENESIS
        for e in self.entries:
            if _sha((e["content_hash"] + "|" + prev).encode()) != e["head"]:
                return False
            prev = e["head"]
        return True
