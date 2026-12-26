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

## V4: H4 -- a graded coupling lens and time-reversal mostly stack, but are not fully independent (2026-12-26)

**Question.** Baum's graded-permittivity lens (SSN 501/509/512/537)
sharpens focus by grading the medium between the source and the
target instead of a single abrupt interface. In this project's 1-D
plane-wave model, that grading reduces the reflection loss at the
aperture/skin boundary (the same mechanism as an optical anti-
reflection coating) -- a different physical effect from V2's time-
reversal pre-compensation, which counteracts dispersion/attenuation
*within* the tissue. H4 asks whether these two benefits are
independent (their gains multiply), additive-but-not-multiplicative,
or whether combining them actually costs something.

**Method.** Added an idealized lossless graded lens: 8 layers, 5 mm
total thickness, permittivity stepped geometrically from free space
(eps_r=1) to skin's eps_r=40, inserted between the source and the
skin surface (`src/eit/graded_lens.py`). For each (depth, tau) in
{3,4,5 cm} x {0.5, 0.1 ns} -- the "flat-channel" and "real-benefit"
cases from V2 -- compared five variants at matched transmit energy:
(A) naive, no lens; (B) naive, with lens; (C) matched-filter time-
reversal designed against the tissue-only channel, no lens; (D) that
SAME off-the-shelf time-reversal waveform, now propagated through
lens+tissue (i.e. stacking both techniques without redesigning
either); (E) matched-filter time-reversal re-derived against the FULL
lens+tissue channel (an upper bound on what jointly optimizing both
could buy). `peak_B/peak_A * peak_C/peak_A` is the gain predicted if
the two effects were independent and multiplicative; `peak_D/peak_A`
is what naive stacking actually delivers.

**Result** (full sweep in `src/eit/lens_focusing_experiment.py`;
depth had almost no effect on the ratios, so one row per tau is
representative, here at 4 cm):

| tau (ns) | lens alone | TR alone | predicted (lens x TR) | stacked (D) | re-optimized (E) | stacked FWHM ratio | re-opt FWHM ratio |
|---|---|---|---|---|---|---|---|
| 0.500 | 1.010 | 1.002 | 1.012 | 1.011 | 0.991 | 1.091 | 1.145 |
| 0.100 | 1.243 | 1.210 | 1.504 | 1.401 | 1.530 | 0.910 | 1.051 |

**Conclusion.** H4 is CONFIRMED, but with a real interaction, not
clean independence. At tau=0.1 ns, the lens alone (+24.3%) and time-
reversal alone (+21.0%) each give a genuine benefit, and naively
stacking them (+40.1%, no redesign of either) is far from destructive
-- but it falls short of the +50.4% the product would predict if the
two effects were independent, a ~7% relative shortfall. Fully re-
optimizing the matched filter against the combined lens+tissue
channel (E) recovers most of that gap and slightly exceeds the naive
product (+53.0%), meaning off-the-shelf stacking already captures
~92% of the available combined benefit (1.401 vs. 1.530) without
needing to redesign the pre-compensation for the lens. A second,
unexpected finding: the re-optimized variant's extra peak gain comes
at a real cost to focal width (FWHM ratio 1.051, i.e. 5% WIDER) versus
naive stacking's FWHM ratio of 0.910 (9% narrower) -- a peak-vs-width
tradeoff that is invisible when either technique is tested alone, and
only appears once the matched filter is free to trade one for the
other across the full combined channel. At tau=0.5 ns (the flat-
channel case) the lens still gives a small, real benefit (+1.0%) from
reducing aperture reflection even though V1/V2 found little else to
exploit there, while time-reversal alone is negligible as already
found in V2.

**Caveats.** (1) The lens is idealized and lossless (sigma=0); a real
graded-index material would have some loss, not modeled here. (2)
The lens geometry (8 layers, 5 mm, geometric eps_r stepping) is one
design choice, not itself optimized -- a different grading profile or
thickness could change the lens-alone gain and the size of the
interaction term. (3) "Independence" here is judged by peak-amplitude
multiplication only; the FWHM tradeoff found in the re-optimized case
shows a single peak-ratio metric does not capture everything relevant
to focusing quality. (4) Inherits V2/V3's caveat that T(f) is the
simulation's own ground truth, not a measured channel.

## V5: H5 -- the E*tau*sqrt(N) dose-law metric stays well-behaved under this model's attenuation, and quantifies V2/V4's pulse-count payoff (2026-12-26)

