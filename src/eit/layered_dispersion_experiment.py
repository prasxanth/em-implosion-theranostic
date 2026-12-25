"""V1: does a layered skin/fat/muscle stack measurably disperse and
attenuate a nanosecond pulse by the time it reaches representative
target depths? (H1)

Tissue dielectric values are representative, frequency-independent
approximations in the ~0.5-5 GHz range this monocycle's spectrum
occupies (loosely consistent with the well-known Gabriel et al. 1996
tissue-dielectric-properties tables at ~1 GHz) -- NOT patient-specific
and NOT a full Debye-relaxation frequency model. This is a modeling
simplification, recorded as a caveat, not a biological measurement.
"""

import numpy as np

from . import layered_medium as lm
from . import pulse_propagation as pp

# Representative tissue properties: (eps_r, sigma [S/m])
SKIN = (40.0, 0.7)
FAT = (5.5, 0.05)
MUSCLE = (50.0, 1.5)

SKIN_THICKNESS_M = 0.002
FAT_THICKNESS_M = 0.008

TAU_S = 0.5e-9  # ~0.5 ns monocycle, representative of Baum's nanosecond-pulse regime
N_SAMPLES = 8192
SAMPLE_RATE_HZ = 200e9  # 200 GSa/s -> 100 GHz Nyquist, well above the monocycle's content

DEPTHS_M = [0.02, 0.03, 0.04, 0.05, 0.06]  # 2-6 cm total depth from skin surface


def build_stack(total_depth_m):
    """skin + fat + a variable-thickness muscle layer reaching total_depth_m,
    with a matched semi-infinite muscle substrate beyond that (so the
    evaluation point itself introduces no reflection artifact)."""
    muscle_thickness = total_depth_m - SKIN_THICKNESS_M - FAT_THICKNESS_M
    if muscle_thickness <= 0:
        raise ValueError("total_depth_m must exceed skin+fat thickness")
    layers = [
        (SKIN[0], SKIN[1], SKIN_THICKNESS_M),
        (FAT[0], FAT[1], FAT_THICKNESS_M),
        (MUSCLE[0], MUSCLE[1], muscle_thickness),
    ]
    return layers


def run():
    t, e_launch = pp.launch_waveform(TAU_S, N_SAMPLES, SAMPLE_RATE_HZ, t0_frac=0.1)
    peak_launch, fwhm_launch = pp.pulse_metrics(t, e_launch)

    freqs = np.fft.rfftfreq(N_SAMPLES, d=1 / SAMPLE_RATE_HZ)
    Y_source = lm.optical_admittance(1.0, 0.0, freqs)  # launched from free space / aperture

    print(f"{'depth (cm)':>10} | {'peak ratio':>12} | {'FWHM ratio':>12} | {'FWHM (ns)':>10}")
    print("-" * 52)
    results = []
    for depth in DEPTHS_M:
        layers = build_stack(depth)
        e_out = pp.propagate_through_stack(t, e_launch, layers, Y_source, MUSCLE[0], MUSCLE[1])
        peak_out, fwhm_out = pp.pulse_metrics(t, e_out)
        peak_ratio = peak_out / peak_launch
        fwhm_ratio = fwhm_out / fwhm_launch
        results.append((depth, peak_ratio, fwhm_ratio, fwhm_out))
        print(f"{depth*100:>10.1f} | {peak_ratio:>12.4e} | {fwhm_ratio:>12.3f} | {fwhm_out*1e9:>10.3f}")

    return results


if __name__ == "__main__":
    run()
