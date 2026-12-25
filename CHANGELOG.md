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
