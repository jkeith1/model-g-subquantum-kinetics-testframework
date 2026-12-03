# Model G — Subquantum Kinetics Test Repository

The complete, unedited history of a computational project testing Paul
LaViolette's Model G (subquantum kinetics) equations: every solver,
every test script, every result file and write-up generated across the
project, in the state each phase was actually left in — including the
attempts that were abandoned and the framing that was later dropped.

Nothing here argues for or against subquantum kinetics as physics. It's
a record of what happens when the equations are actually computed,
including results that don't flatter the model and a negative control
built specifically to try to break the project's own central claim.
Judge it by what's in the code and the result files, not by this
paragraph.

## Cliff notes

Prefer tables and charts to JSON? **[results.html](results.html)** has
the same findings laid out readably, with every figure pulled straight
from `results/`.

![Four pattern-forming systems: three obey a square-root amplitude law near their threshold, one engineered to violate it fails exactly as predicted](gallery/13_universality_four_systems.png)

- **It's a dissipative structure, not an energy source.** Drop the
  drive below threshold and the entire 328-peak lattice collapses to
  zero within 10 time units — and stays there. Every self-healing and
  energy-extraction result below is a property of a *fed* structure
  (TEST_56).
- **No entrainment, even at resonance.** A traveling forcing wave tuned
  exactly to the lattice's own wavelength produces zero measured
  translation across three full laps (TEST_51).
- **Survives forcing up to ~20x baseline; reorganizes rather than
  breaks beyond that.** Peak count holds at every amplitude tested, up
  to 200x baseline, and the system never diverges (TEST_52).
- **Energy can be drawn off indefinitely, as long as the drive stays
  on.** Constant and oscillating extraction both ran with zero
  degradation (TEST_54, TEST_55).
- **The near-threshold scaling law isn't a Model G quirk — and the
  system built to break it, did.** Three independent pattern-forming
  systems (Model G, Brusselator, Swift-Hohenberg) obey the same
  amplitude~√μ law near their own thresholds — one matching a
  hand-derived coefficient to within 0.1% — and a fourth, engineered
  specifically to violate the law's precondition, fails it exactly as
  theory predicts: a discrete jump and confirmed bistability instead
  of a smooth curve (TEST_47, 57-60, pictured above).

## How this is organized (chronological, three phases)

```
legacy_scaffold/     Phase 0 — the first attempt: a "production-ready,
                      containerized" framing (Dockerfile, Kubernetes
                      job spec, a GitHub-launch README, a publication
                      checklist) built around an early, cruder Model G
                      solver, plus TEST_1 through TEST_9. This framing
                      was dropped — the polish was premature for work
                      that hadn't earned it yet — but the code and
                      TEST_1-9 write-ups are genuine and kept intact.
                      docs/, scripts/, results/ subfolders.

early_exploration/    Phase 1 — TEST_10 through TEST_40. Wide-ranging,
                      exploratory: soliton interactions, ring
                      quantization, drift bifurcations, 3D soliton
                      maps, continuous creation/redshift experiments,
                      and the first lattice-formation and self-healing
                      results that the later systematic phase builds
                      on directly. docs/, scripts/, results/
                      subfolders.

solvers/, tests/,     Phase 2 — TEST_41 through TEST_60, the
docs/, results/,      systematically-documented phase this project's
gallery/              main README below is about: the dissipative-
                      structure characterization of Model G (TEST_41-
                      56), and the universality-class thread testing
                      whether its near-threshold scaling is specific
                      to Model G or belongs to a wider class of
                      equations (TEST_47, 57-60), including a negative
                      control built to make that claim fail on purpose.

CLIFF_NOTES.md        Full running changelog kept live during the
                      project — the most granular record of what was
                      tried, in what order, and why.
LICENSE               MIT.
```

## Where to actually start

