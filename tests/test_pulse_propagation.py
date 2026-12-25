"""Validate pulse_propagation.py's FFT-domain propagation against
simple, hand-checkable cases."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np

from eit import layered_medium as lm
from eit import pulse_propagation as pp


def assert_close(a, b, tol, msg):
    if not np.allclose(a, b, atol=tol, rtol=tol):
        raise AssertionError(f"{msg}: {a} vs {b}")
    print(f"PASS: {msg}")


def test_free_space_zero_thickness_is_identity():
    """Propagating through an empty layer list with source == load
    (both free space) must return the input waveform unchanged."""
    tau = 0.5e-9
    n = 2048
    fs = 200e9
    t, e = pp.launch_waveform(tau, n, fs)
    Y0 = lm.optical_admittance(1.0, 0.0, np.fft.rfftfreq(n, d=1 / fs))
    e_out = pp.propagate_through_stack(t, e, [], Y0, 1.0, 0.0)
    assert_close(e_out, e, 1e-6, "zero-thickness free-space-to-free-space propagation is identity")


def test_matched_uniform_medium_delays_without_reshaping():
    """A monocycle propagated through a lossless, non-dispersive
    uniform medium (no interfaces anywhere) must arrive with the same
    FWHM (no reshaping -- a lossless, non-dispersive medium cannot
    broaden a pulse) and a peak reduced only by geometric spreading,
    which this 1D plane-wave model does not include (so peak should be
    ~unchanged too, up to FFT/windowing numerical error)."""
    tau = 0.5e-9
    n = 4096
    fs = 200e9
    t, e = pp.launch_waveform(tau, n, fs, t0_frac=0.1)
    eps_r, sigma = 9.0, 0.0  # lossless, n=3
    freqs = np.fft.rfftfreq(n, d=1 / fs)
    Y = lm.optical_admittance(eps_r, sigma, freqs)
    layers = [(eps_r, sigma, 0.02)]
    e_out = pp.propagate_through_stack(t, e, layers, Y, eps_r, sigma)
    _, fwhm_in = pp.pulse_metrics(t, e)
    _, fwhm_out = pp.pulse_metrics(t, e_out)
    assert_close(fwhm_out, fwhm_in, 0.05 * fwhm_in, "lossless non-dispersive medium does not broaden pulse FWHM")


def test_lossy_medium_attenuates_peak():
    """A lossy medium must reduce peak envelope amplitude relative to
    an otherwise-identical lossless medium at the same depth."""
    tau = 0.5e-9
    n = 4096
    fs = 200e9
    t, e = pp.launch_waveform(tau, n, fs, t0_frac=0.1)
    eps_r = 50.0
    freqs = np.fft.rfftfreq(n, d=1 / fs)
    layers_lossless = [(eps_r, 0.0, 0.03)]
    layers_lossy = [(eps_r, 1.5, 0.03)]
    Y_lossless = lm.optical_admittance(eps_r, 0.0, freqs)
    Y_lossy = lm.optical_admittance(eps_r, 1.5, freqs)
    e_lossless = pp.propagate_through_stack(t, e, layers_lossless, Y_lossless, eps_r, 0.0)
    e_lossy = pp.propagate_through_stack(t, e, layers_lossy, Y_lossy, eps_r, 1.5)
    peak_lossless, _ = pp.pulse_metrics(t, e_lossless)
    peak_lossy, _ = pp.pulse_metrics(t, e_lossy)
    assert peak_lossy < peak_lossless, f"lossy peak {peak_lossy} should be < lossless peak {peak_lossless}"
    print(f"PASS: lossy medium attenuates more than lossless at same depth ({peak_lossy:.4g} < {peak_lossless:.4g})")


if __name__ == "__main__":
    test_free_space_zero_thickness_is_identity()
    test_matched_uniform_medium_delays_without_reshaping()
    test_lossy_medium_attenuates_peak()
    print("\nAll tests passed.")