**Question.** Baum's BeN 2 dose-scaling law (bioeffects scale with
E*tau and sqrt(N) for N identical pulses) is empirical content about
real tissue, not re-tested here. H5 instead asks a narrower model-
consistency question: if the dose metric D = peak_field * tau *
sqrt(N) is evaluated on the waveform that actually ARRIVES at depth
(via this project's own attenuation/dispersion model), rather than on
the launched waveform, does it stay finite, positive, and behave
monotonically the way a dose law should -- and does it connect
sensibly to V2's and V4's delivered-field gains?

**Method.** `src/eit/dose_law_experiment.py`: (1) swept depth in
{2,3,4,5,6 cm}, tau in {0.5, 0.1 ns}, N in {1,4,16,64}, computing D
from the post-propagation Hilbert-envelope peak field at each point,
checking finiteness/positivity everywhere, strict monotonic decrease
in depth (fixed tau, N=1), and strict monotonic increase in N (fixed
depth, tau); (2) picked a target dose equal to the naive single-pulse
(N=1) dose at 4 cm/0.1 ns, then computed N_required =
(D_target/(peak_field*tau))^2 for the naive, time-reversal-only
(V2), lens-only (V4), and lens+time-reversal-combined (V4) delivered
peak fields, to make concrete how much V2/V4's peak-field gains
translate into fewer pulses needed for the same dose.

**Result.** All 40 (depth x tau x N) points in the sweep were finite
and positive. Depth monotonicity held exactly (dose strictly
decreases with depth at both tau values, consistent with V1's
attenuation-dominates finding) and N monotonicity held exactly (dose
strictly increases with N at both tau values, as the sqrt(N) factor
requires). At 4 cm/0.1 ns, required pulse count to reach the naive
N=1 target dose:

| delivery | peak field ratio vs. naive | N required |
|---|---|---|
| naive | 1.000 | 1.000 |
| time-reversal only (V2) | 1.210 | 0.683 |
| lens only (V4) | 1.243 | 0.647 |
| lens + time-reversal combined (V4) | 1.530 | 0.427 |

Each N_required matches 1/peak_ratio^2 exactly (e.g. 1/1.53^2=0.427),
confirming the dose metric composes with V2/V4's delivered-field
gains exactly as the sqrt(N) scaling predicts, with no numerical
surprises introduced by folding in this model's channel.

**Conclusion.** H5 is CONFIRMED, as a model-consistency result: the
dose metric remains finite, positive, and monotonic in both depth and
N once evaluated on the post-propagation (delivered) field rather
than the launched field, across every depth/tau/N combination swept.
It also gives V2's and V4's earlier peak-field findings a concrete,
practically legible translation: the combined lens+time-reversal
delivery found in V4 would need only ~43% as many pulses as a naive
delivery to reach the same dose target at this depth/pulse-width --
i.e., roughly 2.3x fewer pulses, which (if BeN 2's own bioeffect-
scaling content holds, an assumption carried over from Baum's notes,
not re-derived here) could matter for cumulative dose/safety margins
in a real device. This is explicitly a statement about this
simulation's internal consistency and composition, not a biological
claim -- see Caveats.

**Caveats.** (1) This is NOT a test or validation of BeN 2's actual
biological content (that bioeffects really do scale with E*tau and
sqrt(N) in tissue) -- that is assumed, not checked, here; only the
metric's mathematical behavior under this project's own channel model
is checked. (2) "Peak field" is this project's own simulated,
relative-unit field, not a calibrated absolute field strength in
physical units -- the ratios are meaningful, the absolute dose values
are not. (3) Inherits V1-V4's caveats (frequency-independent tissue
properties, idealized lossless lens, T(f) as simulation ground
truth).

## V6: H6 -- replacing the flat tissue approximation with a Debye-relaxation model reveals dispersion is much stronger than V1-V5 assumed, specifically at the pulse widths those findings depend on (2026-12-26)

**Question.** Every prior entry (V1-V5) flagged the same standing
caveat: tissue dielectric properties (eps_r, sigma) were treated as
frequency-independent. Real tissue has a well-characterized
dispersive feature in this exact band -- the water-dominated "gamma
dispersion", a single-pole Debye relaxation around ~20 GHz (Gabriel,
Lau & Gabriel 1996) -- which the flat model cannot represent by
construction. H6 asks whether V1's "attenuation dominates, dispersion
weaker than expected" finding survives once this dispersion is put
back into the model, especially at the shorter pulse widths
(tau=0.02-0.1 ns, i.e. content reaching into the tens of GHz) that
V2-V5's actual findings depend on.

