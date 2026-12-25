# Research Objective

## Source

Opportunity #1 from `../Baum_Notes_Breakthrough_Opportunities.md`:
**Steerable solid-state EM-implosion "theranostic" system** for
non-invasive deep-tissue nanosecond-pulse therapy. Ranked overall
score 4.6/5 (highest of the ten opportunities), rooted in Baum's
prolate-spheroidal impulse-radiating-antenna (IRA) work (SSN 501,
504, 509, 512, 516, 517, 537), the bioeffects series (BeN 1-6), and
EMIM 1-51.

## What Baum established (prior art, not novel here)

- A prolate-spheroidal IRA focuses a fast electromagnetic pulse to a
  near-field second focus (SSN 501, 509).
- A graded-permittivity lens placed near that focus shrinks the spot
  size and boosts the peak field there (SSN 512, 537); documented
  100 ps experiments confirmed field enhancement and a 2.2x
  beam-width reduction (EMIM 50-51).
- Multiple reflectors/lens variants can share a focus, limited by how
  spread-out ("jittery") the switches firing each reflector are
  (SSN 504, 516, 517).
- Bioeffects scale with impulse E*tau (field strength times pulse
  duration), and with sqrt(N) for N repeated pulses (BeN 2).
- A three-polarization ("tripol") junction can deliver simultaneous,
  independent waveforms in orthogonal polarizations -- for example
  heat + pulse + diagnostic -- through one aperture (BeN 4).
- Brewster-angle pulse reflection can diagnose layered-tissue
  permittivity and thickness non-invasively (SSN 552, EMIM 22).
- Baum explicitly flagged the open problem this project picks up:
  **deep targets suffer attenuation and dispersion** -- the pulse
  that arrives at depth is not the pulse that was launched, and he
  did not solve this (BeN 3).

## The research question (the engineering delta)

Baum's dispersion problem (BeN 3) is unsolved in his notes. The
leap this project investigates: can a **time-reversal focusing**
scheme -- measuring (or modeling) the tissue's own impulse response,
then pre-distorting the transmitted waveform so dispersion un-does
itself by the time the pulse reaches the target depth -- recover a
sharp, high-field focus at depth that a naive (non-pre-compensated)
pulse cannot achieve?

Secondary questions building on the same physics, in priority order:
1. Does time-reversal pre-compensation measurably improve focal
   field strength and spot size at depth, relative to an
   uncompensated pulse, in a layered-tissue model (skin/fat/muscle)?
2. How does the achievable improvement scale with depth, and is there
   a depth beyond which dispersion cannot be practically
   pre-compensated (e.g. because the required pre-distortion needs
   gain/bandwidth a solid-state pulser cannot deliver)?
3. Does a patient-specific graded-index lens (permittivity profile
   fit to a layered-tissue model, in the spirit of SSN 512/537)
   provide an additional, independent improvement on top of
   time-reversal compensation, or do the two mechanisms compete
   (e.g. does the lens's own dispersion undo some of the
   pre-compensation)?
4. Does the E*tau*sqrt(N) dose law (BeN 2) hold, as a modeling
   assumption, when E and tau are evaluated at the post-dispersion,
   post-focusing waveform actually arriving at the target, rather
   than the launched waveform? (This is a model-consistency check,
   not a biological claim -- no actual tissue/cell experiments are
   possible in this from-scratch simulation project.)

## Scope and honest limits, stated up front

This is a **from-scratch numerical simulation project**, following
the same protocol as the sibling projects `../sem-ai/` and
`../tva-antenna/`: no commercial EM solver, no physical hardware, no
real tissue or cell experiments. The deliverable is quantified,
tested claims about a *reduced-order model* of pulse propagation
through layered dielectric/lossy media and time-reversal focusing
within that model -- not a validated clinical or biophysical result.
Any claim about actual bioeffects, dosimetry, or clinical efficacy is
explicitly out of scope; "dose law" here means a *modeling
assumption carried over from Baum's notes*, tested for internal
consistency within the simulation, not verified against biology.

The physics will be built bottom-up and validated against known
closed-form or textbook benchmarks at every layer, exactly as the
sibling projects did:
- 1D pulse propagation through a lossy, dispersive layered medium
  (transmission-line / wave-equation approach), validated against
  the textbook normal-incidence Fresnel/transmission-line result for
  a single lossless interface before any lossy or multi-layer case
  is trusted.
- Time-reversal focusing as a signal-processing operation on top of
  the propagation model (not a separate physical mechanism to
  validate independently -- it is tested by checking that it does
  what it claims to do within the validated propagation model).
- The prolate-spheroidal IRA's own near-field focusing (SSN 501,
  509) is treated as a given starting point (Baum's own prior
  result, re-derived only as far as needed to seed the depth/pulse
  parameters this project varies) rather than re-derived from
  scratch, since the novel question here is what happens to the
  pulse *after* that initial focus, inside dispersive tissue -- not
  whether the IRA itself focuses in free space, which Baum already
  established.
