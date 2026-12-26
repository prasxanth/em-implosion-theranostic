"""V7: H7 -- rerun V2 (time-reversal), V3 (feasibility bound), V4
(lens interaction), and V5 (dose/pulse-count) under the Debye-
relaxation tissue model from V6, instead of the flat (frequency-
independent) tissue approximation they were originally derived
against.

V6 found that flat model significantly understates real dispersion
at the pulse widths V2-V5 actually used (2.7-14.5x more FWHM
broadening at tau=0.1-0.02 ns than the flat model implied). This
script does not re-derive new experiment designs: it reruns the
SAME comparisons V2-V5 made, swapping only the channel model, so any
difference in the numbers is attributable to the tissue model
refinement alone, not to a change in methodology.
"""

import numpy as np

from . import layered_medium as lm
from . import pulse_propagation as pp
from . import time_reversal as tr
from . import debye_tissue as dt
from .debye_dispersion_experiment import build_debye_stack, DEPTHS_M
from .graded_lens import graded_lens_layers

N_SAMPLES = 16384
SAMPLE_RATE_HZ = 2000e9
TAUS_S = [0.5e-9, 0.3e-9, 0.2e-9, 0.1e-9, 0.05e-9, 0.02e-9]
WIENER_EPS_FRAC = 1e-4

N_LENS_LAYERS = 8
LENS_THICKNESS_M = 0.005


def _source_and_load(freqs, depth_m):
    Y_source = lm.optical_admittance(1.0, 0.0, freqs)
    layers = build_debye_stack(depth_m, freqs)
    muscle_eps_eff, muscle_sigma_eff = dt.debye_eps_r_sigma_eff(**dt.MUSCLE_DEBYE, f_hz=freqs)
    Y_load = lm.optical_admittance(muscle_eps_eff, muscle_sigma_eff, freqs)
    return layers, Y_source, Y_load, muscle_eps_eff, muscle_sigma_eff


def peak_envelope_amplitude(x):
    return np.max(pp.hilbert_envelope(x))


# ---- V2 rerun: matched-filter / Wiener pre-compensation sweep ----

def rerun_v2_one(depth_m, tau_s):
    t, e0 = pp.launch_waveform(tau_s, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.3)
    dt_step = t[1] - t[0]
    freqs = np.fft.rfftfreq(N_SAMPLES, d=dt_step)
    layers, Y_source, Y_load, m_eps, m_sig = _source_and_load(freqs, depth_m)
    E0_f = np.fft.rfft(e0)
    naive_energy = tr.time_domain_energy(e0, dt_step)

    def propagate(e):
        return pp.propagate_through_stack(t, e, layers, Y_source, m_eps, m_sig)

    e_out_naive = propagate(e0)
    peak_naive, fwhm_naive = pp.pulse_metrics(t, e_out_naive)

    T_f = lm.stack_transmission(layers, freqs, Y_source, Y_load)

    X_mf = tr.matched_filter_spectrum(E0_f, T_f)
    x_mf = tr.normalize_to_energy(np.fft.irfft(X_mf, n=N_SAMPLES), naive_energy, dt_step)
    e_out_mf = propagate(x_mf)
    peak_mf, fwhm_mf = pp.pulse_metrics(t, e_out_mf)

    max_T2 = np.max(np.abs(T_f) ** 2)
    X_w = tr.wiener_inverse_spectrum(E0_f, T_f, WIENER_EPS_FRAC * max_T2)
    x_w = tr.normalize_to_energy(np.fft.irfft(X_w, n=N_SAMPLES), naive_energy, dt_step)
    e_out_w = propagate(x_w)
    peak_w, fwhm_w = pp.pulse_metrics(t, e_out_w)

    return {
        "peak_ratio_mf": peak_mf / peak_naive,
        "fwhm_ratio_mf": fwhm_mf / fwhm_naive,
        "peak_ratio_wiener": peak_w / peak_naive,
        "fwhm_ratio_wiener": fwhm_w / fwhm_naive,
    }


def rerun_v2():
    print("V2 rerun (Debye tissue model): matched-filter / Wiener pre-compensation")
    print(f"{'depth':>7} | {'tau (ns)':>9} | {'mf peak/naive':>14} | {'mf FWHM/naive':>14} | "
          f"{'wiener peak/naive':>18} | {'wiener FWHM/naive':>18}")
    print("-" * 95)
    results = {}
    for depth in [0.03, 0.04, 0.05]:
        for tau in TAUS_S:
            r = rerun_v2_one(depth, tau)
            results[(depth, tau)] = r
            print(f"{depth*100:>5.0f}cm | {tau*1e9:>9.3f} | {r['peak_ratio_mf']:>14.4f} | "
                  f"{r['fwhm_ratio_mf']:>14.4f} | {r['peak_ratio_wiener']:>18.4f} | {r['fwhm_ratio_wiener']:>18.4f}")
    return results


