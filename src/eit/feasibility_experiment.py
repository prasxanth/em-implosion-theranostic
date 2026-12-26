"""V3 / H3: what does the pre-compensation found in V2 cost a real
solid-state pulser, in peak voltage and bandwidth, at the SAME transmit
energy as the naive pulse?

V2 showed that pre-compensation improves the received pulse at fixed
transmit energy. Energy alone is not what a pulser is limited by --
most solid-state pulsers (avalanche transistor stacks, SRD sharpeners,
photoconductive switches) are limited by PEAK VOLTAGE and RISE
TIME/BANDWIDTH, not by average or total energy. A waveform can carry
the same energy as another while demanding a much higher peak, which
is the real feasibility question this script checks:

  1. Crest factor (time-domain peak / RMS) of the transmit waveform,
     relative to the naive pulse -- a direct proxy for the peak
     voltage a pulser must supply at matched energy.
  2. Occupied bandwidth (frequencies carrying 99% of transmit energy)
     relative to the naive pulse -- a proxy for the rise time/
     switching speed a pulser needs.
  3. For Wiener deconvolution specifically: the largest per-frequency
     gain the filter applies relative to the naive spectrum's own
     peak, since |T|^2+eps can let 1/|T|^2 grow without the |T|<=1
     bound that keeps the matched-filter case in check.
"""

import numpy as np

from . import layered_medium as lm
from . import pulse_propagation as pp
from . import time_reversal as tr
from .layered_dispersion_experiment import build_stack, MUSCLE
from .time_reversal_focusing_experiment import N_SAMPLES, SAMPLE_RATE_HZ, DEPTHS_M, TAUS_S, WIENER_EPS_FRAC


def crest_factor(x):
    rms = np.sqrt(np.mean(np.abs(x) ** 2))
    return np.max(np.abs(x)) / rms if rms > 0 else np.inf


def occupied_bandwidth_hz(freqs, spectrum_mag2, frac=0.99):
    total = np.sum(spectrum_mag2)
    if total == 0:
        return 0.0
    cumulative = np.cumsum(spectrum_mag2)
    idx = np.searchsorted(cumulative, frac * total)
    idx = min(idx, len(freqs) - 1)
    return freqs[idx]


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

    crest_naive = crest_factor(e0)
    bw_naive = occupied_bandwidth_hz(freqs, np.abs(E0_f) ** 2)

    X_mf = tr.matched_filter_spectrum(E0_f, T_f)
    x_mf = tr.normalize_to_energy(np.fft.irfft(X_mf, n=N_SAMPLES), naive_energy, dt)
    X_mf_norm = np.fft.rfft(x_mf)
    crest_mf = crest_factor(x_mf)
    bw_mf = occupied_bandwidth_hz(freqs, np.abs(X_mf_norm) ** 2)

    max_T2 = np.max(np.abs(T_f) ** 2)
    X_w = tr.wiener_inverse_spectrum(E0_f, T_f, WIENER_EPS_FRAC * max_T2)
    x_w = tr.normalize_to_energy(np.fft.irfft(X_w, n=N_SAMPLES), naive_energy, dt)
    X_w_norm = np.fft.rfft(x_w)
    crest_w = crest_factor(x_w)
    bw_w = occupied_bandwidth_hz(freqs, np.abs(X_w_norm) ** 2)

    # Per-frequency gain the Wiener filter applies relative to the
    # channel's own weakest attenuation -- the matched-filter case is
    # capped by |T|<=1 by construction, so no such check is needed there.
    nonzero = np.abs(E0_f) > 1e-12 * np.max(np.abs(E0_f))
    wiener_gain = np.abs(X_w_norm[nonzero]) / np.abs(E0_f[nonzero])
    max_wiener_gain = np.max(wiener_gain)

    return {
        "crest_ratio_mf": crest_mf / crest_naive,
        "bw_ratio_mf": bw_mf / bw_naive if bw_naive > 0 else np.nan,
        "crest_ratio_wiener": crest_w / crest_naive,
        "bw_ratio_wiener": bw_w / bw_naive if bw_naive > 0 else np.nan,
        "max_wiener_gain": max_wiener_gain,
    }


def run():
    print(f"{'depth':>7} | {'tau (ns)':>9} | {'mf crest/naive':>15} | {'mf BW/naive':>12} | "
          f"{'wien crest/naive':>17} | {'wien BW/naive':>14} | {'wien max gain':>14}")
    print("-" * 105)
    results = {}
    for depth in DEPTHS_M:
        for tau in TAUS_S:
            r = run_one(depth, tau)
            results[(depth, tau)] = r
            print(f"{depth*100:>5.0f}cm | {tau*1e9:>9.3f} | {r['crest_ratio_mf']:>15.3f} | "
                  f"{r['bw_ratio_mf']:>12.3f} | {r['crest_ratio_wiener']:>17.3f} | "
                  f"{r['bw_ratio_wiener']:>14.3f} | {r['max_wiener_gain']:>14.3f}")
    return results


if __name__ == "__main__":
    run()
