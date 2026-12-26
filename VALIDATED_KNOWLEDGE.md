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

## V2: time-reversal pre-compensation gives a real, simultaneous
peak-field AND focal-width improvement, but only in a specific pulse-
width window -- near zero benefit at the project's original 0.5 ns
pulse, matching V1's finding that this channel is nearly spectrally
flat at that bandwidth

**Setup.** Two pre-compensation strategies, both at matched transmit
energy (so any improvement reflects waveform shaping, not extra
power): (a) matched-filter time-reversal, transmit `E0*conj(T)` --
provably the strategy that maximizes received peak amplitude for a
fixed transmit energy in a linear channel, with bounded gain by
construction (`|conj(T)|=|T|<=1` for a passive lossy medium); (b) a
regularized inverse/deconvolution filter,
`E0*conj(T)/(|T|^2+eps)` -- optimizes for waveform-SHAPE recovery, a
different objective from (a), included to test whether the two are
interchangeable. Swept pulse width tau in {0.5, 0.3, 0.2, 0.1, 0.05,
0.02} ns at 3 depths (3-5 cm), same skin/fat/muscle stack as V1.
`src/eit/time_reversal_focusing_experiment.py`.

**Result (ratios relative to the naive, uncompensated pulse at the
same depth and transmit energy; depth dependence was negligible
across 3-5 cm at fixed tau, so one representative depth, 4 cm, is
shown):**

| tau (ns) | matched-filter peak ratio | matched-filter FWHM ratio | Wiener peak ratio | Wiener FWHM ratio |
|---|---|---|---|---|
| 0.500 | 1.002 | 1.031 | 0.995 | 0.972 |
| 0.300 | 0.970 | 1.133 | 1.032 | 0.834 |
| 0.200 | 1.031 | 1.203 | 0.941 | 0.731 |
| 0.100 | 1.210 | 0.890 | 0.829 | 1.149 |
| 0.050 | 1.101 | 0.987 | 0.917 | 0.954 |
| 0.020 | 1.098 | 1.017 | 0.903 | 1.000 |

**Conclusion.** H2 is CONFIRMED, but conditionally, not as a blanket
"time-reversal always helps" claim: at the project's original 0.5 ns
pulse width, neither strategy does much (within ~3%) -- exactly what
V1's finding (this channel is nearly spectrally flat at that
bandwidth) predicts, since there is little frequency-dependent
distortion for pre-compensation to exploit. At tau=0.1 ns, matched-
filter time-reversal gives a genuine double win: +21% peak field AND
an 11% narrower focal pulse, simultaneously, at the same transmit
energy as the naive pulse -- a real, not illusory, advantage.
Deconvolution behaves differently from matched filtering, as
expected from the two methods' different objectives: it buys much
stronger pulse COMPRESSION in the mid-tau range (up to 27% narrower
at tau=0.2 ns) but at a real peak-amplitude cost (as low as 83% of
naive) -- useful if focal precision matters more than peak field, a
genuinely different design tradeoff from matched filtering, not a
strictly worse version of it. The tau-dependence is not monotonic
(matched filter dips slightly below naive at tau=0.3 ns, a small but
reproducible effect across all 3 depths tested) -- a real interaction
between pulse bandwidth and this channel's specific loss/phase
structure, not something to over-interpret mechanistically from this
single sweep.

