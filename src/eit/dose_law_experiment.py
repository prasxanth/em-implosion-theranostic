"""V5: H5 -- does the E*tau*sqrt(N) dose-scaling law (Baum's BeN 2)
stay self-consistent when evaluated on the waveform actually arriving
at depth, rather than the launched waveform, under the attenuation
and dispersion this project's model introduces?

This is a MODEL-CONSISTENCY check only: it asks whether the dose
metric stays finite, positive, and behaves monotonically the way a
dose law should as model parameters vary. It is NOT a claim about
biological dose-response, which is BeN 2's own empirical content, not
reproduced or tested here.

Dose metric: D(depth, tau, N) = peak_field_at_depth(depth, tau) * tau
* sqrt(N), using the post-propagation Hilbert-envelope peak field (so
it reflects what actually reaches the target, consistent with V1's
finding that attenuation dominates at these depths/pulse widths) and
N identical pulses delivered at that depth.

Two checks:
  1. Self-consistency sweep: is D finite, positive, strictly
     increasing in N (trivially, by construction, via sqrt(N) -- the
     real check is that nothing underflows/NaNs when compounded with
     the channel model) and strictly decreasing in depth at fixed
     tau/N (since V1 found attenuation dominates and is monotonic in
     depth)?
  2. A concrete link to V2/V4: since the dose law is about the field
     actually delivered at depth (receiver-side), any transmit
     strategy that raises the delivered peak field (time-reversal,
     the lens, or both -- V2/V4) should proportionally reduce the
     number of pulses N needed to reach the same target dose. Checked
     directly: N_required = (D_target / (peak_field*tau))^2 for the
     naive, time-reversal, lens, and combined cases at tau=0.1 ns.
"""

import numpy as np

from . import layered_medium as lm
from . import pulse_propagation as pp
from . import time_reversal as tr
from .layered_dispersion_experiment import build_stack, MUSCLE, DEPTHS_M
from .graded_lens import graded_lens_layers

N_SAMPLES = 16384
SAMPLE_RATE_HZ = 2000e9
TAUS_S = [0.5e-9, 0.1e-9]
N_PULSES = [1, 4, 16, 64]

N_LENS_LAYERS = 8
LENS_THICKNESS_M = 0.005


def peak_field_at_depth(depth_m, tau_s, layers_override=None, transmit_waveform=None):
    t, e0 = pp.launch_waveform(tau_s, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.3)
    dt = t[1] - t[0]
    layers = layers_override if layers_override is not None else build_stack(depth_m)
    Y_source = lm.optical_admittance(1.0, 0.0, np.fft.rfftfreq(N_SAMPLES, d=dt))
    e_in = e0 if transmit_waveform is None else transmit_waveform
    e_out = pp.propagate_through_stack(t, e_in, layers, Y_source, MUSCLE[0], MUSCLE[1])
    return np.max(pp.hilbert_envelope(e_out))


def dose(peak_field, tau_s, n_pulses):
    return peak_field * tau_s * np.sqrt(n_pulses)


