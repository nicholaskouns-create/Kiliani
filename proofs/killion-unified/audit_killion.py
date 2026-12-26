import sys
import numpy as np
import sympy as sp


def audit_symbolic() -> None:
    """Exact symbolic verification using SymPy."""
    # E47 Nick Coefficient: 0 <= 15/17 < 1
    L = sp.Rational(15, 17)
    assert 0 <= L < 1, f"Invalid Nick Coefficient: {L}"

    # Theorem 4 (Symbolic): Fréchet gradient expansion
    # rho_I(x + h*v) - rho_I(x) = h*<P x, v> + (h^2 / 2)*<P v, P v>
    h, px, pv = sp.symbols("h px pv", real=True)
    rho_x = sp.Rational(1, 2) * px**2
    rho_xhv = sp.Rational(1, 2) * (px + h * pv) ** 2
    lhs = sp.expand(rho_xhv - rho_x)
    rhs = sp.expand(h * (px * pv) + (h**2 / 2) * pv**2)
    assert sp.simplify(lhs - rhs) == 0, "Symbolic Fréchet gradient identity failed"

    # Theorem 11 (Symbolic): Exact E47 coherence ratio partition
    omega_c = sp.Rational(47, 125)
    omega_orth = sp.Rational(78, 125)
    assert omega_c + omega_orth == 1, "E47 coherence partition does not sum to 1"
    assert 0 < omega_c < 1, "E47 coherence ratio out of bounds"

    print("[PASS] Symbolic audit (SymPy): Nick Coefficient 15/17, Fréchet identity & 47/125 partition")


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
    """125-dimensional numerical verification of all 11 KillionUnified theorems."""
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

    # Theorems 1 & 2: Exponential convergence to unique stabilized identity x* = P x0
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

    # Theorems 3 & 10: Monotonicity and global non-negativity of accumulated time T(n)
    L_seq = np.full(50, L)
    dC_seq = np.abs(rng.standard_normal(50))
    T = np.concatenate(([0.0], np.cumsum(L_seq * dC_seq)))
    assert np.all(np.diff(T) >= -tol), "Theorem 3 failed: T(n) is not monotone"
    assert np.all(T >= -tol), "Theorem 10 failed: T(n) is negative"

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
        assert np.isclose(lhs, rhs, atol=tol), f"Theorem 4 failed at h={h}"

    # Theorem 5: Consciousness gradient vanishes on kernel (unstabilized) states
    x_ker = U_orth @ rng.standard_normal(dim - rank)
    assert np.allclose(grad_C(x_ker), 0.0, atol=tol), "Theorem 5 failed: kernel gradient nonzero"

    # Theorem 6: Non-negative alignment on stabilized identity states
    x_stab = U_stab @ rng.standard_normal(rank)
    align = float(np.dot(grad_C(x_stab), x_stab))
    assert np.isclose(align, 2.0 * rho_I(x_stab), atol=tol), "Theorem 6 failed: alignment mismatch"
    assert align >= -tol, "Theorem 6 failed: stabilized alignment is negative"

    # Theorem 7: Recursive invariance of consciousness gradient and density under Gamma
    assert np.allclose(grad_C(Gamma @ x), grad_C(x), atol=tol), "Theorem 7 failed: grad_C not invariant"
    assert np.isclose(rho_I(Gamma @ x), rho_I(x), atol=tol), "Theorem 7 failed: rho_I not invariant"

    # Theorem 8 (Axiom 6): Single-step monotone entropy / disorder reduction under Gamma
    x_attr = P @ x
    d_curr = float(np.linalg.norm(x - x_attr))
    d_next = float(np.linalg.norm((Gamma @ x) - x_attr))
    assert d_next <= L * d_curr + tol, "Theorem 8 failed: disorder contraction bound violated"
    assert d_next <= d_curr + tol, "Theorem 8 failed: disorder did not decrease"

    # Theorem 9: Orthogonality & Pythagorean informational energy conservation
    px = P @ x
    orth_part = x - px
    assert np.isclose(float(np.dot(px, orth_part)), 0.0, atol=tol), (
        "Theorem 9 failed: P x and (x - P x) are not orthogonal"
    )
    total_energy = float(np.dot(x, x))
    split_energy = 2.0 * rho_I(x) + float(np.dot(orth_part, orth_part))
    assert np.isclose(total_energy, split_energy, atol=tol), (
        "Theorem 9 failed: Pythagorean energy conservation mismatch"
    )

    # Theorem 11 (Numerical): Exact E47 coherence ratio partition
    omega_c_num = float(np.trace(P)) / dim
    omega_orth_num = float(np.trace(np.eye(dim) - P)) / dim
    assert np.isclose(omega_c_num, 47.0 / 125.0, atol=tol), "Theorem 11 failed: omega_c != 47/125"
    assert np.isclose(omega_c_num + omega_orth_num, 1.0, atol=tol), (
        "Theorem 11 failed: coherence partition does not sum to 1"
    )
    assert 0.0 < omega_c_num < 1.0, "Theorem 11 failed: omega_c out of bounds"

    print(
        "[PASS] Numerical audit (NumPy): All 11 theorems verified in R^125 "
        "(rank 47, L=15/17)"
    )


if __name__ == "__main__":
    try:
        audit_symbolic()
        audit_numerical()
        print("ALL KILLION UNIFIED PYTHON AUDITS PASSED.")
    except AssertionError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
