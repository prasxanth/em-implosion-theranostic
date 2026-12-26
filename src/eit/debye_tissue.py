"""Frequency-dependent (Debye-relaxation) tissue dielectric model,
replacing V1-V5's frequency-independent (eps_r, sigma) approximation
-- the single caveat every prior entry in this project flagged.

Biological soft tissue's dielectric spectrum above ~1 GHz is
dominated by the "gamma dispersion": the relaxation of free (bulk)
water, a single-pole Debye process with a well-characterized
relaxation time (Gabriel, Lau & Gabriel, 1996; Grant et al.). This
module uses ONE Debye pole per tissue (plus a frequency-independent
ionic conductivity term for the low-frequency loss) as a tractable
middle ground between V1-V5's flat approximation and Gabriel et al.'s
full 4-Cole-Cole multi-pole fit -- a real improvement on the flagged
caveat, but still not that full multi-pole fit, which is recorded
below as this module's own caveat.

eps_complex(f) = EPS0*(eps_inf + delta_eps/(1 + j*omega*tau)) - j*sigma_static/omega

Parameters are chosen so that each tissue's eps_r(f) matches the
V1-V5 constant value at low frequency (<~1 GHz, where the old
approximation was always closest to correct) and disperses toward a
literature-typical eps_inf as frequency rises past the water
relaxation (tau ~ 7 ps at body temperature, i.e. a loss-tangent peak
around 1/(2*pi*tau) ~ 22.7 GHz) -- this is exactly the band V2-V5's
shorter pulses (tau=0.02-0.1 ns, i.e. ~5-50 GHz content) probe, so
this refinement is not a cosmetic change in that regime.
"""

import numpy as np

EPS0 = 8.8541878128e-12

# (eps_inf, eps_static, tau_relax_s, sigma_static_S_per_m)
# eps_static matches V1-V5's old constant eps_r (continuity at low
# frequency); eps_inf=4.0 (skin/muscle) and 3.0 (fat, lower water
# content) are literature-typical high-frequency limits for tissue
# (Gabriel et al. 1996); tau=7.0 ps is bulk water's Debye relaxation
# time at ~37C (Grant et al.); sigma_static reuses the old constant
# conductivity values (ionic conductivity disperses weakly over this
# band compared to the water dipole relaxation -- a standard
# simplification in this class of model, not unique to this project).
SKIN_DEBYE = dict(eps_inf=4.0, eps_static=40.0, tau_s=7.0e-12, sigma_static=0.7)
FAT_DEBYE = dict(eps_inf=3.0, eps_static=5.5, tau_s=7.0e-12, sigma_static=0.05)
MUSCLE_DEBYE = dict(eps_inf=4.0, eps_static=50.0, tau_s=7.0e-12, sigma_static=1.5)


def debye_complex_permittivity(eps_inf, eps_static, tau_s, sigma_static, f_hz):
    """eps_complex(f), time convention exp(+j*omega*t) (matches
    layered_medium.complex_permittivity's convention)."""
    omega = 2.0 * np.pi * f_hz
    delta_eps = eps_static - eps_inf
    debye_term = eps_inf + delta_eps / (1.0 + 1j * omega * tau_s)
    with np.errstate(divide="ignore", invalid="ignore"):
        conduction_loss = np.where(omega == 0, 0.0, sigma_static / omega)
    return EPS0 * debye_term - 1j * conduction_loss


def debye_eps_r_sigma_eff(eps_inf, eps_static, tau_s, sigma_static, f_hz):
    """Decompose eps_complex(f) back into an effective (eps_r(f),
    sigma(f)) pair satisfying layered_medium.complex_permittivity's
    own eps_r*EPS0 - j*sigma/omega form exactly, so the frequency-
    dependent result can be dropped into layered_medium.py's existing
    (and already-validated) TMM machinery unchanged: every layer
    function there already accepts eps_r/sigma as arrays matching
    f_hz, not just scalars."""
    eps_c = debye_complex_permittivity(eps_inf, eps_static, tau_s, sigma_static, f_hz)
    omega = 2.0 * np.pi * f_hz
    eps_r_eff = np.real(eps_c) / EPS0
    sigma_eff = -omega * np.imag(eps_c)
    return eps_r_eff, sigma_eff


def debye_layer(tissue_params, thickness_m, f_hz):
    """A layered_medium.py-compatible (eps_r, sigma, thickness) tuple,
    with eps_r/sigma as frequency-dependent arrays over f_hz."""
    eps_r_eff, sigma_eff = debye_eps_r_sigma_eff(
        tissue_params["eps_inf"], tissue_params["eps_static"],
        tissue_params["tau_s"], tissue_params["sigma_static"], f_hz)
    return (eps_r_eff, sigma_eff, thickness_m)
