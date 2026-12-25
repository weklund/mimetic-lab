# E2 · Endogenous hostility and nonlinear amplification

## Registered decision

Test [L2](../../claims/claims.yaml) at **each** N in 5, 10 and 20. Run 20 seeds per cell. The full arm must reach a single victim in at least 11 runs, no mediation in at most 1, and linear copying in at most 1. All nine checks must pass. A count of 10 fails the first test and 2 fails either ablation. Missing, duplicate or invalid trials invalidate scoring. Record failure at these settings even if another size succeeds. No pooling, parameter search, replacement seeds or post hoc extension of the horizon. N = 40 and the other arms are descriptive.

A hit is the first post-decay, pre-removal state where every person except v targets v. Count abstentions against unanimity. The victim's own choice is free. Stop on the first expulsion trigger or after 600 synchronous rounds. The trigger is at least min(0.95, (N−1)/N) of the **other N−1 people**, eligible immediately. Keep the exact-hit flag separate. At 40, 38 votes can trigger removal without an exact hit. No later, smaller group can rescue a failed run. Post-removal dynamics belong to E3.

## Inputs

Use [minimal model v0](minimal-model-v0.md), H3, SELF off and recognition off. This is the lab's finite E2 experiment. It does not score Black's simulation, establish that a parameter is necessary in general, or test people.

- Seed IDs 0 through 19 at each N. Use the same network, starting assignment and indexed random draws across arms. Graphs use NetworkX connected Watts–Strogatz with seed ID, p = 0.15 and k = 4, 6, 6, 6 respectively. These k and p values follow [the pinned small-N code](https://github.com/maxwell-black/mimetic-desire-simulation/blob/89e7bbb57db62e3c830a8ca672a0805080df3970/small_n_utils.py#L42-L50). The five-person graph is complete.
- NumPy PCG64 with entropy [N, seed]. Spawn separate initialization, update and seeded-control streams. Assign M = floor(N/2) objects to distinct uniform holders. Each person independently picks a uniform neighbor as model and a uniform object as desire. Count realized prestige immediately as followers plus a holding bonus of one. These draws need not give everyone equal prestige. No initial targets except in the seeded control.
- Lab choices where v0 left values open: μ = 0.10, β = 1, α = 0.15, η = 0.10, τ = 1, λ = 0.50, γ = 2 and δ = 0.02. Squaring gives a simple nonlinear contrast to linear weights. Positive decay permits abstention. These are design choices, with no empirical calibration.

| Arm | Change from full | Use |
|---|---|---|
| full | None | L2 |
| no_mediation | λ = 0 | L2 |
| linear | γ = 1 | L2 |
| neither | λ = 0 and γ = 1 | Factorial comparison |
| no_prestige | β = 0 | Uniform model resampling |
| all_near | Remove the prestige-distance restriction | Rivalry control |
| seeded | Random non-self targets at time zero, skip stages 1–3 | Seeded contrast |
| no_rivalry | η = 0 | Negative control for spontaneous hostility |
| no_desire_copy | α = 0 | Separates initial scarcity from borrowed desire |

## Simultaneous transition

Every actor reads the old state. Compose each actor’s own proposals in stage order. No actor observes a neighbor's new choice in that round. Each round consumes a fixed set of uniforms per actor even when a switch is off. Sort candidate IDs before sampling.

1. With probability μ resample the model with weights (1 + prestige)^β. Independently with probability α copy the old model's old desire.
2. When the desired object's holder is another person within τ in prestige, draw independent Bernoulli(η) proposals for the desirer targeting the holder and vice versa. The holder need not be a graph neighbor. Resolve concurrent proposals to one actor uniformly over distinct proposed targets. Keep the previous target if no proposal arrives.
3. With probability λ replace that provisional choice by the old model's old target if present and legal. H3 samples among non-self targets, with weight (old neighbor count + one for the provisional choice)^γ. An empty candidate set leaves the actor abstaining. The provisional choice is the only within-round input to H3. Then clear each target independently with probability δ.
4. Observe the full population before any deletion. Count first observed hostility, first exact hit, trigger time, and victim features at the trigger. Record modal agreement among eligible actors separately from the fraction among all non-victims. Save the per-round series for replay.

The procedure tests whether hostility arises given the rivalry rule. It assumes a pathway from competition to hostility. The no-rivalry arm must remain target-free. Report matched hit counts, including gains and losses versus the full model, and median time among hits. No assumption about text status changes. The O8 and O11 literature review and the wider M4 model remain open.

## Recording conventions

Round zero is initialization. In the seeded contrast it can supply first hostility but only rounds 1 through 600 are scored. Resolve ties for the most targeted person by lowest ID. Use one-based times for updates. Save the target vector at every update and initial conditions with a deterministic replay command. The first trigger ends E2 just before deletion. At the trigger record degree, follower count, prestige rank (one plus the number with higher prestige), whether the target holds an object desired by another agent, and whether the person was targeted at the first observed hostility. Report the median of first-hit rounds conditional on exact hits. Gain means the full run hits and the paired control misses. Loss is the reverse.
