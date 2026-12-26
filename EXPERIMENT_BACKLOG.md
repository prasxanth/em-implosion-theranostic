# Experiment Backlog

1. **[H1] Quantify dispersion/attenuation through a layered
   skin/fat/muscle model** -- build and validate the propagation
   module, then measure how a representative nanosecond pulse
   degrades (peak field drop, pulse broadening) by the time it
   reaches representative target depths (2-6 cm). STATUS: DONE (V1)
   -- attenuation confirmed strongly, broadening weaker than
   expected at this pulse width; see VALIDATED_KNOWLEDGE.md V1.
2. **[H2] Time-reversal pre-compensation vs. naive launch** -- compare
   focal peak field and pulse width at depth for a time-reversed
   pre-compensated waveform vs. the naive launched waveform, in the
   same validated model. STATUS: DONE (V2) -- confirmed, conditional
   on pulse width; see VALIDATED_KNOWLEDGE.md V2.
3. **[H3] Depth/bandwidth feasibility bound on pre-compensation** --
   quantify how the required pre-compensation waveform's bandwidth
   and peak-to-average ratio scale with target depth, and identify
   where it would exceed a realistic solid-state pulser's capability.
   STATUS: DONE (V3) -- confirmed for matched-filter time-reversal:
   modest extra cost (7-10% peak voltage, ~3% bandwidth) where V2's
   benefit is real; see VALIDATED_KNOWLEDGE.md V3.
4. **[H4] Graded-permittivity lens vs. time-reversal, combined or
   competing** -- add a lens stage to the model and test whether its
   benefit is independent of, additive with, or partially cancels
   time-reversal compensation's benefit. STATUS: DONE (V4) --
   confirmed with a real interaction: naive stacking captures ~92% of
   the product-predicted combined gain and reveals a peak-vs-FWHM
   tradeoff; see VALIDATED_KNOWLEDGE.md V4.
5. **[H5] Dose-law (E*tau*sqrt(N)) self-consistency under dispersion**
   -- evaluate the dose metric on the post-propagation waveform and
   check it stays finite, monotonic and well-behaved as model
   parameters vary. STATUS: DONE (V5) -- confirmed finite/monotonic
   everywhere swept, and quantifies V2/V4's gains as a ~2.3x pulse-
   count reduction for the same dose; see VALIDATED_KNOWLEDGE.md V5.
6. **[H6] Does V1's "dispersion weaker than expected" finding survive
   a frequency-dependent (Debye) tissue model?** STATUS: DONE (V6) --
   RESOLVED with a significant revision: holds only loosely at the
   original 0.5 ns pulse, breaks down at the shorter widths V2-V5
   used (dispersion becomes dominant there, not weak); see
   VALIDATED_KNOWLEDGE.md V6.
7. **[H7] Rerun V2-V5 (time-reversal, feasibility, lens, dose) under
   the Debye tissue model** -- V6 showed the flat-tissue channel V2-V5
   were derived against significantly underestimates real dispersion
   at the pulse widths those findings use. Their specific numbers are
   provisional until rederived against `debye_tissue.py`. STATUS:
   DONE (V7) -- RESOLVED: time-reversal's benefit is much larger
   under the real channel, but the "double win" does not survive (now
   a pure peak-vs-width tradeoff), and the lens's own benefit becomes
   negligible-to-negative at the pulse widths where real dispersion
   dominates; see VALIDATED_KNOWLEDGE.md V7. V7's numbers, not V2-V5's
   original ones, should be cited for any specific quantitative claim.
