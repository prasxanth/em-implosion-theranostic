"""Validate layered_medium.py against textbook closed-form benchmarks."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np

from eit import layered_medium as lm


def assert_close(a, b, tol, msg):
    if not np.allclose(a, b, atol=tol, rtol=tol):
        raise AssertionError(f"{msg}: {a} vs {b}")
    print(f"PASS: {msg}")


def test_single_interface_lossless_matches_fresnel():
    """Normal-incidence E-field transmission at a single lossless
    interface must equal the textbook Fresnel result t = 2n1/(n1+n2),
    independent of frequency (no dispersion in a lossless, non-magnetic
    medium)."""
    f = np.array([1e8, 1e9, 1e10])
    eps1, eps2 = 1.0, 9.0  # n1=1 (free space), n2=3
    Y1 = lm.optical_admittance(eps1, 0.0, f)
    Y2 = lm.optical_admittance(eps2, 0.0, f)
    t = lm.stack_transmission([], f, Y1, Y2)
    n1, n2 = np.sqrt(eps1), np.sqrt(eps2)
    t_fresnel = 2 * n1 / (n1 + n2)
    assert_close(t, t_fresnel, 1e-9, "single lossless interface matches Fresnel t=2n1/(n1+n2)")
    assert_close(np.imag(t), 0.0, 1e-12, "lossless transmission coefficient is purely real")


def test_single_interface_reflection_matches_fresnel():
    f = np.array([2e9])
    eps1, eps2 = 1.0, 4.0
    Y1 = lm.optical_admittance(eps1, 0.0, f)
    Y2 = lm.optical_admittance(eps2, 0.0, f)
    r = lm.stack_reflection([], f, Y1, Y2)
    n1, n2 = np.sqrt(eps1), np.sqrt(eps2)
    r_fresnel = (n1 - n2) / (n1 + n2)
    assert_close(r, r_fresnel, 1e-9, "single lossless interface matches Fresnel r=(n1-n2)/(n1+n2)")


def test_matched_medium_zero_reflection_full_transmission():
    """A 'stack' whose every layer and the load all share the same
    (eps_r, sigma) as the source is physically just one uniform medium:
    there must be no reflection anywhere and transmission magnitude 1
    (only a pure propagation phase/attenuation delay)."""
    f = np.array([1e9])
    eps_r, sigma = 50.0, 1.0
    Y = lm.optical_admittance(eps_r, sigma, f)
    layers = [(eps_r, sigma, 0.01), (eps_r, sigma, 0.02)]
    r = lm.stack_reflection(layers, f, Y, Y)
    assert_close(np.abs(r), 0.0, 1e-9, "matched uniform medium has zero reflection")
    t = lm.stack_transmission(layers, f, Y, Y)
    gamma = lm.propagation_constant(eps_r, sigma, f)
    total_thickness = 0.03
    t_expected = np.exp(-gamma * total_thickness)
    assert_close(t, t_expected, 1e-6, "matched uniform medium transmission is pure exp(-gamma*d) delay/attenuation")


def test_energy_conservation_lossless_two_layer():
    """For a lossless two-media interface, |r|^2 + (Y2/Y1)*|t|^2 must equal 1
    (power conservation; the (Y2/Y1) factor accounts for the admittance
    mismatch in the power-transmission formula)."""
    f = np.array([3e9])
    eps1, eps2 = 1.0, 16.0
    Y1 = lm.optical_admittance(eps1, 0.0, f)
    Y2 = lm.optical_admittance(eps2, 0.0, f)
    r = lm.stack_reflection([], f, Y1, Y2)
    t = lm.stack_transmission([], f, Y1, Y2)
    power_balance = np.abs(r) ** 2 + (np.real(Y2) / np.real(Y1)) * np.abs(t) ** 2
    assert_close(power_balance, 1.0, 1e-9, "lossless power conservation |r|^2 + (Y2/Y1)|t|^2 = 1")


def test_propagation_constant_attenuation_sign():
    """A lossy medium (sigma>0) must give Re(gamma) > 0 (attenuating),
    never a gain."""
    f = np.array([1e8, 1e9, 1e10])
    gamma = lm.propagation_constant(40.0, 0.5, f)
    assert np.all(np.real(gamma) > 0), "lossy medium must attenuate (Re(gamma)>0)"
    print("PASS: lossy medium attenuation sign is physical (Re(gamma)>0)")


if __name__ == "__main__":
    test_single_interface_lossless_matches_fresnel()
    test_single_interface_reflection_matches_fresnel()
    test_matched_medium_zero_reflection_full_transmission()
    test_energy_conservation_lossless_two_layer()
    test_propagation_constant_attenuation_sign()
    print("\nAll tests passed.")
