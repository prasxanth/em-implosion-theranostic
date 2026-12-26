# em-implosion-theranostic: steerable EM-implosion pulse therapy vs. Baum's open dispersion problem

A from-scratch simulation research project, sibling to `../sem-ai/`
and `../tva-antenna/`, following the same RSI (Recursive Self-
Improving) research protocol: persistent research-state files,
local-only git checkpoints, and write-ups of refuted results
alongside confirmed ones.

## The question

Baum's prolate-spheroidal impulse-radiating-antenna (IRA) work
focuses a fast electromagnetic pulse to a near-field spot, and a
graded-permittivity lens there sharpens that focus further (SSN 501,
509, 512, 537) -- validated with real 100 ps experiments (EMIM
50-51). But Baum explicitly flagged an open problem he never solved:
a pulse aimed at a *deep* target (inside tissue, for non-invasive
nanosecond-pulse therapy) suffers attenuation and dispersion on the
way there (BeN 3) -- the pulse that arrives is not the pulse that was
launched.

This project asks: can **time-reversal focusing** -- pre-distorting
the launched waveform using the tissue's own modeled impulse
response, so the distortion undoes itself by the time the pulse
reaches depth -- recover a sharp, strong focus at depth that a naive
pulse cannot achieve? See `../Baum_Notes_Breakthrough_Opportunities.md`
opportunity #1 for the original brainstorm this project picks up, and
`RESEARCH_OBJECTIVE.md` for the full research question and its
explicitly stated scope limits.

## Scope, stated up front

This is a from-scratch numerical simulation of a reduced-order model
(plane-wave transfer-matrix propagation through a layered lossy-
dielectric stack) -- no commercial EM solver, no hardware, no real
tissue or cell experiments. Any claim here is about this simulation,
not about validated clinical or biophysical results. See
`RESEARCH_OBJECTIVE.md` for the full scope statement.

## What's been found so far

**V1 (confirmed, with a surprise):** does a layered skin/fat/muscle
stack measurably attenuate and disperse a nanosecond pulse with
depth? Attenuation: yes, strongly -- peak field drops to ~3.8% of the
launched value by 6 cm depth. Dispersion (pulse broadening): much
weaker than expected at this pulse width (~0.5 ns) -- envelope FWHM
changes by only ~2-4% across the same depth range. This reframes the
project's next question: at these parameters, time-reversal
compensation mainly needs to recover lost amplitude from a fairly
uniform attenuation, not undo a badly smeared-out pulse shape. See
`VALIDATED_KNOWLEDGE.md` V1 for the full table and tissue-property
caveats.

**V2 (confirmed, conditional):** does time-reversal pre-compensation
of the launched waveform recover a sharper, stronger focus at depth
than a naive pulse, at matched transmit energy? Only in a specific
pulse-width window: at the project's original 0.5 ns pulse, almost
no benefit (consistent with V1's "nearly flat channel" finding), but
at a shorter 0.1 ns pulse, matched-filter time-reversal gives a real
double win -- +21% peak field and an 11% narrower focal pulse,
simultaneously, for the same transmit energy. A separate
deconvolution strategy trades peak field for much stronger pulse
compression instead (up to 27% narrower, but a real amplitude cost)
-- a genuinely different design tradeoff, not just a worse version of
matched filtering. See `VALIDATED_KNOWLEDGE.md` V2.

**V3 (confirmed):** does the pre-compensation found in V2 demand an
unrealistic amount of peak voltage or bandwidth from a real solid-
state pulser, at matched transmit energy? No, not where the benefit
is real: at the 0.1 ns pulse width, matched-filter time-reversal needs
only ~7-10% more peak voltage and ~3% more bandwidth than the naive
pulse already requires to buy its double win. The actual feasibility
constraint is that this pulse width has to be short in the first
place (~10 GHz-class bandwidth) for V2's benefit to show up at all;
pre-compensation's own marginal cost on top of that is modest. See
`VALIDATED_KNOWLEDGE.md` V3.

**V4 (confirmed, with a real interaction):** is a graded-permittivity
coupling lens (reduces reflection loss at the aperture/skin boundary)
independent of, additive with, or in conflict with time-reversal
pre-compensation (which counteracts dispersion/attenuation in
tissue)? Mostly combinable, not fully independent: at the 0.1 ns
pulse width, stacking both techniques without redesigning either
gives +40.1% peak field -- short of the +50.4% a naive product of
their individual gains would predict, but far from destructive, and
~92% of what fully re-optimizing the pre-compensation for the
combined channel can buy. That re-optimized upper bound comes with an
unexpected tradeoff of its own: more peak gain, but a 5% WIDER focal
pulse than naive stacking's 9% narrower one -- a peak-vs-width
tradeoff invisible when either technique is tested alone. See
`VALIDATED_KNOWLEDGE.md` V4.

**V5 (confirmed, model-consistency only):** does the E*tau*sqrt(N)
dose-scaling law (Baum's BeN 2) stay finite, positive, and monotonic
when evaluated on the waveform actually delivered at depth, under
this model's attenuation? Yes, across every depth/tau/N combination
swept, with no numerical surprises. It also gives V2's and V4's peak-
field gains a concrete translation: the combined lens+time-reversal
delivery from V4 needs only ~43% as many pulses (~2.3x fewer) as a
naive delivery to reach the same target dose -- a statement about
this simulation's internal consistency, not a biological claim (BeN
2's actual bioeffect-scaling content is assumed, not re-tested here).
See `VALIDATED_KNOWLEDGE.md` V5.

## Project layout

- `src/eit/layered_medium.py` -- plane-wave transfer-matrix (thin-
  film characteristic-matrix) model of transmission/reflection
  through a stack of lossy dielectric layers. Validated against the
  textbook Fresnel normal-incidence formulas.
- `src/eit/pulse_propagation.py` -- FFT-domain propagation of a
  time-domain monocycle pulse through a layered_medium.py stack, plus
  envelope/FWHM metrics.
- `src/eit/layered_dispersion_experiment.py` -- V1's experiment
  script.
- `src/eit/time_reversal.py` -- matched-filter and regularized-
  inverse pre-compensation filters.
- `src/eit/time_reversal_focusing_experiment.py` -- V2's experiment
  script.
- `src/eit/feasibility_experiment.py` -- V3's experiment script
  (crest-factor/bandwidth feasibility check on pre-compensation).
- `src/eit/graded_lens.py` -- idealized graded-permittivity coupling
  lens (layer-stack generator).
- `src/eit/lens_focusing_experiment.py` -- V4's experiment script
  (lens vs. time-reversal interaction).
- `src/eit/dose_law_experiment.py` -- V5's experiment script
  (dose-metric self-consistency and pulse-count reduction).
- `tests/` -- regression tests for the physics modules.
- Research-state files: `RESEARCH_OBJECTIVE.md`, `HYPOTHESES.md`,
  `VALIDATED_KNOWLEDGE.md`, `FAILED_EXPERIMENTS.md`,
  `METHODOLOGY.md`, `EXPERIMENT_BACKLOG.md`, `CHANGELOG.md`.

## Running things

```
cd em-implosion-theranostic
/usr/bin/python3 tests/test_layered_medium.py
/usr/bin/python3 tests/test_pulse_propagation.py
PYTHONPATH=src /usr/bin/python3 -m eit.layered_dispersion_experiment
```

No external dependencies beyond `numpy`.
