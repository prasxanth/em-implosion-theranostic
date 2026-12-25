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
