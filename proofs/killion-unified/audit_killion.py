import sys
import numpy as np
import sympy as sp


def audit_symbolic() -> None:
    """Exact symbolic verification using SymPy."""
    L = sp.Rational(15, 17)
    assert 0 <= L < 1, f"Invalid Nick Coefficient: {L}"

    # Theorem 4 (Symbolic): 1D/vectorized Fréchet expansion check
    # rho_I(x + h*v) - rho_I(x) = h*<P x, v> + (h^2 / 2)*<P v, P v>
    h, px, pv = sp.symbols("h px pv", real=True)
    rho_x = sp.Rational(1, 2) * px**2
    rho_xhv = sp.Rational(1, 2) * (px + h * pv) ** 2
    lhs = sp.expand(rho_xhv - rho_x)
    rhs = sp.expand(h * (px * pv) + (h**2 / 2) * pv**2)
    assert sp.simplify(lhs - rhs) == 0, "Symbolic Fréchet gradient identity failed"

    print("[PASS] Symbolic audit (SymPy): Nick Coefficient 15/17 & Fréchet identity")


def build_e47_operators(dim: int = 125, rank: int = 47, L: float = 15.0 / 17.0):
    """Construct an exact rank-47 orthogonal projector P and contraction Gamma in R^125."""
    rng = np.random.default_rng(47)
    Q, _ = np.linalg.qr(rng.standard_normal((dim, dim)))
    U_stab = Q[:, :rank]
    U_orth = Q[:, rank:]

    # Stabilized coherence projector P (P^2 = P, P^T = P, trace(P) = 47)
    P = U_stab @ U_stab.T

    # Recursive contraction operator Gamma: identity on stabilized subspace,
    # contracts orthogonal complement by at most L = 15/17
    decay = np.linspace(0.2, L, dim - rank)
    Gamma = P + U_orth @ np.diag(decay) @ U_orth.T
    return P, Gamma, U_stab, U_orth


def audit_numerical() -> None:
    """125-dimensional numerical verification of all 7 KillionUnified theorems."""
    dim, rank = 125, 47
    L = 15.0 / 17.0
    tol = 1e-11
    rng = np.random.default_rng(2026)

    P, Gamma, U_stab, U_orth = build_e47_operators(dim=dim, rank=rank, L=L)

    # Verify projector & contraction axioms
    assert np.allclose(P @ P, P, atol=tol), "P is not idempotent"
    assert np.allclose(P.T, P, atol=tol), "P is not self-adjoint"
    assert np.isclose(np.trace(P), rank, atol=tol), "trace(P) != 47"
    assert np.allclose(P @ Gamma, P, atol=tol), "P o Gamma != P"

    # Spectral contraction rate ||Gamma - P||_2 == 15/17
    spectral_norm = np.linalg.norm(Gamma - P, ord=2)
    assert np.isclose(spectral_norm, L, atol=tol), f"Spectral norm {spectral_norm} != {L}"

    # Theorem 1 & 2: Exponential convergence to unique stabilized identity x* = P x0
    x0 = rng.standard_normal(dim)
    x_star = P @ x0
    assert np.allclose(Gamma @ x_star, x_star, atol=tol), "x_star is not a fixed point"

    d0 = np.linalg.norm(x0 - x_star)
    xk = x0.copy()
    for n in range(1, 25):
        xk = Gamma @ xk
        dn = np.linalg.norm(xk - x_star)
        bound = (L**n) * d0
        assert dn <= bound + tol, f"Convergence bound violated at n={n}: {dn} > {bound}"

    # Theorem 3: Monotonicity of accumulated informational time T(n) = sum L(k) * dC(k)
    L_seq = np.full(50, L)
    dC_seq = np.abs(rng.standard_normal(50))
    T = np.concatenate(([0.0], np.cumsum(L_seq * dC_seq)))
    assert np.all(np.diff(T) >= -tol), "Accumulated time T(n) is not monotone"

    # Helper functions for density and consciousness gradient
    def rho_I(x: np.ndarray) -> float:
        px = P @ x
        return 0.5 * float(np.dot(px, px))

    def grad_C(x: np.ndarray) -> np.ndarray:
        return P @ x

    # Theorem 4: Exact Fréchet gradient expansion
    x = rng.standard_normal(dim)
    v = rng.standard_normal(dim)
    for h in [1e-3, 0.25, -0.7]:
        lhs = rho_I(x + h * v) - rho_I(x)
        pv = P @ v
        rhs = h * float(np.dot(grad_C(x), v)) + 0.5 * (h**2) * float(np.dot(pv, pv))
        assert np.isclose(lhs, rhs, atol=tol), f"Fréchet expansion mismatch at h={h}"

    # Theorem 5: Consciousness gradient vanishes on kernel (unstabilized) states
    x_ker = U_orth @ rng.standard_normal(dim - rank)
    assert np.allclose(grad_C(x_ker), 0.0, atol=tol), "Kernel state has nonzero gradient"

    # Theorem 6: Non-negative alignment on stabilized identity states
    x_stab = U_stab @ rng.standard_normal(rank)
    align = float(np.dot(grad_C(x_stab), x_stab))
    assert np.isclose(align, 2.0 * rho_I(x_stab), atol=tol), "Alignment identity failed"
    assert align >= -tol, "Stabilized alignment is negative"

    # Theorem 7: Recursive invariance of consciousness gradient and density under Gamma
    assert np.allclose(grad_C(Gamma @ x), grad_C(x), atol=tol), "grad_C not invariant under Gamma"
    assert np.isclose(rho_I(Gamma @ x), rho_I(x), atol=tol), "rho_I not invariant under Gamma"

    print("[PASS] Numerical audit (NumPy): All 7 theorems verified in R^125 (rank 47, L=15/17)")


if __name__ == "__main__":
    try:
        audit_symbolic()
        audit_numerical()
        print("ALL KILLION UNIFIED PYTHON AUDITS PASSED.")
    except AssertionError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
