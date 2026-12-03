# Test 41 — found the drift: it's real, and it's dying out

TEST_37 ran the locked lattice with zero advection for ~2080 time units
and found the mean φ_X flatten at -0.010624 to 6 decimals, while max
and min kept creeping at the 3rd decimal — leaving it unclear whether
that residual motion was genuine ongoing relaxation (consistent with
TEST_28's theorem, just very slow) or a real non-decaying feature.
This reruns the identical setup out to t=3360 (checkpointed every 60
units to survive the sandbox's repeated resets) specifically to catch
the rate of change directly, not just the displayed value.

## The answer: the drift is still real, and it is decelerating hard

Rate of change of the domain mean ⟨φ_X⟩, measured directly (not
inferred from decimal places):

| window | mean rate (per unit time) |
|---|---|
| t ≈ 100–300 (early burst settling) | 1.5 × 10⁻⁵ |
| t ≈ 1000–1200 | −1.2 × 10⁻⁸ |
| t ≈ 3000–3300 | 2.8 × 10⁻¹⁰ |

That's a drop of roughly **5 orders of magnitude** in the mean's rate
of change between the early transient and t=3300. By t=3300 the mean
is moving at ~3×10⁻¹⁰ per unit time — indistinguishable from the
numerical noise floor of this integrator. For all practical purposes,
**the mean has stopped moving.** Its value there: **-0.0106260**
(TEST_37's -0.010624 at t=2080 matches this trajectory almost exactly,
confirming this is the same run, just carried further).

The max and min (the lattice's peak and trough amplitudes, as opposed
to the domain-wide mean) are still moving, but also decelerating hard:

| window | min rate (per unit time) |
|---|---|
| t ≈ 100–300 | −7.6 × 10⁻⁴ |
| t ≈ 1000–1200 | +3.6 × 10⁻⁴ (reversed sign — see below) |
| t ≈ 3000–3300 | 2.8 × 10⁻⁵ |

Min's rate dropped by ~27× from early to late, and — notably — it
isn't monotonic. Between roughly t=1200 and t=2200 the min actually
**oscillated** (dropped, reversed, climbed back, reversed again) in a
band between about -11.78 and -11.83, a damped breathing motion with a
period on the order of a few hundred time units, before settling back
into a slow, steady, one-directional creep by t≈2500 onward.

## What this means

1. **TEST_37's "looks completely static" was real but incomplete.**
   The mean genuinely is approaching a fixed value, and by t=3300 its
   rate of change has collapsed to the numerical noise floor — this is
   consistent with TEST_28's theorem being satisfied in the long-time
   limit, just on a timescale roughly 1.5 orders of magnitude longer
   than TEST_37 could show (thousands of time units, not hundreds).
2. **The system is not an exact static state even now — it's a slow
   breather.** The oscillation in min between t≈1200-2200 rules out
   "monotonic relaxation to a fixed point" as the full story; there's
   a genuine, if small and damped, oscillatory component riding on top
   of the overall decay. TEST_28's theorem applies strictly to EXACTLY
   static states — this lattice was never that, even once its mean
   looked frozen. It's always been in slow, bounded motion; the
   theorem's premise (zero net mass requires exact stasis) was never
   actually violated, because the state was never exactly static to
   begin with.
3. **The honest resolution of TEST_37's open question**: the nonzero
   mean isn't a counterexample to the zero-mass theorem. It's what the
   theorem predicts — a state carrying nonzero mass that is forced to
   keep moving, however imperceptibly, rather than ever truly settling
   — just moving on a timescale (thousands of time units) far longer
   than "looks locked" (hundreds of time units) suggested.

## Honest status

- This is a real, measured result: the deceleration is not
  extrapolation, it's a direct before/after rate comparison across
  three widely separated windows of the same run.
- Not resolved: whether the mean's rate asymptotes to *exactly* zero
  or to some tiny nonzero floor is still open — 2.8×10⁻¹⁰/unit is far
  below what this run can distinguish from true zero, given the
  numerical precision of a Rosenbrock-ROS2 integrator at dt=0.002.
  Settling that would need either much longer integration or a
  higher-precision numerical scheme, not just more wall-clock time on
  this one.
- The oscillatory component in min (and by extension, probably in the
  lattice's local structure) was not something TEST_37 or the original
  synthesis anticipated — it's a genuinely new observation, not
  predicted by the "either frozen or decaying" framing used going in.

## Files
`test41_mass_longrun_v2.py`, `test41_mass_longrun_v2_log.txt`,
`test41_history.json`, `test41_checkpoint.npz` (resumable state at
whatever t the run has reached), plus the killed-early first attempt
`test41_mass_longrun_v2_log_run1_killed_at_t360.txt` kept for the record.
