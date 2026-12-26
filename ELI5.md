# ELI5: Can you "un-blur" a pulse that your own body blurs on the way in?

*A plain-language guide to this project, for anyone who isn't a
biomedical engineer. If you can read a bar chart, you can follow
this.*

## The problem: your body blurs the pulse before it gets where it's going

Imagine shouting a short, sharp word through a thick foam wall. On
your side, it's crisp -- "HEY!" On the other side, it arrives
muffled and smeared out -- quieter, and stretched into a mushier
sound. The wall didn't just make the shout quieter; it changed its
*shape*, because the wall absorbs different pitches by different
amounts.

Human tissue does the same thing to a fast electromagnetic pulse.
Carl E. Baum, a physicist who spent decades studying how to focus
such pulses with special antennas, worked out how to focus a pulse
tightly in free space. But he flagged -- and never solved -- a harder
problem: once that pulse has to travel a few centimeters *through*
skin, fat, and muscle to reach a target inside the body, the tissue
both weakens it and smears it out, the way the foam wall smears the
shout. The pulse that arrives is not the pulse you sent.

## The idea we tested: pre-distort the shout so the wall "un-distorts" it

Here's a trick from audio engineering: if you know exactly how a
venue's acoustics will muffle a sound, you can pre-equalize the
signal you send to the speakers -- boost the frequencies you know
will get muffled -- so that what the *audience* hears sounds crisp,
even though what comes out of the speaker itself sounds strange and
over-sharp.

This project asks: can the same trick work for an EM pulse heading
into tissue? If we model the tissue's own "muffling" mathematically
(its *transfer function*), can we pre-distort the launched pulse so
that distortion cancels out tissue's distortion by the time the
pulse reaches a target a few centimeters deep -- delivering a
sharper, stronger pulse there than if we'd just fired the pulse in
cleanly?

We built a from-scratch computer simulation (no physical device, no
commercial electromagnetics solver -- a simplified, textbook-style
layered-medium model, the way an engineer sketches an idea on paper
before building hardware) to find out, reporting everything we
found, including the parts that forced us to revise earlier
findings.

## What we actually found (in plain English)

We ran seven checks. None reversed into "this doesn't work at all" --
but one of them (V6) forced us to go back and redo four earlier ones,
because we'd been testing against too forgiving a model of tissue.
That's exactly the kind of mid-course correction this project is
built to report honestly rather than quietly patch over.

**1. Tissue mostly just weakens the pulse -- at first, it didn't seem
to smear it much (V1).** We built the layered skin/fat/muscle model
and sent a pulse through it. The pulse lost a lot of strength with
depth -- by 6 cm in, only about 4% of the original peak field
remained, like a shout fading badly through a thick wall. But at the
pulse width we first tried (about half a nanosecond -- fast, but not
*that* fast), the pulse's shape barely changed. This was a genuine
surprise, and it reframed the question: at this pulse width, the job
isn't to fix a smeared-out shape, it's mostly to recover lost
strength.

