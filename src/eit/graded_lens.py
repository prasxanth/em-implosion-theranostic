"""Graded-permittivity coupling lens (Baum's SSN 501/509/512/537 idea,
reduced to this project's 1-D plane-wave model): a stack of thin,
idealized lossless dielectric layers that step the permittivity
gradually from free space (eps_r=1) up to the skin's eps_r, instead of
jumping straight there. In the plane-wave TMM this project uses, that
gradual step reduces the reflection loss at the aperture/skin
boundary (the same principle as an optical anti-reflection coating),
letting more of the launched pulse's energy actually enter the tissue.

This is NOT a spatial-focusing lens in this 1-D model (there is no
transverse dimension to focus across here) -- it models the coupling-
efficiency benefit of grading, which is the part of Baum's lens idea
this model can represent. Treated as idealized and lossless
(sigma=0): a real lens material would have some loss, which is not
modeled here and is recorded as a caveat.
"""

import numpy as np


def graded_lens_layers(n_layers, total_thickness_m, eps_start, eps_end):
    """n_layers lossless layers of equal thickness, with eps_r stepped
    geometrically between eps_start and eps_end (exclusive of both
    endpoints, which belong to the media on either side of the lens)."""
    eps_values = np.geomspace(eps_start, eps_end, n_layers + 2)[1:-1]
    thickness_each = total_thickness_m / n_layers
    return [(float(eps), 0.0, thickness_each) for eps in eps_values]
