from oracle.harness.func import split_packages as P


def f(pkg, name, text, sha=None):
    return {"id": f"{pkg}:{name}:-O2:{sha or pkg + name}", "package": pkg, "function": name, "text": text, "text_sha1": sha or pkg + name}


A, B = ["\tmovq\ta", "\tcmpq\tb", "\tja\tc", "\tret"], ["\taddq\ta", "\tsubq\tb", "\tjb\tc", "\tnop"]


def test_halves_are_balanced_and_repeatable():
    n = {f"p{i}": i for i in range(9)}
    h = P.halves(n)
    assert h == P.halves(dict(reversed(n.items()))) and "p0" not in h
    a, b = (sum(n[p] for p in h if h[p] == s) for s in ("train", "test"))
    assert abs(a - b) <= 8 and abs(sum(v == "test" for v in h.values()) - 4) <= 1


def test_shared_and_known_functions_leave_the_test_half():
    fs = [f(f"p{i}", "own", A if i % 2 else B, f"own{i}") for i in range(4)] + [f(f"p{i}", "gnulib", A, f"g{i}") for i in range(4)]
    fs += [f("p0", "seen", B)]
    for x in fs:
        if x["function"] == "own":
            x["function"] += x["package"]
    s = P.split(fs, {x["id"] for x in fs}, [f("old", "seen.part.0", B)])
    assert s["dropped_known"] == ["p0:seen:-O2:p0seen"]
    assert not any(":gnulib:" in i for i in s["programs"]["test"]) and any(":gnulib:" in i for i in s["programs"]["train"])
    assert not {i.split(":")[0] for i in s["programs"]["train"]} & {i.split(":")[0] for i in s["programs"]["test"]}
    assert not s["large_enough"]


def test_near_copies_are_one_group_and_are_thinned():
    fs = [f("p", f"is_{i}", A + ["\tnop"] * (i % 2)) for i in range(7)] + [f("p", "other", B), f("q", "is_0", A)]
    g = P.groups(fs)
    assert len(set(g.values())) == 3                         # the copies, the other one, and the other package
    kept = P.thin([x["id"] for x in fs], g)
    assert sum(":is_" in i and i.startswith("p:") for i in kept) == P.PER_GROUP and any(":other:" in i for i in kept)


def test_second_list_keeps_memory_bounds_and_drops_shared_code():
    fs = [f("a", "new", A), f("a", "const", B), f("b", "shared", A + ["\tnop"])]
    w = lambda b: {"worlds": [{"bound_from": b}]}
    s = P.test_only(fs, {fs[0]["id"]: w("memory"), fs[1]["id"]: w("constant"), fs[2]["id"]: w("memory")}, [f("old", "shared", A)])
    assert s["programs"]["test"] == [fs[0]["id"]] and s["dropped_known"] == [fs[2]["id"]]