def run_consistency_sweep():
    print("Self-consistency sweep: D(depth, tau, N) = peak_field * tau * sqrt(N)")
    print(f"{'depth(cm)':>9} | {'tau(ns)':>8} | {'N':>4} | {'peak field':>12} | {'dose':>12} | finite/positive?")
    print("-" * 80)
    ok = True
    prev_dose_by_tau_N = {}
    for tau in TAUS_S:
        for depth in DEPTHS_M:
            peak = peak_field_at_depth(depth, tau)
            for n in N_PULSES:
                d = dose(peak, tau, n)
                is_ok = np.isfinite(d) and d > 0
                ok = ok and is_ok
                print(f"{depth*100:>9.1f} | {tau*1e9:>8.3f} | {n:>4d} | {peak:>12.4e} | {d:>12.4e} | {is_ok}")
            # monotonic-in-depth check (at fixed tau, N=1)
    print()
    print("Monotonicity in depth (fixed tau, N=1), should strictly decrease:")
    for tau in TAUS_S:
        doses_by_depth = [dose(peak_field_at_depth(depth, tau), tau, 1) for depth in DEPTHS_M]
        strictly_decreasing = all(doses_by_depth[i] > doses_by_depth[i + 1] for i in range(len(doses_by_depth) - 1))
        print(f"  tau={tau*1e9:.3f}ns: {['%.4e' % x for x in doses_by_depth]} -> strictly decreasing: {strictly_decreasing}")
        ok = ok and strictly_decreasing
    print()
    print("Monotonicity in N (fixed depth/tau), should strictly increase:")
    depth0 = DEPTHS_M[0]
    for tau in TAUS_S:
        peak = peak_field_at_depth(depth0, tau)
        doses_by_n = [dose(peak, tau, n) for n in N_PULSES]
        strictly_increasing = all(doses_by_n[i] < doses_by_n[i + 1] for i in range(len(doses_by_n) - 1))
        print(f"  tau={tau*1e9:.3f}ns: {['%.4e' % x for x in doses_by_n]} -> strictly increasing: {strictly_increasing}")
        ok = ok and strictly_increasing
    return ok


def run_pulse_count_reduction(depth_m=0.04, tau_s=0.1e-9):
    """How many pulses N are needed to reach the SAME target dose,
    for naive vs. time-reversal vs. lens vs. combined delivery?
    Target dose = the naive single-pulse (N=1) dose at this depth/tau."""
    t, e0 = pp.launch_waveform(tau_s, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.3)
    dt = t[1] - t[0]
    freqs = np.fft.rfftfreq(N_SAMPLES, d=dt)
    Y_source = lm.optical_admittance(1.0, 0.0, freqs)
    E0_f = np.fft.rfft(e0)
    naive_energy = tr.time_domain_energy(e0, dt)

    tissue_layers = build_stack(depth_m)
    lens_layers = graded_lens_layers(N_LENS_LAYERS, LENS_THICKNESS_M, 1.0, tissue_layers[0][0])
    combined_layers = lens_layers + tissue_layers

    peak_naive = peak_field_at_depth(depth_m, tau_s, layers_override=tissue_layers)
    target_dose = dose(peak_naive, tau_s, 1)

    T_tissue = lm.stack_transmission(tissue_layers, freqs, Y_source,
                                      lm.optical_admittance(MUSCLE[0], MUSCLE[1], freqs))
    X_tr = tr.matched_filter_spectrum(E0_f, T_tissue)
    x_tr = tr.normalize_to_energy(np.fft.irfft(X_tr, n=N_SAMPLES), naive_energy, dt)
    peak_tr = peak_field_at_depth(depth_m, tau_s, layers_override=tissue_layers, transmit_waveform=x_tr)

    peak_lens = peak_field_at_depth(depth_m, tau_s, layers_override=combined_layers)

    T_full = lm.stack_transmission(combined_layers, freqs, Y_source,
                                    lm.optical_admittance(MUSCLE[0], MUSCLE[1], freqs))
    X_combined = tr.matched_filter_spectrum(E0_f, T_full)
    x_combined = tr.normalize_to_energy(np.fft.irfft(X_combined, n=N_SAMPLES), naive_energy, dt)
    peak_combined = peak_field_at_depth(depth_m, tau_s, layers_override=combined_layers, transmit_waveform=x_combined)

    def n_required(peak_field):
        return (target_dose / (peak_field * tau_s)) ** 2

    print(f"\nPulse-count reduction to reach the naive N=1 dose target, at depth={depth_m*100:.0f}cm, tau={tau_s*1e9:.2f}ns:")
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
    ok = run_consistency_sweep()
    reduction = run_pulse_count_reduction()
    print(f"\nAll consistency checks passed: {ok}")
    return ok, reduction


if __name__ == "__main__":
    run()
