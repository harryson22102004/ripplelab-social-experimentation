# Methodology notes

## Question

How does the unit of randomisation change what a product experiment measures when treatment can travel across a social graph?

The experiment is simulated rather than run on a real service. The graph, assignments and outcomes are all generated from a fixed seed so that the complete run can be repeated.

## Population and graph

Users are assigned to non-overlapping blocks. Each possible pair has a higher probability of an edge when both users are in the same block. The graph is undirected and has no self-edges.

This is a deliberately simple stochastic-block model. It creates enough structure to make neighbour exposure visible without pretending to reproduce a production social graph.

## Assignment designs

**Individual assignment** draws a Bernoulli treatment indicator for every user.

**Community assignment** shuffles the graph's community labels and assigns whole communities. This reduces within-community mixing of treatment and control, but it also means the effective number of randomisation units is the number of communities, not the number of users.

Both designs use the same target treatment share. Their realised shares can differ because individual assignment is random and community assignment operates on a finite number of blocks.

## Outcome model

Each user receives a baseline conversion probability sampled between 0.08 and 0.35. The probability is transformed to log-odds, then adjusted by:

- a direct treatment coefficient when the user is assigned to treatment;
- a spillover coefficient multiplied by the share of the user's neighbours assigned to treatment.

The observed outcome is a Bernoulli draw from that probability. This gives each user a direct-effect reference at their realised neighbour exposure and a separate model quantity for exposure relative to zero treated neighbours.

The coefficients are intentionally exposed as function parameters in `simulate_trial`. They are not estimated from the generated outcomes.

## Estimands and interpretation

The observed difference in means compares everyone assigned to treatment with everyone assigned to control. Under interference, that contrast can combine direct and indirect exposure differences induced by the assignment design.

The direct-effect reference asks a narrower model question: for each user, how much would the outcome probability change if their own treatment indicator changed while their realised neighbour exposure stayed fixed? The simulation can calculate this because it knows the data-generating process. A real analyst would not know this reference value.

The control-group exposure diagnostic compares observed outcomes among control users with high and low treated-neighbour shares. It is useful for checking whether outcomes vary with exposure. It is not a causal spillover estimator: users with different peer exposure can differ in other ways as well.

## Repeated runs

A single simulation is a demonstration, not evidence. The study runner repeats the exercise under independent seeds and reports the distribution of experiment contrasts across runs. The between-replication standard deviation is not the standard error of a single experiment.

## What is not covered

The model does not include changing graph membership, directed recommendations, multiple overlapping networks, non-compliance, treatment take-up, time-varying exposure, interference beyond observed edges or privacy-preserving measurement. It also does not implement a formal randomisation-inference procedure or a cluster-robust confidence interval.

These are natural next research steps. They should be added with tests and a clearly stated estimand rather than hidden behind a dashboard toggle.