**Caveats.** (1) This result assumes the channel's transfer function
T(f) is known exactly (the simulation's own ground truth) -- a real
system would need to measure or model it (e.g. via Brewster-angle
diagnosis, SSN 552/EMIM 22), which is not attempted here. (2) No
feasibility check yet on whether the matched-filter transmit waveform
itself is realizable by an actual solid-state pulser (bandwidth,
peak-to-average ratio) -- that is H3's question, not yet answered.
(3) Tissue dielectric values are the same frequency-independent
approximations flagged as a caveat in V1.

## V3: H3 -- pre-compensation's extra demand on a real pulser is modest where the benefit is real (2026-12-25)

**Question.** V2 found matched-filter time-reversal gives a real
double win at tau=0.1 ns, but only checked that transmit ENERGY is
matched to the naive pulse. A real solid-state pulser (avalanche
transistor stack, SRD sharpener, photoconductive switch) is typically
limited by PEAK VOLTAGE and RISE TIME/bandwidth, not total energy --
two waveforms can carry identical energy while demanding very
different peaks or switching speeds. H3 asks whether the matched-
filter or Wiener transmit waveform needs an unrealistic amount of
either, relative to the naive pulse, at the depths/pulse-widths where
V2 found a benefit.

**Method.** For every (depth, tau) combination already tested in V2,
computed for the naive, matched-filter, and Wiener transmit waveforms
(all still matched to the same transmit energy): (1) crest factor
(time-domain peak / RMS, a direct proxy for required peak voltage at
fixed energy), (2) occupied bandwidth (frequency containing 99% of
transmit spectral energy, a proxy for required pulser rise time), and
(3) for Wiener only, the largest per-frequency gain the filter applies
relative to the naive spectrum at that frequency (matched-filter needs
no such check since |conj(T)|=|T|<=1 bounds it by construction --
see V2's methodology note).

**Result** (full sweep in `src/eit/feasibility_experiment.py`; ratios
are pre-compensated/naive). At tau=0.1 ns -- where V2's double win is
real -- across all three depths (3/4/5 cm):

| depth (cm) | mf crest ratio | mf BW ratio | Wiener crest ratio | Wiener BW ratio | Wiener max gain |
|---|---|---|---|---|---|
| 3 | 1.072 | 1.026 | 1.026 | 0.949 | 1.309 |
| 4 | 1.083 | 1.026 | 1.032 | 0.949 | 1.309 |
| 5 | 1.095 | 1.026 | 1.038 | 0.949 | 1.308 |

Matched-filter time-reversal needs only 7-10% more peak voltage and
~3% more bandwidth than the naive pulse to buy V2's +21% peak / -11%
FWHM double win -- a modest, not prohibitive, incremental cost.
Wiener's own crest-factor and bandwidth costs are similarly modest at
this tau; its per-frequency gain never exceeds ~1.31x here. At longer
pulse widths (tau=0.5 ns, 0.3 ns) where V2 already found negligible
benefit, Wiener's required gain grows much larger (2.4-2.6x) -- but
this is moot, since there is no benefit there to justify paying for it.

**Conclusion.** H3 is CONFIRMED (for matched-filter time-reversal, in
this model): the real feasibility bottleneck is not pre-compensation's
marginal cost, which is modest everywhere tested -- it is that V2's
benefit only shows up once the pulse is already short enough (tau~0.1
ns, implying ~10 GHz-class bandwidth) to sample this channel's
frequency-dependent loss in the first place. That pulse width is at
the edge of, but within, what photoconductive-switch or SRD-sharpened
solid-state pulsers can produce; pre-compensation does not demand
materially more than that pulser already needs to supply. Wiener
deconvolution is a less settled case: its gain requirement stays
modest at the one tau where it was checked for this purpose, but grows
sharply outside the depth/tau window tested here, so a feasibility
claim for Wiener should not be generalized beyond what was swept.

**Caveats.** (1) Crest factor and occupied bandwidth are proxies, not
an actual pulser circuit model -- they say nothing about how a
specific transistor or switch topology would realize these waveforms,
only about the relative demand versus the already-assumed-feasible
naive pulse. (2) This still inherits V2's caveat (1): T(f) is the
simulation's own ground truth, not a measured channel. (3) The
"modest cost" conclusion is scoped to the depth/tau combinations
actually swept (3-5 cm, tau in [0.02, 0.5] ns); it is not shown to
hold at greater depths or outside this tau range.
