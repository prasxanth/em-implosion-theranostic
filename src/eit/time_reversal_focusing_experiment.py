"""V2: does time-reversal pre-compensation recover a sharper, stronger
focus at depth than the naive launched pulse, at MATCHED transmit
energy? (H2)

First pass at the project's default 0.5 ns pulse showed almost no
benefit (<1%) -- which V1 explains: that pulse's bandwidth sits where
this channel's loss is nearly frequency-flat, leaving little
spectral non-uniformity for pre-compensation to exploit. This script
instead sweeps pulse width tau, at fixed depth, to test whether a
wider-bandwidth (shorter) pulse -- which samples more of the
channel's frequency-dependent loss -- gives pre-compensation
something real to work with.

Two transmit strategies compared, both at matched transmit energy:
  - matched-filter time-reversal (E0*conj(T)): provably the strategy
    that maximizes RECEIVED PEAK AMPLITUDE for a fixed transmit
    energy in a linear channel -- bounded gain by construction.
  - regularized inverse / deconvolution (E0*conj(T)/(|T|^2+eps)):
    optimizes for WAVEFORM SHAPE recovery, a different objective --
    included to show the two are not interchangeable.
"""

import numpy as np

from . import layered_medium as lm
from . import pulse_propagation as pp
from . import time_reversal as tr
from .layered_dispersion_experiment import build_stack, MUSCLE

N_SAMPLES = 16384
SAMPLE_RATE_HZ = 2000e9  # 2 THz Nyquist -- resolves the shortest tau tested
DEPTHS_M = [0.03, 0.04, 0.05]
TAUS_S = [0.5e-9, 0.3e-9, 0.2e-9, 0.1e-9, 0.05e-9, 0.02e-9]
WIENER_EPS_FRAC = 1e-4  # representative deconvolution regularization, for comparison only


def peak_envelope_amplitude(x):
    return np.max(pp.hilbert_envelope(x))


def run_one(depth_m, tau_s):
    t, e0 = pp.launch_waveform(tau_s, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.3)
    dt = t[1] - t[0]
    freqs = np.fft.rfftfreq(N_SAMPLES, d=dt)
    Y_source = lm.optical_admittance(1.0, 0.0, freqs)
    E0_f = np.fft.rfft(e0)

    layers = build_stack(depth_m)
    Y_load = lm.optical_admittance(MUSCLE[0], MUSCLE[1], freqs)
    T_f = lm.stack_transmission(layers, freqs, Y_source, Y_load)
    naive_energy = tr.time_domain_energy(e0, dt)

    e_out_naive = pp.propagate_through_stack(t, e0, layers, Y_source, MUSCLE[0], MUSCLE[1])
    peak_naive, fwhm_naive = pp.pulse_metrics(t, e_out_naive)

    X_mf = tr.matched_filter_spectrum(E0_f, T_f)
    x_mf = tr.normalize_to_energy(np.fft.irfft(X_mf, n=N_SAMPLES), naive_energy, dt)
    e_out_mf = pp.propagate_through_stack(t, x_mf, layers, Y_source, MUSCLE[0], MUSCLE[1])
    peak_mf, fwhm_mf = pp.pulse_metrics(t, e_out_mf)

    max_T2 = np.max(np.abs(T_f) ** 2)
    X_w = tr.wiener_inverse_spectrum(E0_f, T_f, WIENER_EPS_FRAC * max_T2)
    x_w = tr.normalize_to_energy(np.fft.irfft(X_w, n=N_SAMPLES), naive_energy, dt)
    e_out_w = pp.propagate_through_stack(t, x_w, layers, Y_source, MUSCLE[0], MUSCLE[1])
    peak_w, fwhm_w = pp.pulse_metrics(t, e_out_w)

    return {
        "peak_ratio_mf": peak_mf / peak_naive,
        "fwhm_ratio_mf": fwhm_mf / fwhm_naive,
        "peak_ratio_wiener": peak_w / peak_naive,
        "fwhm_ratio_wiener": fwhm_w / fwhm_naive,
    }


def run():
    print(f"{'depth':>7} | {'tau (ns)':>9} | {'mf peak/naive':>14} | {'mf FWHM/naive':>14} | {'wiener peak/naive':>18} | {'wiener FWHM/naive':>18}")
    print("-" * 95)
    results = {}
    for depth in DEPTHS_M:
        for tau in TAUS_S:
            r = run_one(depth, tau)
            results[(depth, tau)] = r
            print(f"{depth*100:>5.0f}cm | {tau*1e9:>9.3f} | {r['peak_ratio_mf']:>14.4f} | "
                  f"{r['fwhm_ratio_mf']:>14.4f} | {r['peak_ratio_wiener']:>18.4f} | {r['fwhm_ratio_wiener']:>18.4f}")
    return results


if __name__ == "__main__":
    run()
