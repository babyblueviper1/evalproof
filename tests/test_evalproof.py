import evalproof as ep


def test_verify_true():
    o = {"answer": "42", "model": "gpt-x"}
    assert ep.verify(o, ep.attest(o)) is True


def test_tamper_false():
    r = ep.attest({"answer": "42"})
    assert ep.verify({"answer": "43"}, r) is False


def test_reproducible():
    # same output recomputes to the same content hash and head, anywhere
    assert ep.attest({"x": 1})["head"] == ep.attest({"x": 1})["head"]


def test_key_order_invariant():
    assert ep.content_hash({"a": 1, "b": 2}) == ep.content_hash({"b": 2, "a": 1})


def test_ledger_chain_and_head():
    log = ep.Ledger()
    log.attest({"run": 1})
    log.attest({"run": 2})
    assert log.verify_chain() is True
    assert log.head != ep.GENESIS


def test_non_equivocation():
    # two divergent outputs from the same prev head -> distinguishable heads (a fork is detectable)
    prev = ep.attest({"run": 1})["head"]
    a = ep.attest({"run": 2, "verdict": "PASS"}, prev=prev)["head"]
    b = ep.attest({"run": 2, "verdict": "FAIL"}, prev=prev)["head"]
    assert a != b


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
    print("all tests passed")
