# Modelling decisions

## Why use a graph generator instead of a fixed downloaded network?

The experiment needs known assignment and exposure mechanisms. A generated graph makes the assumptions reproducible and avoids implying that a third-party social graph is representative of any live platform.

## Why keep assignment and outcome generation separate?

The separation makes it possible to change the randomisation design without silently changing the outcome model. The same graph can be reused when comparing designs within a replication.

## Why use a direct-effect reference rather than call the observed gap “bias”?

With interference, the difference in means may target a design-dependent assignment contrast. Comparing it with a model-based direct effect is informative, but calling the difference bias without naming the target estimand would be imprecise.

## Why is the peer-exposure diagnostic descriptive?

The fraction of treated neighbours is a post-assignment exposure. Conditioning on it can select users with different network positions. The diagnostic is a warning light, not a causal estimate.

## Deliberate omissions

The first release does not implement a sophisticated graph partitioner, CUPED, an AI-generated analyst narrative or a live tracking SDK. Those features would add surface area before the simulation assumptions and output semantics are stable.
