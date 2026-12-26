# Changelog

## 2026-12-24
- Project initialized. Research objective, hypotheses (H1-H5),
  methodology, and experiment backlog established, following the
  RSI protocol used by sibling projects `../sem-ai/` and
  `../tva-antenna/`.
- V1: built and validated the layered-medium transfer-matrix model
  (against textbook Fresnel formulas) and the pulse-propagation
  module, then ran the first dispersion/attenuation experiment.
  Attenuation confirmed strongly; pulse broadening weaker than
  expected at this pulse width -- see `VALIDATED_KNOWLEDGE.md` V1.
- V2: built matched-filter and regularized-inverse pre-compensation
  filters and swept pulse width. Time-reversal pre-compensation
  confirmed, conditional on pulse width -- a real double win (peak
  field + focal width) at 0.1 ns, negligible at the original 0.5 ns
  pulse -- see `VALIDATED_KNOWLEDGE.md` V2.

## 2026-12-25
- V3: checked whether pre-compensation demands unrealistic peak
  voltage or bandwidth from a real pulser, at matched transmit
  energy. Confirmed modest incremental cost (7-10% peak voltage, ~3%
  bandwidth) where V2's benefit is real -- see
  `VALIDATED_KNOWLEDGE.md` V3.

## 2026-12-26
- V4: added a graded-permittivity coupling lens and tested whether
  its benefit is independent of, additive with, or in conflict with
  time-reversal pre-compensation. Confirmed a real interaction: naive
  stacking of both techniques captures ~92% of the product-predicted
  combined gain and reveals a peak-vs-FWHM tradeoff invisible when
  either technique is tested alone -- see `VALIDATED_KNOWLEDGE.md` V4.
- V5: checked whether the E*tau*sqrt(N) dose-scaling law stays
  finite/monotonic under this model's attenuation, evaluated on the
  delivered (post-propagation) field. Confirmed across the full
  depth/tau/N sweep, and quantified V2/V4's gains as a ~2.3x
  pulse-count reduction for the same target dose -- model-consistency
  only, not a biological claim -- see `VALIDATED_KNOWLEDGE.md` V5.
  All five hypotheses (H1-H5) are now resolved.
- V6: replaced the frequency-independent tissue approximation (the
  standing caveat on every prior entry) with a single-pole Debye-
  relaxation tissue model, validated against known Debye limits, and
  reran V1's comparison under it across all of V1-V5's pulse widths.
  Found dispersion is much stronger than the flat model implied,
  specifically at the shorter pulse widths V2-V5's findings depend
  on (2.7-14.5x FWHM broadening vs. a few percent) -- V2-V5's
  specific numbers are now provisional pending a rerun under this
  model, tracked as new backlog item H7 -- see
  `VALIDATED_KNOWLEDGE.md` V6.
- V7: reran V2 (time-reversal), V3 (feasibility), V4 (lens
  interaction), and V5 (dose/pulse-count) under V6's Debye tissue
  model, same comparisons/methodology as the originals. Time-
  reversal's benefit is much larger under the real channel (2.1x
  peak gain at 0.1 ns/4cm vs. the flat model's 1.21x), but the
  "double win" does not survive (now a pure peak-vs-width tradeoff),
  and the lens's own isolated benefit becomes negligible-to-negative
  at the pulse widths where real dispersion dominates. V7's numbers
  supersede V2-V5's original ones for any specific quantitative
  claim -- see `VALIDATED_KNOWLEDGE.md` V7. H1-H7 are now all
  resolved.