If you only read one thing, read `docs/UNIVERSALITY_SUMMARY.md`
(Phase 2) for the sharpest, most falsifiable result in the project, or
the Phase 2 README below for the full dissipative-structure
characterization. `legacy_scaffold/` and `early_exploration/` are here
for completeness and provenance, not as the recommended entry point —
they're earlier, less careful work, kept rather than scrubbed from the
history.

---

## Phase 2 (TEST_41-60) — Model G Test Framework

A set of numerical solvers and test scripts for Paul LaViolette's
Model G (subquantum kinetics) equations — the kind of thing you build
when "is this real physics?" stops being satisfying as an argument and
you just want to write the equations down and run them.

It started as that and grew into something slightly bigger: once the
solver existed, the natural next question was whether what it found
was specific to Model G or a property of a much wider class of
equations, so three more independent solvers got built to check. What's
in here is the full record — the parts that held up, the parts that
didn't, and one system built on purpose to make the central claim
fail, to see if it actually would.

Nothing here argues for or against subquantum kinetics as physics.
It's a set of scripts that compute specific, falsifiable things about
specific equations. The results are what they are; what they're worth
is a separate question, and the code is here so that's a call you can
make yourself rather than take on faith.

Model G (as implemented throughout):

```
dG/dt = D_G * G_xx + k1*A - G + k_2r*X
dX/dt = D_X * X_xx + G - (k_2r + k3*B + k5)*X + X^2*Y
dY/dt = D_Y * Y_xx + k3*B*X - X^2*Y
```

Standard corner used almost everywhere: A=14, FRAC=1.05,
B = FRAC * B_CRIT (B_CRIT=30.044), k1=k3=1, k_2r=0.1, k5=0.9,
D_G=D_X=1, D_Y=12, dt=0.002. B held above threshold is an open-system
assumption — an externally fixed reservoir concentration that never
depletes in the model. TEST_56 (below) is about exactly that
assumption.

## Layout

```
solvers/   the actual numerical engines
  modelg_rosenbrock.py   1D periodic/Dirichlet ring. ROS2 (Rosenbrock,
                         linearly-implicit, L-stable) reaction step +
                         exact spectral diffusion. The main workhorse.
  modelg_polygon2d.py    2D, arbitrary regular n-gon container, masked
                         grid, Neumann (reflecting) boundary, implicit
                         Crank-Nicolson diffusion via sparse LU.
  modelg_sphere.py       Spherical-harmonic solver on a sphere; hand-
                         built real-SH transform (no network access to
                         install pyshtools/SHTns), diffusion exact in
                         (l,m) space.
  modelg_2d.py           Earlier, simpler flat 2D periodic solver.
  modelg_3d.py           Earlier, simpler flat 3D periodic solver.
  brusselator_rosenbrock.py   Independent second reaction-diffusion
                         system (2-species), same numerical scheme,
                         built to cross-check Model G's near-threshold
                         scaling in TEST_57.
  swift_hohenberg.py     A structurally different system (1 field,
                         4th-order spatial operator) with a known exact
                         amplitude coefficient to check against — TEST_59.
  sh35_subcritical.py    Swift-Hohenberg with the bifurcation sign
                         flipped to subcritical — the negative control
                         in TEST_60, built to make the universality
                         claim fail on purpose.

tests/     every test script (test41 through test56, plus the
           universality-thread scripts: brusselator_frac_sweep.py,
           seeded_vs_noise.py, seeded_longrun_check.py, sh_r_sweep.py,
           sh35_tests.py). Each is self-contained; the test41-56 scripts
           checkpoint every 20-60 time units and auto-resume if
           interrupted (the universality scripts are shorter one-shot
           runs and don't checkpoint).

docs/      write-ups. TEST_41 through TEST_47 and TEST_51 each have a
           dedicated .md; TEST_48-50 and TEST_52-56 are collected in
           TEST_48_TO_56_SUMMARY.md. TEST_57 through TEST_60 cover the
           universality thread (see UNIVERSALITY_SUMMARY.md for the
           short version of all four together). CLIFF_NOTES_FULL.md is
           the full running changelog kept during the project.
           GRAND_SYNTHESIS and LATTICE_SYNTHESIS are mid-project
           synthesis write-ups.

results/   final JSON result files for each test (checkpoints are
           deleted automatically once a test completes cleanly).

gallery/   images rendered directly from the result JSON files above
           (nothing re-simulated or stylized for these) — lattice
           snapshots across FRAC/forcing/load sweeps, a true 3D sphere
           render of TEST_46, the feed-on/feed-off collapse, the
           four-system universality comparison, and a 3D-printable
           STL blueprint traced from TEST_50's actual detected lattice
           sites.
```