**Method.** Built `src/eit/debye_tissue.py`: a single-pole Debye
model per tissue (skin, fat, muscle), eps_complex(f) = eps_inf +
delta_eps/(1+j*omega*tau) (plus the same frequency-independent ionic
conductivity term V1-V5 used), with eps_static set equal to V1-V5's
old constant eps_r values (continuity at low frequency, where the
flat approximation was always closest to correct), eps_inf=4.0 (3.0
for fat, lower water content) as a literature-typical high-frequency
limit, and tau=7.0 ps (bulk water's Debye relaxation time at body
temperature, Grant et al.) -- a representative single-pole
approximation to the dominant tissue dispersion in this band, not a
first-principles fit to Gabriel et al.'s full 4-Cole-Cole tables
(see Caveats). Validated against known Debye limits before use: low-
frequency eps_r recovers eps_static, high-frequency eps_r recovers
eps_inf, dielectric loss -Im(eps) peaks exactly at the relaxation
frequency, and the model's (eps_r(f), sigma(f)) decomposition round-
trips exactly through `layered_medium.py`'s own (already-validated)
complex-permittivity function (5/5 tests in
`tests/test_debye_tissue.py`, all passing). Then reran V1's exact
comparison (peak field and FWHM at depth, relative to the launched
pulse) in `src/eit/debye_dispersion_experiment.py`, across ALL of
V1-V5's pulse widths (0.5 ns through 0.02 ns), not just V1's original
0.5 ns.

**Result.** At V1's original 0.5 ns pulse width, the picture is
similar in kind but not in degree: peak field still drops sharply
with depth (to ~3.2% at 6 cm, close to V1's original ~3.8%), but FWHM
broadening is now 6.5-10.5% across 2-6 cm depth -- 2-5x more than
V1's original ~2-4%, though still modest relative to the attenuation.
At the shorter pulse widths V2-V5's findings actually depend on, the
picture changes qualitatively, not just quantitatively:

| tau (ns) | FWHM ratio at 4cm | FWHM ratio at 6cm |
|---|---|---|
| 0.500 | 1.085 | 1.105 |
| 0.200 | 1.662 | 1.776 |
| 0.100 | 2.727 | 3.106 |
| 0.050 | 5.014 | 5.959 |
| 0.020 | 12.034 | 14.542 |

At tau=0.1 ns -- the exact pulse width V2's "double win" and V3's
feasibility bound were derived from -- the pulse now broadens to
2.7-3.1x its launched width by depth, not the few-percent effect the
flat model implied. At tau=0.02 ns, the broadening reaches 12-14.5x:
severe, qualitatively different dispersion, not a minor correction.

**Conclusion.** H6 is RESOLVED, with a significant revision to V1's
original characterization: "dispersion is weaker than expected"
holds only approximately at the specific 0.5 ns pulse width V1 itself
tested (and even there, the flat model understated it by 2-5x), and
does NOT extend to the shorter pulse widths that V2 (time-reversal),
V3 (its feasibility bound), and V4 (the lens interaction) actually
used -- there, a realistic tissue dispersion is dominant, not weak.
This does not refute the EXISTENCE of a time-reversal benefit (a
channel with real, strong dispersion is if anything a more natural
candidate for pre-compensation to correct, not less), but it does
mean V2-V5's specific numbers (the +21% peak/-11% FWHM double win at
0.1 ns, the 7-10% pulser feasibility cost, the lens interaction
terms, and the ~2.3x pulse-count reduction) were all derived against
a channel model that significantly underestimates the real dispersion
in exactly the band those findings live in. They should be treated as
provisional pending a rerun under this Debye model -- tracked as a
new backlog item, not silently carried forward as still-valid numbers.

**Caveats.** (1) This is a single-pole Debye approximation to the
dominant gamma dispersion, not Gabriel et al.'s full 4-Cole-Cole fit
(which includes additional alpha/beta dispersion poles at lower
frequencies and a more careful parameterization per tissue type) --
a real improvement on V1-V5's flat approximation, but still not that
full multi-pole model. (2) eps_inf, tau, and the low-frequency
eps_static/sigma_static values are representative/literature-typical
choices for continuity with V1-V5, not fit to a specific published
tissue dataset. (3) Only V1's comparison (naive peak/FWHM at depth)
was rerun here; V2-V5's own experiments (time-reversal,
feasibility, lens, dose) have NOT yet been rerun under this model --
see the new backlog item.

## V7: H7 -- rerunning V2-V5 under the Debye tissue model substantially revises their numbers, and overturns V2's "double win" and V4's lens-benefit framing (2026-12-26)

**Question.** V6 found the flat tissue model V2-V5 were built on
understates real dispersion by a large margin at the pulse widths
those entries used. H7 reruns V2 (time-reversal), V3 (its feasibility
bound), V4 (lens interaction), and V5 (dose/pulse-count), with the
SAME comparisons and methodology as the originals, substituting only
the Debye-relaxation channel from V6, in
`src/eit/debye_rerun_experiment.py`.

