# Methodology

General lessons about how to run this project's experiments
reliably, carried over from the sibling projects' own hard-won
lessons (see `../sem-ai/METHODOLOGY.md` and
`../tva-antenna/METHODOLOGY.md`) and restated here as a starting
checklist, before any project-specific lesson is added:

**M0 (inherited):** never trust a "beats the textbook/baseline"
result without checking whether the comparison is on the same
footing -- same metric, same convention, same structure being
compared against itself. An unbounded, ever-growing "advantage" as a
parameter goes to an extreme is a sign a real-world cost is missing
from the model, not a real effect.

**M0b (inherited):** validate every physics module against a known
closed-form or textbook benchmark before building anything on top of
it. For this project specifically: the layered-medium propagation
code must reproduce the textbook normal-incidence Fresnel reflection/
transmission coefficients for a single lossless interface exactly,
before trusting any multi-layer or lossy result.

Project-specific lessons will be added here as they are found,
numbered M1, M2, ... following this project's own experience.
