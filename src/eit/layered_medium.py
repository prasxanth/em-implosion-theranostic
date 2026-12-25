"""Plane-wave transmission through a stack of lossy dielectric layers.

Uses the standard thin-film "characteristic matrix" transfer-matrix
method (TMM), e.g. Born & Wolf, *Principles of Optics*, Sec 1.6, with
the optical admittance generalized to a complex, lossy medium via a
conductivity term (so it also covers biological tissue, not just
lossless dielectrics). Normal incidence only.

Each medium is described by (eps_r, sigma_s_per_m): relative
permittivity and conductivity. Frequency dependence of eps_r/sigma
(Debye relaxation etc.) is NOT modeled here -- each medium's
(eps_r, sigma) is treated as frequency-independent, a known
simplification over real tissue dielectric spectra, recorded as a
caveat rather than hidden.
"""

import numpy as np

EPS0 = 8.8541878128e-12
MU0 = 4e-7 * np.pi
C0 = 1.0 / np.sqrt(EPS0 * MU0)


def complex_permittivity(eps_r, sigma, f_hz):
    """eps_complex = eps_r*eps0 - j*sigma/omega (time convention exp(+j*omega*t))."""
    omega = 2.0 * np.pi * f_hz
    with np.errstate(divide="ignore", invalid="ignore"):
        loss_term = np.where(omega == 0, 0.0, sigma / omega)
    return eps_r * EPS0 - 1j * loss_term


def optical_admittance(eps_r, sigma, f_hz):
    """Y = sqrt(eps_complex / mu0) -- the TMM's "optical admittance" (H = Y*E)."""
    eps_c = complex_permittivity(eps_r, sigma, f_hz)
    return np.sqrt(eps_c / MU0)


def propagation_constant(eps_r, sigma, f_hz):
    """gamma = j*omega*sqrt(mu0*eps_complex); Re(gamma)>0 is attenuation per metre."""
    omega = 2.0 * np.pi * f_hz
    eps_c = complex_permittivity(eps_r, sigma, f_hz)
    gamma = 1j * omega * np.sqrt(MU0 * eps_c)
    # Branch choice: attenuation must be non-negative for a physical,
    # passive (lossy or lossless) medium.
    return np.where(np.real(gamma) < 0, -gamma, gamma)


def layer_characteristic_matrix(eps_r, sigma, thickness_m, f_hz):
    """2x2 characteristic matrix for one layer, at frequency f_hz (array ok).

    Returns an array of shape (..., 2, 2) if f_hz is an array, else (2, 2).
    """
    gamma = propagation_constant(eps_r, sigma, f_hz)
    Y = optical_admittance(eps_r, sigma, f_hz)
    delta = gamma * thickness_m
    # delta = gamma*d; for a lossless medium gamma=j*beta is purely
    # imaginary, so cosh(delta)=cos(beta*d), matching the textbook
    # thin-film characteristic-matrix form exactly. The lossy case
    # (gamma complex) falls out of the same cosh/sinh automatically.
    cos_term = np.cosh(delta)
    sin_term = np.sinh(delta)
    m11 = cos_term
    m12 = sin_term / Y
    m21 = Y * sin_term
    m22 = cos_term
    return np.stack([np.stack([m11, m12], axis=-1),
                      np.stack([m21, m22], axis=-1)], axis=-2)


def cascade_matrices(matrices):
    """Multiply a list of (..., 2, 2) matrices in physical order (first layer first)."""
    total = matrices[0]
    for m in matrices[1:]:
        total = np.einsum("...ij,...jk->...ik", total, m)
    return total


def stack_transmission(layers, f_hz, Y_source, Y_load):
    """Field (E) transmission coefficient through a layer stack.

    layers: list of (eps_r, sigma, thickness_m).
    Y_source, Y_load: optical admittance of the semi-infinite source and
    load (substrate) media (can themselves be optical_admittance(...)
    evaluated at f_hz, i.e. arrays).

    Returns t(f_hz): complex field transmission coefficient,
    E_transmitted_into_load / E_incident.
    """
    if len(layers) == 0:
        M = np.broadcast_to(np.eye(2), np.shape(f_hz) + (2, 2)).copy()
    else:
        mats = [layer_characteristic_matrix(eps_r, sigma, d, f_hz) for eps_r, sigma, d in layers]
        M = cascade_matrices(mats)
    m11 = M[..., 0, 0]
    m12 = M[..., 0, 1]
    m21 = M[..., 1, 0]
    m22 = M[..., 1, 1]
    denom = Y_source * m11 + Y_source * Y_load * m12 + m21 + Y_load * m22
    t = 2.0 * Y_source / denom
    return t


def stack_reflection(layers, f_hz, Y_source, Y_load):
    """Field (E) reflection coefficient at the front of the stack."""
    if len(layers) == 0:
        M = np.broadcast_to(np.eye(2), np.shape(f_hz) + (2, 2)).copy()
    else:
        mats = [layer_characteristic_matrix(eps_r, sigma, d, f_hz) for eps_r, sigma, d in layers]
        M = cascade_matrices(mats)
    m11 = M[..., 0, 0]
    m12 = M[..., 0, 1]
    m21 = M[..., 1, 0]
    m22 = M[..., 1, 1]
    num = Y_source * m11 + Y_source * Y_load * m12 - m21 - Y_load * m22
    denom = Y_source * m11 + Y_source * Y_load * m12 + m21 + Y_load * m22
    return num / denom