**2. Pre-distorting the pulse really can give a "double win" -- for a
while (V2).** Using a shorter, 0.1-nanosecond pulse (short enough for
tissue to actually distort it, unlike V1's pulse), we tried the
audio-equalizer trick. It worked: +21% more peak field at the target
AND an 11% tighter, sharper pulse, simultaneously, for the exact same
transmit energy as just firing the pulse in uncorrected. A different
version of the trick, tuned to prioritize sharpness over strength
instead, bought up to 27% tighter focus but at a real cost to peak
strength -- a genuinely different trade, not just a worse version of
the first trick.

**3. That trick doesn't ask for anything crazy from the hardware
(V3).** An equalizer that demands an impossible amount of volume or
speed from your amplifier isn't useful in practice. We checked: the
pre-distorted pulse needed only about 7-10% more peak voltage and 3%
more bandwidth than the plain pulse already needed -- a modest ask,
not a dealbreaker.

**4. A simple focusing lens and the pre-distortion trick mostly
stack, with one surprise (V4).** Baum's own prior work used a graded
lens (like an anti-reflective coating on a camera lens, but for radio
waves) to reduce how much signal bounces off the skin surface
instead of going in. We asked: does adding that lens on top of the
pre-distortion trick help even more? Mostly yes -- using both
together gave +40% peak field, not quite as much as naively
multiplying their separate gains (+50%) would suggest, but close,
and far from canceling out. Re-tuning the pre-distortion
specifically for the lens+tissue combination closed most of that
gap -- but came with a surprise: it traded away some of the sharpness
gain for extra strength, something you'd never notice testing either
trick alone.

**5. The "dose" math holds together internally (V5).** Baum's notes
include a simple rule for how a therapeutic effect should scale with
pulse strength, pulse length, and the number of pulses given. We
checked that this rule behaves sensibly (no weird infinities, no
effect that decreases when it should increase) once you plug in the
pulse as it actually *arrives* at depth, after tissue has weakened
it -- not the pulse as originally launched. It held up cleanly, and
gave a nice bonus: combining the lens and the pre-distortion trick
meant needing roughly 2.3x fewer pulses to deliver the same total
dose as firing in uncorrected.

**6. We went back and checked our tissue model itself -- and it was
too forgiving (V6).** Every one of the findings above used a
simplified "tissue doesn't care about frequency" model. Real tissue
*does* care -- water inside it responds differently to different
pulse speeds, the same reason a microwave oven heats water much
faster than it heats, say, a dry cracker. We built a more realistic
model of that frequency-dependence and reran V1's test across all the
pulse widths the later findings used. The result: at the short pulse
widths (0.02-0.1 nanoseconds) that findings 2-5 actually depend on,
real tissue smears the pulse out far more than our first model
assumed -- by 2.7x to over 12x more broadening, not the few-percent
effect V1 originally found. This didn't mean the earlier ideas were
wrong, but it did mean their *specific numbers* needed a second look.

**7. We reran findings 2-5 under the more realistic tissue model, and
the headline story shifted (V7).** This is the most important check
in the project, and it changed real conclusions, not just decimal
points:

- The pre-distortion trick's strength benefit got *much bigger*
  (roughly 2x stronger peak field at a typical depth, versus the
  original ~1.2x) -- because there's now much more real distortion
  for it to correct.
- But the "double win" from finding 2 (simultaneously stronger AND
  sharper) did **not** survive. Under the realistic model, making the
  pulse stronger now reliably makes it *wider*, not narrower -- a
  straightforward trade-off, not a free lunch.
- The hardware-feasibility picture (finding 3) actually got easier,
  not harder, at short pulse widths -- though we flagged a reason to
  be cautious about that: it might partly be the correction trick
  "giving up" on frequencies tissue already destroys beyond recovery,
  rather than a genuine efficiency win.
- The lens's own benefit (finding 4), which looked solid on its own,
  nearly disappeared once realistic tissue smearing was accounted
  for -- there was little left for it to add once the pre-distortion
  trick was already doing most of the work.
- The pulse-count savings (finding 5) got noticeably better from the
  pre-distortion trick alone (about 4.4x fewer pulses, versus the
  original ~1.46x), while the lens's own contribution shrank to
  roughly nothing.

## So... does the trick work?

Yes, as a mechanism, within this simulation: pre-distorting a pulse
using a model of how tissue will reshape it does recover real,
measurable strength and/or sharpness at depth that a plain pulse
doesn't get. But the honest headline, after checking our own work
(step 6-7 above), is more nuanced than the first four findings alone
suggested: it's a genuine strength-vs-sharpness trade-off once real
tissue dispersion is modeled properly, not a simultaneous win on
both, and a simple focusing lens adds much less on top of it than
first appeared. That's not a failure -- catching and reporting that
revision, rather than quietly keeping the more flattering first-pass
numbers, is the point of doing this kind of check at all.

## What this is, and isn't

This is a from-scratch software simulation using a simplified,
textbook-style layered-medium model (the standard way physicists
model a wave crossing a stack of materials) -- not a built, tested
medical device, and not a full electromagnetic or biological
simulation. Every finding above is backed by Python code anyone can
re-run (all the code and automated tests are in this repository),
and every number quoted comes straight from that code's own output.

The tissue model used here, while far more realistic than where the
project started, is still a single-pole approximation to real
tissue's frequency response, not a full fit to published multi-pole
tissue-dielectric measurements. The graded lens is idealized and
lossless. Nothing here has been tested against real tissue, cells,
or any biological measurement -- "dose" in this project means a
mathematical consistency check on a formula from Baum's notes, not a
biological claim. The clear next steps, if someone wanted to take
this further, would be a full multi-pole tissue fit, a real
electromagnetic field solver, and eventually physical measurement --
all outside what a from-scratch layered-medium simulation like this
one can settle on its own.

## Where to look next

- `README.md` -- project overview and technical summary.
- `VALIDATED_KNOWLEDGE.md` -- the full, detailed writeup of all 7
  findings (V1-V7), with complete data tables and caveats. **Read V7
  before citing any specific number** -- it supersedes V2-V5.
- `HYPOTHESES.md` -- the seven research questions (H1-H7) and how
  each was resolved.
- `src/eit/` -- all the simulation code, organized one file per
  finding.
- `tests/` -- automated regression tests confirming the code behaves
  as documented.
