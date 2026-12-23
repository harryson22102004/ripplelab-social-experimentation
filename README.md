# RippleLab

**A small laboratory for a difficult product experiment problem: users affect other users.**

Most introductory A/B testing examples assume that one person's treatment cannot change another person's outcome. That assumption is often strained in social products, marketplaces and recommendation systems. A feed change can alter what someone shares; those shares can change what their friends see.

RippleLab makes that problem inspectable. It builds a synthetic social graph, assigns users under two experimental designs, simulates direct and neighbour effects, and compares the resulting estimates over repeated trials.

The aim is not to produce a universal rule that cluster randomisation is always better. The aim is to show which estimand a design is answering, how much treatment reaches the control group, and how the answer changes when the assignment unit changes.

## A quick run

Python 3.11 or newer. The core simulator uses only the standard library.

```bash
python -m ripplelab.study --users 600 --communities 12 --repetitions 100 --seed 42 --output artifacts
python -m unittest discover -s tests -v
```

Two files are written:

- `artifacts/summary.json` — one comparison per assignment design.
- `artifacts/replications.csv` — one row per design and simulation run.

A smaller run is useful while exploring:

```bash
python -m ripplelab.study --users 120 --communities 6 --repetitions 10 --seed 7 --output scratch
```

For the optional dashboard:

```bash
pip install -e ".[dashboard]"
streamlit run ripplelab/dashboard.py
```

## What is modelled

- A stochastic-block social graph with stronger within-community than between-community connection probability.
- Individual-level assignment and community-level assignment.
- A binary outcome with a user-specific baseline probability, a direct treatment component and a neighbour-exposure component.
- The share of each user's neighbours assigned to treatment.
- Repeated simulations so that the comparison is not based on one lucky random seed.

The model is intentionally compact enough to read. The assumptions are parameters, not hidden constants scattered through the code.

## Reading the output

The primary contrast is the observed difference in outcome rates between assigned treatment and control users. RippleLab also reports a **direct-effect reference**: the average probability change from the direct treatment term while holding each user's realised neighbour exposure fixed.

Those quantities are not interchangeable under interference. Their difference is labelled `observed_minus_direct_reference`; it is not presented as a general-purpose bias estimate.

The control-group exposure diagnostic compares users with different realised shares of treated neighbours. It is descriptive. Network exposure is not randomly assigned independently of the rest of the graph, so that comparison alone does not identify a causal spillover effect.

## Scope and limitations

This is a simulation study, not an implementation of Meta's internal experimentation stack and not evidence about any live product. The generated graph has a simple community structure; real social graphs have more complicated degree distributions, overlapping communities, temporal edges and platform-specific exposure rules.

The simulator assumes partial interference through the supplied graph and a known exposure mapping. It does not model interference outside that graph, changing network membership, non-compliance, delayed outcomes or privacy constraints. Cluster assignment can also leave few independent assignment units, even when the user count is large.

Use the outputs to ask better design questions. Do not use them as a substitute for a pre-analysis plan, power calculation or domain review.

## Project map

```text
ripplelab/
  engine.py       graph generation, assignment and potential-outcome simulation
  analysis.py     experiment contrasts and exposure diagnostics
  study.py        repeated study runner and report writer
  dashboard.py    optional local view of completed studies
tests/
  test_network.py
  test_analysis.py
  test_study.py
docs/
  methodology.md  estimands, assumptions and interpretation
  decisions.md    modelling choices and known trade-offs
```

## References

The implementation is original to this repository. The following projects were useful methodological references while shaping the scope:

- [Variant](https://github.com/Arghyadevs/Variant-AB-Testing) — experiment lifecycle, assignment and statistical reporting.
- [CausalML](https://github.com/uber/causalml) — treatment-effect heterogeneity and uplift modelling.
- [DoWhy](https://github.com/py-why/dowhy) — the habit of making causal assumptions explicit and testing their implications.

No source files from those repositories are copied into RippleLab.
