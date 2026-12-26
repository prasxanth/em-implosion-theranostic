# Hypotheses

Numbered H1, H2, ... in the order raised, never renumbered. Status is
one of OPEN, CONFIRMED, REFUTED, or RESOLVED (asked and answered, with
nuance -- see `VALIDATED_KNOWLEDGE.md` for the full writeup).

## H1 (OPEN): a layered-tissue model (skin/fat/muscle) measurably
disperses and attenuates a nanosecond pulse by the time it reaches a
target depth, relative to the pulse launched at the surface

The baseline this whole project depends on: without a real
dispersion/attenuation effect to compensate for, there is nothing for
time-reversal pre-compensation to fix. Must be established and
quantified (not assumed) before H2 is meaningful.

## H2 (OPEN): time-reversal pre-compensation of the launched waveform,
computed from the layered-tissue model's own impulse response,
recovers a sharper focus (higher peak field, narrower pulse) at the
target depth than an uncompensated pulse achieves

The core novelty claim (the "engineering delta" on Baum's BeN 3
open problem). Tested by comparing peak field and pulse width at
depth for (a) the naive launched pulse and (b) the time-reversed
pre-compensated pulse, in the identical validated propagation model.

## H3 (OPEN): the achievable time-reversal compensation degrades with
depth, and there exists a depth (or dispersion severity) beyond which
the pre-compensated waveform would require bandwidth or dynamic range
a realistic solid-state pulser cannot deliver

Bounds H2's practical claim -- following the project's established
methodology lesson (from the sibling projects) that an unbounded
"advantage" with no limiting cost is a sign something is missing from
the model, not a real result.

## H4 (OPEN): a patient-specific graded-permittivity lens (fit to the
same layered-tissue model) provides an improvement to focal field/spot
size independent of, and combinable with, time-reversal compensation

Tests whether SSN 512/537's lens idea and this project's
time-reversal idea are complementary mechanisms or whether they
compete (e.g. the lens itself reintroduces dispersion that partially
cancels the pre-compensation's benefit).

## H5 (OPEN): the E*tau*sqrt(N) dose-scaling law (BeN 2), evaluated on
the post-propagation waveform actually arriving at the target depth
rather than the launched waveform, remains self-consistent (i.e.
produces a well-defined, finite, monotonic dose metric) under the
dispersion this project's model introduces

A model-consistency check only, not a biological claim -- see
`RESEARCH_OBJECTIVE.md`'s scope note.

## H6 (RESOLVED, with a significant revision): V1's attenuation/
dispersion finding (attenuation dominates, pulse broadening weaker
than expected at ~0.5 ns) still holds once the frequency-independent
tissue approximation (constant eps_r, sigma) used throughout V1-V5 is
replaced with a frequency-dependent (Debye-relaxation) tissue model

Holds only approximately at the original 0.5 ns pulse width (and even
there the flat model understated broadening by 2-5x); does NOT hold
at the shorter pulse widths V2-V5 actually used, where dispersion
becomes dominant (2.7-14.5x broadening), not weak. See
VALIDATED_KNOWLEDGE.md V6. This means V2-V5's specific numbers are
provisional pending a rerun under this model -- see EXPERIMENT_BACKLOG.md
item 7 (H7).

## H7 (RESOLVED): V2-V5's findings (time-reversal benefit, its
feasibility bound, the lens interaction, and the dose/pulse-count
reduction), rerun under the Debye tissue model from V6 instead of the
flat approximation they were originally derived against, still hold
in direction but not in magnitude or in every qualitative framing

Time-reversal's benefit is much LARGER under the real channel (up to
~20x peak gain at the shortest pulse width tested, vs ~1.2x under the
flat model), but V2's "double win" (simultaneous peak AND FWHM
improvement) does not survive -- it is now a pure peak-vs-width
tradeoff. The lens's own isolated benefit, substantial under the flat
model, becomes negligible-to-slightly-negative at the pulse widths
where real dispersion dominates. See VALIDATED_KNOWLEDGE.md V7 for
the full comparison; V7's numbers supersede V2-V5's for any specific
quantitative claim.

Every prior entry (V1-V5) flagged the same standing caveat: tissue
dielectric properties were treated as frequency-independent, a known
simplification over real tissue spectra. This checks whether that
simplification changed V1's qualitative conclusion, particularly at
the shorter pulse widths (tau=0.02-0.1 ns, i.e. content up into the
tens-of-GHz range) where V2-V5 found their effects, since a real
tissue dispersion (the water-dominated "gamma dispersion", relaxing
around ~20 GHz) sits inside exactly that band.