**V2 rerun (time-reversal).** At tau=0.1 ns/4 cm, matched-filter time
reversal now gives a peak gain of **2.10x** (vs. the flat model's
1.21x) -- much larger, because there is now much more real dispersion
to correct, exactly as V6 predicted. At tau=0.02 ns the gain reaches
14-22x across 3-5 cm: a real pulse-compression effect (a badly
smeared naive pulse's energy recompressed into a tight peak), not a
numerical artifact. But the flat model's "double win" does NOT
survive: matched-filter FWHM is now reliably WORSE than naive (1.40-
1.67x WIDER at tau=0.1-0.02 ns), not narrower. Wiener deconvolution
shows the opposite extreme -- peak ratios as low as 0.31 (a real
amplitude cost) in exchange for FWHM as narrow as 0.55-0.65x. Under
real dispersion, these two strategies trade peak for width even more
sharply than the flat model suggested; neither gives both for free.

**V3 rerun (feasibility).** The direction flips at short pulse
widths: matched-filter's transmit waveform now needs LESS peak
voltage (crest ratio as low as 0.31-0.73 at tau=0.02-0.1 ns, vs. the
flat model's modest 1.07-1.10 increase) and LESS bandwidth (as low as
0.09-0.51x naive). This is because conj(T) now suppresses the high
frequencies the Debye relaxation already attenuates heavily (|T|<<1
there), so the matched filter asks for less at those frequencies, not
more. This is a more favorable feasibility picture in one sense, but
see Caveats: it may also mean the filter is giving up on correcting
those frequencies rather than genuinely needing less from the pulser.

**V4 rerun (lens interaction).** The lens's own isolated benefit --
strong (+24%) under the flat model at tau=0.1 ns -- is now negligible
to slightly negative (0.93-1.00x) at that same pulse width under the
Debye model, while time-reversal's own gain dominates (1.84-2.32x).
Stacking the two no longer shows meaningful additional benefit from
the lens on top of time-reversal; the "combinable, ~92% of predicted"
framing from V4's original run is superseded here -- there is little
lens benefit left to interact with once real dispersion is modeled.
FWHM for both the stacked and re-optimized cases is now reliably
worse (1.44-1.52x), consistent with V2 rerun's finding.

**V5 rerun (dose/pulse-count).** At the same depth=4cm/tau=0.1ns
benchmark point: naive N_required=1.000, time-reversal alone=**0.226**
(a ~4.4x pulse-count reduction, much larger than the flat model's
1.46x), lens alone=1.097 (slightly WORSE than naive -- needs MORE
pulses, not fewer), lens+time-reversal combined=0.233 (statistically
indistinguishable from time-reversal alone; the lens adds nothing
measurable on top of it here).

**Conclusion.** H7 is RESOLVED: V2-V5's qualitative existence claims
(time-reversal helps; the dose law composes correctly) survive and
if anything strengthen under the more realistic channel, but several
specific numbers and a few qualitative framings do NOT survive
unchanged: (1) V2's "double win" (simultaneous peak AND FWHM
improvement) does not hold under real dispersion -- it is a genuine
peak-vs-width tradeoff; (2) V3's feasibility conclusion flips from "a
modest extra cost" to "no extra cost, possibly less" at short pulse
widths, for a different reason than hoped (reduced correction demand
at frequencies the channel already attenuates hard, not genuine
efficiency); (3) V4's lens benefit, substantial under the flat model,
becomes negligible-to-slightly-negative at the short pulse widths
where real dispersion dominates, so the lens-vs-time-reversal
"interaction" question is largely moot in that regime -- there is
little lens benefit left for time-reversal to interact with; (4) V5's
pulse-count reduction from time-reversal alone is much larger (~4.4x
vs ~1.46x) under the realistic model, while the lens's own
contribution turns negligible-to-negative. The project's publishable
numbers should cite this entry (V7), not V2-V5's original flat-model
figures, for any specific quantitative claim.

**Caveats.** (1) Inherits V6's own caveats (single-pole Debye
approximation, not a full multi-pole fit to a specific published
tissue dataset; representative, not patient-specific, parameters).
(2) The "reduced feasibility cost" finding in the V3 rerun should not
be read as an unambiguous win: it may partly reflect the matched
filter correctly declining to chase frequencies the channel has
already attenuated past useful recovery, which is a different
(weaker) claim than "the pulser needs less." (3) The lens model
itself (idealized, lossless, one fixed 8-layer/5mm geometric design)
was not redesigned or re-optimized for the Debye channel's different
frequency response -- a lens retuned for this channel might behave
differently than the same lens geometry simply re-evaluated under it.
(4) This rerun used the same depth/tau grid as the originals; it does
not establish how these revised numbers extrapolate beyond that grid.
