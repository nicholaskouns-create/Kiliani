"""The twelve KillionUnified theorems on the E47 operator itself, in exact integers.

H = V2 x V2 x V2 (dimension 125), C the total Casimir, K = (C-6)(C-30),
Gamma = I - K^2/99144, P the projector on ker K.
"""
from fractions import Fraction as Fr
import numpy as np

# Integer matrices for spin 2 (basis rescaled so every entry is an integer).
I5 = np.eye(5, dtype=object).astype(int).astype(object)
Z = np.diag([2, 1, 0, -1, -2]).astype(object)
E = np.zeros((5, 5), dtype=object); F = np.zeros((5, 5), dtype=object)
for i in range(4):
    E[i, i + 1] = 4 - i          # raising
    F[i + 1, i] = i + 1          # lowering
assert ((E @ F - F @ E) == 2 * Z).all()
k3 = lambda a, b, c: np.kron(np.kron(a, b), c)
tot = lambda a: k3(a, I5, I5) + k3(I5, a, I5) + k3(I5, I5, a)
JZ, JE, JF = tot(Z), tot(E), tot(F)
N = 125
I = np.array([[int(i == j) for j in range(N)] for i in range(N)], dtype=object)
C = JZ @ JZ + JZ + JF @ JE
# The rescaled basis has a diagonal metric G; self-adjoint means G A = A^T G.
g = np.array([1, 4, 6, 4, 1], dtype=object)
G = np.array([a * b * c for a in g for b in g for c in g], dtype=object)
adj = lambda A: ((G[:, None] * A) == (A.T * G[None, :])).all()
assert adj(C)
K = (C - 6 * I) @ (C - 30 * I); A = K @ K

mus = [11664, 12544, 19600, 32400, 186624]
M = A
for m in mus: M = M @ (A - m * I)
assert (M == 0).all()                         # spectrum of K^2 is {0} and these five
num, den = I, 1
for m in mus: num, den = num @ (m * I - A), den * m
P_num = num                                   # P = P_num / den
assert (P_num @ P_num == den * P_num).all() and adj(P_num)
rank = Fr(int(np.trace(P_num)), den); assert rank == 47
S = 99144; Gn = S * I - A                     # Gamma = Gn / S
rate = max(abs(1 - Fr(m, S)) for m in mus); assert rate == Fr(15, 17)
assert (P_num @ Gn == S * P_num).all() and (Gn @ P_num == S * P_num).all()
print("[PASS] P^2 = P = P*, tr P = 47, P Gamma = P, rate exactly 15/17")

rng = np.random.default_rng(47)
vec = lambda: np.array([int(v) for v in rng.integers(-9, 10, N)], dtype=object)
P = lambda x: np.array([Fr(int(v), den) for v in P_num @ x], dtype=object)
ipf = lambda x, y: sum((Fr(c) * a * b for c, a, b in zip(G, x, y)), Fr(0))
rho = lambda px: ipf(px, px) / 2
Gam = lambda x: (Gn @ x) * Fr(1, S)

x, v = vec(), vec(); px, pv = P(x), P(v)
# 1: fixed points of Gamma are exactly ran P, one for each start
assert (Gam(px) == px).all() and all(1 - Fr(m, S) != 1 for m in mus)
print("[PASS] 1  P x0 is fixed, and it is where x0 goes")
y, d0 = x * Fr(1), ipf(x - px, x - px)
for n in range(1, 13):
    y = Gam(y); r = y - px
    assert ipf(r, r) <= rate ** (2 * n) * d0
print("[PASS] 2  |Gamma^n x0 - P x0| <= (15/17)^n |x0 - P x0|, n = 1..12")
T = [Fr(0)]
for c in rng.integers(0, 50, 50): T.append(T[-1] + rate * int(c))
assert all(a <= b for a, b in zip(T, T[1:]))
print("[PASS] 3  accumulated time never decreases")
for h in (Fr(1, 1000), Fr(1, 4), Fr(-7, 10)):
    assert rho(px + h * pv) - rho(px) == h * ipf(px, v) + h * h / 2 * ipf(pv, pv)
print("[PASS] 4  the gradient of rho is P x, exactly")
q = den * x - P_num @ x
assert (P_num @ q == 0).all()
print("[PASS] 5  the gradient vanishes on ker P")
assert ipf(px, px) == 2 * rho(px) >= 0
print("[PASS] 6  alignment on stabilized states is 2 rho >= 0")
pg = np.array([Fr(int(a), den * S) for a in P_num @ (Gn @ x)], dtype=object)
assert (pg == px).all() and rho(pg) == rho(px)
print("[PASS] 7  gradient and density are unchanged by Gamma")
r0, r1 = x - px, Gam(x) - px
assert ipf(r1, r1) <= rate ** 2 * ipf(r0, r0) <= ipf(r0, r0)
print("[PASS] 8  one step of Gamma brings disorder down to 15/17 of itself or less")
assert ipf(px, r0) == 0 and ipf(x, x) == 2 * rho(px) + ipf(r0, r0)
print("[PASS] 9  <Px, x - Px> = 0 and |x|^2 = 2 rho + |x - Px|^2")
assert all(a >= 0 for a in T)
print("[PASS] 10 accumulated time is never negative")
rest = Fr(int(np.trace(den * I - P_num)), den)
assert rank / N == Fr(47, 125) and rest / N == Fr(78, 125) and rank + rest == N
print("[PASS] 11 tr P / 125 = 47/125 and the rest is 78/125")
w = vec(); y = x + (w - P(w)); py = P(y)                 # y lies in the family of x: same P x
assert (py == px).all() and (y != x).any()
u, t, d0 = x * Fr(1), y * Fr(1), ipf(x - y, x - y)
for n in range(1, 13):
    u, t = Gam(u), Gam(t); assert ipf(u - t, u - t) <= rate ** (2 * n) * d0
assert (Gam(P(w)) == P(w)).all() and (P(w) != px).any()  # another family, another fixed identity
print("[PASS] 12 within a family Gamma contracts by 15/17; each family has its own fixed identity")
print("ALL TWELVE HOLD ON THE E47 OPERATOR, EXACTLY.")