# ---- V3 rerun: feasibility (crest factor / bandwidth) ----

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


def rerun_v3_one(depth_m, tau_s):
    t, e0 = pp.launch_waveform(tau_s, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.3)
    dt_step = t[1] - t[0]
    freqs = np.fft.rfftfreq(N_SAMPLES, d=dt_step)
    layers, Y_source, Y_load, m_eps, m_sig = _source_and_load(freqs, depth_m)
    E0_f = np.fft.rfft(e0)
    naive_energy = tr.time_domain_energy(e0, dt_step)

    crest_naive = crest_factor(e0)
    bw_naive = occupied_bandwidth_hz(freqs, np.abs(E0_f) ** 2)

    T_f = lm.stack_transmission(layers, freqs, Y_source, Y_load)
    X_mf = tr.matched_filter_spectrum(E0_f, T_f)
    x_mf = tr.normalize_to_energy(np.fft.irfft(X_mf, n=N_SAMPLES), naive_energy, dt_step)
    X_mf_norm = np.fft.rfft(x_mf)
    crest_mf = crest_factor(x_mf)
    bw_mf = occupied_bandwidth_hz(freqs, np.abs(X_mf_norm) ** 2)

    return {
        "crest_ratio_mf": crest_mf / crest_naive,
        "bw_ratio_mf": bw_mf / bw_naive if bw_naive > 0 else np.nan,
    }


def rerun_v3():
    print("\nV3 rerun (Debye tissue model): matched-filter feasibility (crest factor / bandwidth)")
    print(f"{'depth':>7} | {'tau (ns)':>9} | {'mf crest/naive':>15} | {'mf BW/naive':>12}")
    print("-" * 55)
    results = {}
    for depth in [0.03, 0.04, 0.05]:
        for tau in TAUS_S:
            r = rerun_v3_one(depth, tau)
            results[(depth, tau)] = r
            print(f"{depth*100:>5.0f}cm | {tau*1e9:>9.3f} | {r['crest_ratio_mf']:>15.3f} | {r['bw_ratio_mf']:>12.3f}")
    return results


# ---- V4 rerun: lens vs. time-reversal interaction ----

def rerun_v4_one(depth_m, tau_s):
    t, e0 = pp.launch_waveform(tau_s, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.3)
    dt_step = t[1] - t[0]
    freqs = np.fft.rfftfreq(N_SAMPLES, d=dt_step)
    tissue_layers, Y_source, Y_load, m_eps, m_sig = _source_and_load(freqs, depth_m)
    E0_f = np.fft.rfft(e0)
    naive_energy = tr.time_domain_energy(e0, dt_step)

    lens_layers = graded_lens_layers(N_LENS_LAYERS, LENS_THICKNESS_M, 1.0, dt.SKIN_DEBYE["eps_static"])
    combined_layers = lens_layers + tissue_layers

    def propagate(layers, e):
        return pp.propagate_through_stack(t, e, layers, Y_source, m_eps, m_sig)

    e_A = propagate(tissue_layers, e0)
    peak_A, fwhm_A = pp.pulse_metrics(t, e_A)

    e_B = propagate(combined_layers, e0)
    peak_B, fwhm_B = pp.pulse_metrics(t, e_B)

    T_tissue = lm.stack_transmission(tissue_layers, freqs, Y_source, Y_load)
    X_C = tr.matched_filter_spectrum(E0_f, T_tissue)
    x_C = tr.normalize_to_energy(np.fft.irfft(X_C, n=N_SAMPLES), naive_energy, dt_step)
    e_C = propagate(tissue_layers, x_C)
    peak_C, fwhm_C = pp.pulse_metrics(t, e_C)

    e_D = propagate(combined_layers, x_C)
    peak_D, fwhm_D = pp.pulse_metrics(t, e_D)

    T_full = lm.stack_transmission(combined_layers, freqs, Y_source, Y_load)
    X_E = tr.matched_filter_spectrum(E0_f, T_full)
    x_E = tr.normalize_to_energy(np.fft.irfft(X_E, n=N_SAMPLES), naive_energy, dt_step)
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