Earlier exploratory tests from this project (TEST_1 through TEST_40,
covering solitons, drift, creation/redshift experiments, lattice
formation, self-healing, commensurability, etc.) live one level up, in
`../early_exploration/` and `../legacy_scaffold/` — this section of the
repo is the later, systematically-documented phase (TEST_41 onward)
plus the solvers everything runs on.

## Running something

```
cd tests
python3 test56_turn_off_feed.py
```

Every test prints progress to stdout, checkpoints periodically, and
writes a final `test<N>_result.json` (or similarly named) with the
full time-history and final field state. Re-running a completed test
just prints "already complete" and exits.

## Headline findings (full detail in docs/)

- **No spontaneous motion.** The locked lattice never drifts, propagates,
  or self-propels on its own (TEST_30, pre-dates this package).
- **No mass accretion.** Boosting local mass input doesn't change the
  converged pattern; tested across 5 ring lengths (TEST_44, TEST_45).
- **Universal self-healing.** Wounds, phase mismatches, point forcing,
  and 2D/spherical container changes all heal back to the same type of
  pattern; no fragmentation into separate domains even at 5x the
  threshold supercriticality (TEST_42, TEST_47).
- **No entrainment to a traveling field, even at resonance.** A
  continuously traveling forcing wave, tuned to the lattice's own
  wavelength, produces exactly zero measured translation across 3 full
  laps (TEST_51).
- **Resists amplitude up to ~20x baseline forcing; reorganizes (not
  fragments) beyond that.** Up to 20x, degradation is gradual. Above
  that, the pattern decorrelates from its original shape while peak
  count stays exactly conserved — it reorganizes into a different
  328-peak arrangement rather than breaking apart (TEST_52).
- **Energy can be drawn off indefinitely without decay, as long as the
  drive stays on.** Constant and slowly-oscillating local extraction
  both ran cleanly with zero degradation (TEST_54, TEST_55).
- **It is entirely dependent on the external drive — not self-sustaining.**
  Dropping B below its critical threshold collapses the entire
  structure (328 peaks -> 0) within about 10 time units, and it stays
  flat. Every self-healing and energy-tolerance result above is a
  property of a *fed* structure (TEST_56).
- **The near-threshold amplitude scaling isn't a Model G quirk — and
  the one system built to break it, did.** Three independent systems
  (Model G, the Brusselator, Swift-Hohenberg) obey the same
  amplitude~√μ law near their respective thresholds; the Swift-Hohenberg
  case matched a hand-derived coefficient to within 0.1%. A fourth
  system, engineered specifically to violate the law's precondition
  (a subcritical instead of supercritical bifurcation), failed it
  exactly as predicted — a discrete jump and confirmed bistability
  instead of a smooth curve through zero (TEST_47, 57-60).

Net picture: Model G at this corner produces a genuine, robustly
self-organizing dissipative structure — closer in kind to a flame or a
whirlpool than to anything resembling a standalone energy source.
That's a real, falsifiable, and now fairly well-characterized property
of this specific mathematical model. It is not evidence for subquantum
kinetics as a theory of physical reality, nor for any connection to
dark matter or quantum mechanics — those are separate, untested
interpretive claims that don't follow from what's been run here.
