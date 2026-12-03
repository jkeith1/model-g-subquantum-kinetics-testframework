# Test 51 — the motor idea: a traveling field instead of a fixed push

Built from the "mica ring as motor bearings" idea: a rotor/stator pair
doesn't push one fixed point the way TEST_43 did — it produces a field
pattern that physically travels around the ring at the rotor's speed.
This builds that directly: AMP·cos(k·x − k·v_phase·t), applied globally
around the whole ring, with k set by pole count. Two cases, both on
the identical locked baseline (328 peaks, L=1000): a generic small
motor (4 poles) and a "resonant" case where the pole count (328)
matches the lattice's own peak count almost exactly, so the traveling
field's wavelength matches the pattern's native spacing.

## Result: zero drag, in either case, over multiple full laps

Tracked via circular cross-correlation against the original locked
pattern — if the lattice were being dragged, the best-matching shift
would track the forcing wave's own position over time.

| case | laps completed | max |shift| over the WHOLE run | final correlation | final peaks |
|---|---|---|---|---|
| 4 poles | 3 full laps | **0.0** (exactly zero, every single measurement) | 0.935 | 328 |
| 328 poles (resonant) | 3 full laps | **0.0** (exactly zero, every single measurement) | 0.938 | 328 |

Not "small drift" — the measured best-aligning shift was exactly zero
at every single one of the ~150 checkpoints per case, across 3 full
laps of a field that is actively, continuously sweeping across all
328 peaks. Peak count never changed in either case. Matching the
forcing's wavelength to the lattice's own wavelength (the best possible
shot at resonant entrainment) made no measurable difference to whether
it could drag the pattern — both cases are pinned equally absolutely.

The one thing that **does** move: correlation against the original
pattern slowly decays in both cases (0.935-0.938 by the end) — the
same amplitude-reshaping effect TEST_43 found at one point, now
showing up globally. The lattice's *shape* flexes under sustained
driving; its *position* does not move at all.

## What this means

This is a stronger, cleaner version of every prior "can you make it
move" result in this project (TEST_19, TEST_20's drift-bifurcation
scans, TEST_30's no-self-propulsion finding). Those tested whether the
system develops motion on its own, or under a single localized push.
This tests the most favorable case for forced motion: a continuous
field, swept repeatedly over the whole structure, with its wavelength
deliberately matched to resonate with the pattern's own spacing — and
it still produces exactly zero translation. Within Model G, at this
corner, **solitons do not entrain to an external traveling field,
resonant or not.** That's a specific, falsifiable claim, and it held
up against the best shot this project has given it.

## Honest status

- One forcing amplitude (0.5, matching every prior forcing test) and
  one phase velocity (10 units/time, lap time 100) — this doesn't rule
  out entrainment at a much stronger field or a very different speed.
  TEST_52 (launched right after this) pushes amplitude up to 100x this
  value specifically to look for where resistance might finally break.
- "Resonant" here means matching pole count to peak count exactly —
  a near-resonance sweep (passing smoothly through the matching
  wavelength rather than testing only two fixed points) hasn't been
  tried and would be the sharper version of this question.

## Files
`test51_motor_traveling_wave.py`, `test51_motor_traveling_wave_log.txt`,
`test51_poles4.json`, `test51_poles328.json` (reuses `test43_baseline.npz`).
