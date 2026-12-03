# The universality thread (TEST_47, 57–60)

## What this is, plainly

A question came up partway through testing Model G: TEST_47 found that
its locked pattern amplitude climbs smoothly with distance above its
Turing threshold, roughly as a square root. Is that a fact about Model
G specifically, or is it a fact about a much larger class of equations
that Model G just happens to belong to?

## What was already known before any of this was run

The law itself — amplitude ~ sqrt(mu) near a supercritical bifurcation,
mu the distance above threshold — is not new. It comes from
amplitude-equation / Landau theory, standard material since the 1960s-
70s (the classic reference is Cross & Hohenberg's 1993 review). The
exact coefficient derived for Swift-Hohenberg (TEST_59) is textbook
algebra, not a discovery. The existence and structure of subcritical
bifurcations — folds, bistability, hysteresis (TEST_60) — is also
decades-old, formalized for exactly the model used here by Burke &
Knobloch (2006).

None of that is being claimed as new. It isn't.

## What was actually done here

Four independent numerical solvers, built from scratch, each verified
against its own linear stability theory before being trusted:

1. **Model G** (TEST_47) — the system this whole project is about.
   Amplitude climbs with FRAC; fit to sqrt(mu) is tight near threshold,
   degrades predictably extrapolating to 5x.
2. **Brusselator** (TEST_57) — a genuinely different reaction-diffusion
   system (2 species, not 3; different nonlinear coupling). Same
   procedure, same qualitative signature.
3. **Swift-Hohenberg** (TEST_59) — structurally unlike either: one
   field, fourth-order spatial operator. Here there was an actual
   number to check against (0.8165, derived by hand beforehand), and
   the simulation matched it to −0.10%.
4. **Subcritical Swift-Hohenberg / SH35** (TEST_60) — the negative
   control, engineered specifically to violate the law's own
   precondition. It failed the law exactly as predicted: a jump
   instead of a continuous onset, and confirmed bistability at a fixed
   control parameter.

Along the way, TEST_58 answered a related question the comparison
raised on its own: whether Model G's pattern depends on how it's
seeded. It doesn't, once given enough time — noise-grown and
localized-seed initial conditions converge to the same state to within
<1%; the earlier appearance of a 64% gap was an artifact of stopping
the seeded run before its invasion front had finished crossing the
domain, not a sign of two different attractors.

## Why this is the useful part, not the law itself

Nobody needed four simulations to be told that supercritical
bifurcations obey a square-root law — that's in any pattern-formation
textbook. What four simulations *can* do is answer a narrower, more
falsifiable question: does *this specific equation set*, run as actual
numbers, behave the way the general theory says it should — and does
it stop behaving that way the moment a case is built where it
shouldn't? That's the chain that was actually run here: derive a
prediction, build the system, run it, compare the real output to the
number, and build the one case expected to fail and check that it
fails for the right reason, not just any reason.

Whether that's worth anything is a judgment call this document
shouldn't try to make. The scripts, the raw numbers, and the fit
residuals are all in this package — re-run them, check the derivations,
or pick holes in the single-mode Galerkin approximation (TEST_60 shows
exactly where it falls short). That's the point of shipping the code
alongside the claims.

## Files
See TEST_47_FRAC_SWEEP.md, TEST_57_BRUSSELATOR_UNIVERSALITY.md,
TEST_58_SEEDED_VS_NOISE_CONVERGENCE.md, TEST_59_SWIFT_HOHENBERG.md,
TEST_60_SUBCRITICAL_NEGATIVE_CONTROL.md for full detail on each.
