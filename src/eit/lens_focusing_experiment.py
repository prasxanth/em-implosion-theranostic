"""V4: H4 -- is a graded-permittivity coupling lens independent of,
additive with, or in conflict with time-reversal pre-compensation?

Four variants are compared, all at matched transmit energy, for each
(depth, tau):
  A. naive pulse, no lens -- the V1/V2 baseline channel (tissue only).
  B. naive pulse, with lens -- isolates the lens's own coupling-
     efficiency benefit.
  C. matched-filter pre-compensation, no lens -- isolates time-
     reversal's own benefit (recomputes V2's result for this exact
     depth/tau as a consistency check).
  D. matched-filter pre-compensation (designed against the TISSUE-ONLY
     channel, i.e. not re-optimized for the lens) + lens -- the
     "just stack both techniques" case: does adding the lens on top
     of an off-the-shelf time-reversal design still help, or does it
     interfere?
  E. matched-filter pre-compensation designed against the FULL
     lens+tissue channel + lens -- the "re-optimize for the actual
     channel" case, an upper bound on what combining both can buy.

If gains multiply (B/A * C/A ~= D/A), the two techniques are additive
and independent. If D/A is much less than that product, the lens and
an off-the-shelf time-reversal design interfere with each other. E/A
vs D/A shows how much is left on the table by not re-optimizing the
pre-compensation for the lens's own frequency response.
"""

import numpy as np

from . import layered_medium as lm
from . import pulse_propagation as pp
from . import time_reversal as tr
from .layered_dispersion_experiment import build_stack, MUSCLE
from .graded_lens import graded_lens_layers

N_SAMPLES = 16384
SAMPLE_RATE_HZ = 2000e9
DEPTHS_M = [0.03, 0.04, 0.05]
TAUS_S = [0.5e-9, 0.1e-9]  # the "flat-channel" and "real-benefit" cases from V2

N_LENS_LAYERS = 8
LENS_THICKNESS_M = 0.005  # 5 mm idealized graded coupling lens


def peak_envelope_amplitude(x):
    return np.max(pp.hilbert_envelope(x))


def run_one(depth_m, tau_s):
    t, e0 = pp.launch_waveform(tau_s, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.3)
    dt = t[1] - t[0]
    freqs = np.fft.rfftfreq(N_SAMPLES, d=dt)
    Y_source = lm.optical_admittance(1.0, 0.0, freqs)
    E0_f = np.fft.rfft(e0)
    naive_energy = tr.time_domain_energy(e0, dt)

    tissue_layers = build_stack(depth_m)
    lens_layers = graded_lens_layers(N_LENS_LAYERS, LENS_THICKNESS_M, 1.0, tissue_layers[0][0])
    combined_layers = lens_layers + tissue_layers

    def propagate(layers, e):
        return pp.propagate_through_stack(t, e, layers, Y_source, MUSCLE[0], MUSCLE[1])

    # A: naive, no lens
    e_A = propagate(tissue_layers, e0)
    peak_A, fwhm_A = pp.pulse_metrics(t, e_A)

    # B: naive, with lens
    e_B = propagate(combined_layers, e0)
    peak_B, fwhm_B = pp.pulse_metrics(t, e_B)

    # C: matched-filter vs tissue-only channel, no lens
    T_tissue = lm.stack_transmission(tissue_layers, freqs, Y_source,
                                      lm.optical_admittance(MUSCLE[0], MUSCLE[1], freqs))
    X_C = tr.matched_filter_spectrum(E0_f, T_tissue)
    x_C = tr.normalize_to_energy(np.fft.irfft(X_C, n=N_SAMPLES), naive_energy, dt)
    e_C = propagate(tissue_layers, x_C)
    peak_C, fwhm_C = pp.pulse_metrics(t, e_C)

    # D: matched-filter vs tissue-only channel (off-the-shelf, not
    # re-optimized), propagated through lens+tissue
    e_D = propagate(combined_layers, x_C)
    peak_D, fwhm_D = pp.pulse_metrics(t, e_D)

    # E: matched-filter vs the FULL lens+tissue channel, propagated
    # through lens+tissue -- the re-optimized upper bound
    T_full = lm.stack_transmission(combined_layers, freqs, Y_source,
                                    lm.optical_admittance(MUSCLE[0], MUSCLE[1], freqs))
    X_E = tr.matched_filter_spectrum(E0_f, T_full)
    x_E = tr.normalize_to_energy(np.fft.irfft(X_E, n=N_SAMPLES), naive_energy, dt)
    e_E = propagate(combined_layers, x_E)
    peak_E, fwhm_E = pp.pulse_metrics(t, e_E)

    return {
        "lens_gain": peak_B / peak_A,
        "tr_gain": peak_C / peak_A,
        "product_predicted": (peak_B / peak_A) * (peak_C / peak_A),
        "stacked_gain": peak_D / peak_A,
        "reoptimized_gain": peak_E / peak_A,
        "fwhm_ratio_stacked": fwhm_D / fwhm_A,
        "fwhm_ratio_reoptimized": fwhm_E / fwhm_A,
    }


def run():
    print(f"{'depth':>6} | {'tau(ns)':>8} | {'lens gain':>9} | {'TR gain':>8} | "
          f"{'predicted':>9} | {'stacked':>8} | {'reopt':>8} | {'stacked FWHM':>12} | {'reopt FWHM':>10}")
    print("-" * 100)
    results = {}
    for depth in DEPTHS_M:
        for tau in TAUS_S:
            r = run_one(depth, tau)
            results[(depth, tau)] = r
            print(f"{depth*100:>4.0f}cm | {tau*1e9:>8.3f} | {r['lens_gain']:>9.3f} | "
                  f"{r['tr_gain']:>8.3f} | {r['product_predicted']:>9.3f} | "
                  f"{r['stacked_gain']:>8.3f} | {r['reoptimized_gain']:>8.3f} | "
                  f"{r['fwhm_ratio_stacked']:>12.3f} | {r['fwhm_ratio_reoptimized']:>10.3f}")
    return results


if __name__ == "__main__":
    run()
