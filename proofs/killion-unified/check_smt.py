"""Z3 and cvc5 on Theorem 12 and its E47 instance. Each asks for a counterexample; `unsat` means none exists."""
import cvc5.pythonic as C5, z3 as Z3

def run(m, name):
    R = lambda s: m.Real(s); Q = lambda a, b: m.Q(a, b)
    def none(label, *facts):
        s = m.Solver(); s.add(*facts); r = str(s.check()); assert r == "unsat", (name, label, r); print(f"[PASS] {name}: {label}")
    # uniqueness inside a family: a fixed state at distance d from P x with d <= L d
    d, L = R("d"), R("L")
    none("a fixed state in the family of x is P x", d >= 0, L >= 0, L < 1, d <= L * d, d != 0)
    # one inductive step of the rate: dk is the distance after k steps, B = L^k d0
    dk, dn, B = R("dk"), R("dn"), R("B")
    none("each step keeps the bound L^n", L >= 0, dn <= L * dk, dk <= B, B >= 0, dn > L * B)
    # the E47 instance: z = x - y with P z = 0 splits over the five nonzero levels of K^2
    mu = [11664, 12544, 19600, 32400, 186624]; m2 = [R(f"m{i}") for i in range(5)]
    before = sum(m2[1:], m2[0]); g = [(1 - Q(a, 99144)) for a in mu]
    after = sum((g[i] * g[i] * m2[i] for i in range(1, 5)), g[0] * g[0] * m2[0])
    none("|Gz|^2 <= (15/17)^2 |z|^2 for every z with P z = 0", *[v >= 0 for v in m2], after > Q(225, 289) * before)
    s = m.Solver(); s.add(*[v >= 0 for v in m2], before > 0, after == Q(225, 289) * before)
    assert str(s.check()) == "sat"; print(f"[PASS] {name}: 15/17 is attained, so no smaller rate works")

run(Z3, "Z3"); run(C5, "cvc5")
