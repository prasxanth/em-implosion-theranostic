"""Time-reversal / pre-compensation transmit filters.

Given a channel's complex field-transmission spectrum T(f) (from
layered_medium.stack_transmission, evaluated at the target depth) and
a desired launched-pulse spectrum E0(f), three transmit strategies are
compared, all at MATCHED transmit energy (so any difference at the
receiver is from waveform shaping, not from using more power):

1. Naive: transmit E0 unchanged. (V1's baseline.)
2. Matched-filter / classical time-reversal: transmit E0*conj(T).
   Bounded gain by construction (|conj(T)| = |T| <= 1 for a passive
   lossy medium, so this never asks for more amplitude than the
   channel's own weakest-attenuated frequencies already allow) --
   this is literally "pre-distort with the time-reversed channel
   response," the textbook time-reversal-mirror operation.
3. Regularized full inverse (deconvolution/equalization):
   E0*conj(T)/(|T|^2 + eps). As eps -> 0 this fully cancels the
   channel's effect on amplitude AND phase (perfect recovery of E0 at
   the target, in this noiseless deterministic model), at the cost of
   requiring large transmit gain at frequencies the channel attenuates
   heavily -- eps is the knob trading off recovery quality against
   how much gain/bandwidth a real pulser would need (H3's question).
"""

import numpy as np


def matched_filter_spectrum(E0_f, T_f):
    return E0_f * np.conj(T_f)


def wiener_inverse_spectrum(E0_f, T_f, eps):
    return E0_f * np.conj(T_f) / (np.abs(T_f) ** 2 + eps)


def time_domain_energy(x, dt):
    return np.sum(np.abs(x) ** 2) * dt


def normalize_to_energy(x, target_energy, dt):
    current = time_domain_energy(x, dt)
    if current == 0:
        return x
    scale = np.sqrt(target_energy / current)
    return x * scale
