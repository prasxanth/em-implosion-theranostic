# Validated Knowledge

Findings that replicated under a controlled comparison. Entries are
numbered V1, V2, ... in the order established, never renumbered.

## V1: a layered skin/fat/muscle stack strongly attenuates a
nanosecond pulse with depth, but barely broadens its envelope at the
depths and pulse width tested -- attenuation, not reshaping, is the
dominant effect here

**Setup.** Built and validated (`tests/test_layered_medium.py`,
`tests/test_pulse_propagation.py`) a plane-wave transfer-matrix model
of pulse propagation through a layered lossy-dielectric stack
(skin 2mm, fat 8mm, variable-thickness muscle), launching a ~0.5 ns
Gaussian-derivative monocycle from free space and evaluating the
waveform at total depths of 2-6 cm, with a matched semi-infinite
muscle substrate beyond each evaluation point so the measurement
itself introduces no reflection artifact. Tissue dielectric values
(skin eps_r=40/sigma=0.7 S/m, fat eps_r=5.5/sigma=0.05 S/m, muscle
eps_r=50/sigma=1.5 S/m) are representative, frequency-independent
approximations loosely consistent with Gabriel et al. (1996) tissue-
dielectric tables around 1 GHz -- not patient-specific and not a full
Debye-relaxation frequency model; this is a modeling simplification,
not a biological measurement. `src/eit/layered_dispersion_experiment.py`.

**Result (peak envelope amplitude and envelope FWHM relative to the
launched pulse):**

| depth (cm) | peak ratio | FWHM ratio | FWHM (ns) |
|---|---|---|---|
| 2.0 | 0.1714 | 1.041 | 0.760 |
| 3.0 | 0.1175 | 1.041 | 0.760 |
| 4.0 | 0.0806 | 1.034 | 0.755 |
| 5.0 | 0.0554 | 1.027 | 0.750 |
| 6.0 | 0.0380 | 1.021 | 0.745 |

**Conclusion.** H1 is CONFIRMED on the attenuation half of its claim
and only weakly supported on the dispersion half, at these specific
parameters: peak field drops to ~3.8% of the launched value by 6 cm
(a strong, clearly measurable effect -- there is a real target for
time-reversal compensation to work against), but the envelope's
full-width-at-half-max barely changes (within ~4%, and actually
shrinks slightly with depth rather than growing) -- the lossy
medium's frequency-dependent loss tangent (`sigma/omega` relative to
`eps_r`) does make attenuation frequency-dependent, which should in
principle reshape the pulse, but at this pulse width (~0.5 ns, whose
spectral content sits where the loss tangent does not vary sharply
across the relevant band) that reshaping effect is small compared to
the raw, nearly-frequency-flat attenuation. This changes how H2
should be framed: at these parameters, the main thing a time-reversal
or pre-compensation scheme has to recover is lost amplitude/field
strength from a fairly uniform attenuation, not primarily a smeared-
out pulse shape from differential frequency-dependent delay -- a
narrower pulse (more high-frequency content) or a different tissue
loss profile may be needed before pulse-width reshaping becomes the
dominant effect worth compensating for. Recorded as found, not
smoothed into the originally expected "dispersion AND attenuation"
framing.
