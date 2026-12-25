"""Propagate a nanosecond time-domain pulse through a layered-tissue
stack using layered_medium.py's frequency-domain transfer function.

Approach: FFT the launched E(t) waveform, multiply pointwise by the
stack's complex transmission coefficient t(f) (treating "depth d" as
the point where a layer stack of total thickness d ends and a
matched semi-infinite substrate of the same final-layer material
begins, so there is no reflection artifact from the evaluation point
itself), inverse-FFT back to time domain.
"""

import numpy as np

from . import layered_medium as lm


def gaussian_derivative_monocycle(t, t0, tau):
    """A common UWB "monocycle" pulse shape: the first derivative of a
    Gaussian. tau sets the pulse width (not literally the Gaussian's
    sigma; see PULSE_WIDTH_TO_SIGMA)."""
    sigma = tau / PULSE_WIDTH_TO_SIGMA
    x = (t - t0) / sigma
    return -(x / sigma) * np.exp(-0.5 * x ** 2)


PULSE_WIDTH_TO_SIGMA = 2.5  # empirical: makes tau roughly the full pulse duration


def launch_waveform(tau_s, n_samples, sample_rate_hz, t0_frac=0.2):
    """Build a sampled monocycle and its time axis.

    t0_frac: fraction of the total window at which the pulse peaks,
    leaving room before it for any acausal pre-compensation tail added
    later (time-reversal experiments) without wrapping.
    """
    dt = 1.0 / sample_rate_hz
    t = np.arange(n_samples) * dt
    t0 = t0_frac * n_samples * dt
    e = gaussian_derivative_monocycle(t, t0, tau_s)
    return t, e


def propagate_through_stack(t, e, layers, Y_source, substrate_eps_r, substrate_sigma):
    """FFT-domain propagation of e(t) through `layers` into a matched
    semi-infinite substrate (substrate_eps_r, substrate_sigma).

    Returns e_out(t), same time axis and length as the input.
    """
    n = len(t)
    dt = t[1] - t[0]
    freqs = np.fft.rfftfreq(n, d=dt)
    E_in = np.fft.rfft(e)
    Y_load = lm.optical_admittance(substrate_eps_r, substrate_sigma, freqs)
    Y_src_arr = Y_source * np.ones_like(freqs, dtype=complex) if np.isscalar(Y_source) else Y_source
    t_coef = lm.stack_transmission(layers, freqs, Y_src_arr, Y_load)
    E_out = E_in * t_coef
    e_out = np.fft.irfft(E_out, n=n)
    return e_out


def hilbert_envelope(x):
    """Analytic-signal envelope via FFT (no scipy dependency): zero out
    negative frequencies, double the positive ones, keep DC/Nyquist as-is."""
    n = len(x)
    X = np.fft.fft(x)
    h = np.zeros(n)
    if n % 2 == 0:
        h[0] = 1.0
        h[n // 2] = 1.0
        h[1:n // 2] = 2.0
    else:
        h[0] = 1.0
        h[1:(n + 1) // 2] = 2.0
    analytic = np.fft.ifft(X * h)
    return np.abs(analytic)


def pulse_metrics(t, e):
    """Peak envelope amplitude and full-width-at-half-max (FWHM) of the
    envelope, in the same time units as t."""
    env = hilbert_envelope(e)
    peak = np.max(env)
    half = peak / 2.0
    above = env >= half
    if not np.any(above):
        return peak, 0.0
    idx = np.where(above)[0]
    fwhm = (idx[-1] - idx[0] + 1) * (t[1] - t[0])
    return peak, fwhm
