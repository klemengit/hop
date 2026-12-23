"""Self-test of hop's rows and key assignment: python3 test_hop.py"""
import os
from importlib.machinery import SourceFileLoader

hop = SourceFileLoader("hop", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hop")).load_module()


def keys(local, remote=()):
    items = [{"label": n, "machine": None} for n in local] + [{"label": n, "machine": "box"} for n in remote]
    hop.assign_keys(items)
    return [it["jump"] for it in items]


def check_prefix_free(got):
    for i, a in enumerate(got):
        assert a and not any(b.startswith(a) for j, b in enumerate(got) if j != i), got


got = keys(["just-os", "just-mail", "garden-planner", "sdk", "solar-report", "just-doc", "just-chat",
            "home-server"], ["just-mail", "server"])
assert got == ["o", "m", "g", "sd", "so", "d", "c", "se", "M", "S"], got
check_prefix_free(got)

# identical names, a code that starts another one, and names without usable letters
got = keys(["mail", "mail", "os", "osa", "~", "hq"], ["mail"])
check_prefix_free(got)
assert got[-1] == "M" and got[4:6] == ["a", "s"], got
assert got == keys(["mail", "mail", "os", "osa", "~", "hq"], ["mail"])  # deterministic
print("clash case:", got)


def term(n, tab, state, space="s1"):
    return {"address": f"t{n}", "created_ms": n, "cwd": "/p/just-os", "status": {"state": state},
            "title": "zzz", "labels": {"herdr.space": space, "herdr.tab": tab}}


# a space with three tabs is one row: keyed by its name, most urgent state, last active tab
terms = [term(1, "a", "idle"), term(2, "b", "blocked"), term(3, "c", "working")]
skey = hop.layout_key(None, hop.identity("space", "s1"))
third = hop.layout_key(None, hop.tab_local_of(terms[2]))
_, items = hop.build(terms, {"active": {skey: third}})
hop.assign_keys(items)
(it,) = items
assert (it["name"], it["jump"], it["state"], it["desc"]) == ("just-os", "o", "waiting",
                                                             "needs you"), it
assert len(it["tabs"]) == 3 and it["active"] == 2 and it["members"] == ["t1", "t2", "t3"], it
assert hop.tab_strip(it, 20)[1] == "1· 2◐ 3●" and hop.tab_strip(it, 6)[1] == "1· …"
print("ok")