def rerun_v4():
    print("\nV4 rerun (Debye tissue model): lens vs. time-reversal interaction")
    print(f"{'depth':>6} | {'tau(ns)':>8} | {'lens gain':>9} | {'TR gain':>8} | "
          f"{'predicted':>9} | {'stacked':>8} | {'reopt':>8} | {'stacked FWHM':>12} | {'reopt FWHM':>10}")
    print("-" * 100)
    results = {}
    for depth in [0.03, 0.04, 0.05]:
        for tau in [0.5e-9, 0.1e-9]:
            r = rerun_v4_one(depth, tau)
            results[(depth, tau)] = r
            print(f"{depth*100:>4.0f}cm | {tau*1e9:>8.3f} | {r['lens_gain']:>9.3f} | "
                  f"{r['tr_gain']:>8.3f} | {r['product_predicted']:>9.3f} | "
                  f"{r['stacked_gain']:>8.3f} | {r['reoptimized_gain']:>8.3f} | "
                  f"{r['fwhm_ratio_stacked']:>12.3f} | {r['fwhm_ratio_reoptimized']:>10.3f}")
    return results


# ---- V5 rerun: dose / pulse-count reduction ----

def dose(peak_field, tau_s, n_pulses):
    return peak_field * tau_s * np.sqrt(n_pulses)


def rerun_v5(depth_m=0.04, tau_s=0.1e-9):
    t, e0 = pp.launch_waveform(tau_s, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.3)
    dt_step = t[1] - t[0]
    freqs = np.fft.rfftfreq(N_SAMPLES, d=dt_step)
    tissue_layers, Y_source, Y_load, m_eps, m_sig = _source_and_load(freqs, depth_m)
    E0_f = np.fft.rfft(e0)
    naive_energy = tr.time_domain_energy(e0, dt_step)

    lens_layers = graded_lens_layers(N_LENS_LAYERS, LENS_THICKNESS_M, 1.0, dt.SKIN_DEBYE["eps_static"])
    combined_layers = lens_layers + tissue_layers

    def propagate(layers, e):
        return pp.propagate_through_stack(t, e, layers, Y_source, m_eps, m_sig)

    e_naive = propagate(tissue_layers, e0)
    peak_naive = peak_envelope_amplitude(e_naive)
    target_dose = dose(peak_naive, tau_s, 1)

    T_tissue = lm.stack_transmission(tissue_layers, freqs, Y_source, Y_load)
    X_tr = tr.matched_filter_spectrum(E0_f, T_tissue)
    x_tr = tr.normalize_to_energy(np.fft.irfft(X_tr, n=N_SAMPLES), naive_energy, dt_step)
    peak_tr = peak_envelope_amplitude(propagate(tissue_layers, x_tr))

    peak_lens = peak_envelope_amplitude(propagate(combined_layers, e0))

    T_full = lm.stack_transmission(combined_layers, freqs, Y_source, Y_load)
    X_combined = tr.matched_filter_spectrum(E0_f, T_full)
    x_combined = tr.normalize_to_energy(np.fft.irfft(X_combined, n=N_SAMPLES), naive_energy, dt_step)
    peak_combined = peak_envelope_amplitude(propagate(combined_layers, x_combined))

    def n_required(peak_field):
        return (target_dose / (peak_field * tau_s)) ** 2

    print(f"\nV5 rerun (Debye tissue model): pulse-count reduction at depth={depth_m*100:.0f}cm, tau={tau_s*1e9:.2f}ns")
    print(f"  naive:            peak_ratio=1.000, N_required={n_required(peak_naive):.3f}")
    print(f"  time-reversal:    peak_ratio={peak_tr/peak_naive:.3f}, N_required={n_required(peak_tr):.3f}")
    print(f"  lens only:        peak_ratio={peak_lens/peak_naive:.3f}, N_required={n_required(peak_lens):.3f}")
    print(f"  lens+TR combined: peak_ratio={peak_combined/peak_naive:.3f}, N_required={n_required(peak_combined):.3f}")
    return {
        "naive": n_required(peak_naive),
        "tr": n_required(peak_tr),
        "lens": n_required(peak_lens),
        "combined": n_required(peak_combined),
    }


def run():
    v2 = rerun_v2()
    v3 = rerun_v3()
    v4 = rerun_v4()
    v5 = rerun_v5()
    return v2, v3, v4, v5


if __name__ == "__main__":
    run()
