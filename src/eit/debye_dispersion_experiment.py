"""V6: H6 -- does V1's attenuation/dispersion finding hold once the
frequency-independent tissue approximation (flat eps_r, sigma) used
throughout V1-V5 is replaced by the single-pole Debye tissue model in
debye_tissue.py?

Reruns the same comparison V1 made (peak field drop and FWHM
broadening vs. depth, relative to the launched pulse), but now across
ALL the pulse widths V1-V5 actually used (0.5 ns through 0.02 ns),
since the Debye model's dispersion sits mostly above ~10 GHz -- right
where V2-V5's shorter pulses live, and well above the 0.5 ns pulse
V1 itself originally tested.
"""

import numpy as np

from . import layered_medium as lm
from . import pulse_propagation as pp
from . import debye_tissue as dt

SKIN_THICKNESS_M = 0.002
FAT_THICKNESS_M = 0.008
N_SAMPLES = 16384
SAMPLE_RATE_HZ = 2000e9
DEPTHS_M = [0.02, 0.03, 0.04, 0.05, 0.06]
TAUS_S = [0.5e-9, 0.3e-9, 0.2e-9, 0.1e-9, 0.05e-9, 0.02e-9]


def build_debye_stack(total_depth_m, f_hz):
    muscle_thickness = total_depth_m - SKIN_THICKNESS_M - FAT_THICKNESS_M
    if muscle_thickness <= 0:
        raise ValueError("total_depth_m must exceed skin+fat thickness")
    return [
        dt.debye_layer(dt.SKIN_DEBYE, SKIN_THICKNESS_M, f_hz),
        dt.debye_layer(dt.FAT_DEBYE, FAT_THICKNESS_M, f_hz),
        dt.debye_layer(dt.MUSCLE_DEBYE, muscle_thickness, f_hz),
    ]


def run_one(depth_m, tau_s):
    t, e_launch = pp.launch_waveform(tau_s, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.2)
    dt_step = t[1] - t[0]
    freqs = np.fft.rfftfreq(N_SAMPLES, d=dt_step)
    Y_source = lm.optical_admittance(1.0, 0.0, freqs)
    peak_launch, fwhm_launch = pp.pulse_metrics(t, e_launch)

    layers = build_debye_stack(depth_m, freqs)
    muscle_eps_eff, muscle_sigma_eff = dt.debye_eps_r_sigma_eff(**dt.MUSCLE_DEBYE, f_hz=freqs)
    E_in = np.fft.rfft(e_launch)
    Y_load = lm.optical_admittance(muscle_eps_eff, muscle_sigma_eff, freqs)
    t_coef = lm.stack_transmission(layers, freqs, Y_source, Y_load)
    e_out = np.fft.irfft(E_in * t_coef, n=N_SAMPLES)
    peak_out, fwhm_out = pp.pulse_metrics(t, e_out)

    return peak_out / peak_launch, fwhm_out / fwhm_launch


def run():
    print(f"{'tau(ns)':>8} | {'depth(cm)':>9} | {'peak ratio':>12} | {'FWHM ratio':>12}")
    print("-" * 50)
    results = {}
    for tau in TAUS_S:
        for depth in DEPTHS_M:
            peak_ratio, fwhm_ratio = run_one(depth, tau)
            results[(tau, depth)] = (peak_ratio, fwhm_ratio)
            print(f"{tau*1e9:>8.3f} | {depth*100:>9.1f} | {peak_ratio:>12.4e} | {fwhm_ratio:>12.3f}")
    return results


if __name__ == "__main__":
    run()
