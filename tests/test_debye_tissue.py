"""Regression tests for src/eit/debye_tissue.py: the single-pole
Debye tissue model must reduce to known limits, and the (eps_r(f),
sigma(f)) decomposition fed back into layered_medium.py's complex
permittivity must reproduce the Debye model's own eps_complex(f)
exactly (confirming the two modules compose correctly)."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np

from eit import debye_tissue as dt
from eit import layered_medium as lm


def test_low_frequency_limit_matches_eps_static():
    f = np.array([1e6])  # 1 MHz, far below the ~22.7 GHz relaxation
    eps_c = dt.debye_complex_permittivity(**dict(eps_inf=4.0, eps_static=40.0,
                                                   tau_s=7.0e-12, sigma_static=0.0), f_hz=f)
    eps_r = np.real(eps_c) / dt.EPS0
    assert abs(eps_r[0] - 40.0) < 1e-3, f"expected eps_r->eps_static=40.0 at low f, got {eps_r[0]}"
    print("PASS: low-frequency limit matches eps_static")


def test_high_frequency_limit_matches_eps_inf():
    f = np.array([1e15])  # far above the relaxation frequency
    eps_c = dt.debye_complex_permittivity(eps_inf=4.0, eps_static=40.0,
                                            tau_s=7.0e-12, sigma_static=0.0, f_hz=f)
    eps_r = np.real(eps_c) / dt.EPS0
    assert abs(eps_r[0] - 4.0) < 1e-3, f"expected eps_r->eps_inf=4.0 at high f, got {eps_r[0]}"
    print("PASS: high-frequency limit matches eps_inf")


def test_dielectric_loss_peaks_at_relaxation_frequency():
    # For a pure (conductivity-free) single-pole Debye process, the
    # standard textbook result is that -Im(eps_complex) peaks exactly
    # at omega*tau=1, i.e. f = 1/(2*pi*tau) -- the defining signature
    # of a Debye relaxation. (Loss TANGENT, -Im/Re, peaks at a higher
    # frequency once eps_inf > 0, which is a different, well-known
    # effect -- this test checks the loss peak itself, not the ratio.)
    tau_s = 7.0e-12
    f_relax = 1.0 / (2.0 * np.pi * tau_s)
    freqs = np.geomspace(f_relax / 50, f_relax * 50, 4001)
    eps_c = dt.debye_complex_permittivity(eps_inf=4.0, eps_static=40.0,
                                            tau_s=tau_s, sigma_static=0.0, f_hz=freqs)
    peak_freq = freqs[np.argmax(-np.imag(eps_c))]
    ratio = peak_freq / f_relax
    assert 0.9 < ratio < 1.1, f"dielectric loss peak at {peak_freq:.3e} Hz, expected at {f_relax:.3e} Hz"
    print(f"PASS: dielectric loss -Im(eps) peaks at the Debye relaxation frequency ({peak_freq:.3e} Hz vs {f_relax:.3e} Hz)")


def test_eps_r_sigma_decomposition_reproduces_eps_complex():
    f = np.geomspace(1e8, 1e11, 50)
    params = dt.SKIN_DEBYE
    eps_c_direct = dt.debye_complex_permittivity(**params, f_hz=f)
    eps_r_eff, sigma_eff = dt.debye_eps_r_sigma_eff(**params, f_hz=f)
    eps_c_roundtrip = lm.complex_permittivity(eps_r_eff, sigma_eff, f)
    assert np.allclose(eps_c_direct, eps_c_roundtrip, rtol=1e-9), \
        "eps_r/sigma decomposition does not round-trip through layered_medium.complex_permittivity"
    print("PASS: (eps_r(f), sigma(f)) decomposition round-trips exactly through layered_medium's own complex_permittivity")


def test_debye_layer_matrix_is_finite_and_physical():
    f = np.geomspace(1e8, 5e10, 50)
    eps_r, sigma, thickness = dt.debye_layer(dt.MUSCLE_DEBYE, 0.01, f)
    gamma = lm.propagation_constant(eps_r, sigma, f)
    assert np.all(np.isfinite(gamma)), "propagation constant not finite for Debye-derived (eps_r, sigma)"
    assert np.all(np.real(gamma) >= 0), "attenuation must stay non-negative (passive medium)"
    print("PASS: Debye-derived layer gives a finite, physically attenuating propagation constant")


if __name__ == "__main__":
    test_low_frequency_limit_matches_eps_static()
    test_high_frequency_limit_matches_eps_inf()
    test_dielectric_loss_peaks_at_relaxation_frequency()
    test_eps_r_sigma_decomposition_reproduces_eps_complex()
    test_debye_layer_matrix_is_finite_and_physical()
    print("\nAll tests passed.")
