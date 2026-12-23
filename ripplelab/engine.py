"""Network generation, treatment assignment and outcome simulation."""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Mapping


@dataclass(frozen=True)
class Network:
    users: tuple[int, ...]
    community: dict[int, int]
    adjacency: dict[int, frozenset[int]]

    @property
    def communities(self) -> tuple[int, ...]:
        return tuple(sorted(set(self.community.values())))


def build_network(
    users: int = 600,
    communities: int = 12,
    within_probability: float = 0.12,
    between_probability: float = 0.015,
    seed: int = 42,
) -> Network:
    """Create an undirected stochastic-block graph with stable integer IDs."""
    if users < 2:
        raise ValueError("users must be at least 2")
    if not 1 <= communities <= users:
        raise ValueError("communities must be between 1 and users")
    for name, probability in (
        ("within_probability", within_probability),
        ("between_probability", between_probability),
    ):
        if not 0.0 <= probability <= 1.0:
            raise ValueError(f"{name} must be between 0 and 1")

    rng = random.Random(seed)
    ids = tuple(range(users))
    community = {
        user: min(communities - 1, user * communities // users)
        for user in ids
    }
    adjacency: dict[int, set[int]] = {user: set() for user in ids}

    for left in range(users):
        for right in range(left + 1, users):
            same_group = community[left] == community[right]
            probability = within_probability if same_group else between_probability
            if rng.random() < probability:
                adjacency[left].add(right)
                adjacency[right].add(left)

    return Network(
        users=ids,
        community=community,
        adjacency={user: frozenset(neighbors) for user, neighbors in adjacency.items()},
    )


def _validate_share(treatment_share: float) -> None:
    if not 0.0 < treatment_share < 1.0:
        raise ValueError("treatment_share must be strictly between 0 and 1")


def assign_individual(
    network: Network,
    treatment_share: float = 0.5,
    seed: int = 7,
) -> dict[int, bool]:
    """Assign users independently; the realised split is allowed to vary."""
    _validate_share(treatment_share)
    rng = random.Random(seed)
    return {user: rng.random() < treatment_share for user in network.users}


def assign_by_community(
    network: Network,
    treatment_share: float = 0.5,
    seed: int = 7,
) -> dict[int, bool]:
    """Assign whole graph communities, preserving assignment within a block."""
    _validate_share(treatment_share)
    groups = list(network.communities)
    rng = random.Random(seed)
    rng.shuffle(groups)
    treatment_count = round(len(groups) * treatment_share)
    treated_groups = set(groups[:treatment_count])
    return {user: network.community[user] in treated_groups for user in network.users}


def _logit(probability: float) -> float:
    return math.log(probability / (1.0 - probability))


def _sigmoid(value: float) -> float:
    if value >= 0:
        z = math.exp(-value)
        return 1.0 / (1.0 + z)
    z = math.exp(value)
    return z / (1.0 + z)


def simulate_trial(
    network: Network,
    assignment: Mapping[int, bool],
    seed: int = 17,
    direct_effect_log_odds: float = 0.35,
    spillover_effect_log_odds: float = 0.65,
) -> list[dict[str, float | int | bool]]:
    """Simulate binary outcomes under direct and neighbour treatment effects.

    The direct-effect reference holds each user's realised neighbour exposure
    fixed. The spillover-only probability compares that same user with a
    hypothetical zero-treated-neighbour exposure. Both are model quantities,
    not estimates inferred from the observed outcomes.
    """
    if set(assignment) != set(network.users):
        raise ValueError("assignment must contain exactly the network's user IDs")
    if not all(isinstance(value, bool) for value in assignment.values()):
        raise ValueError("assignment values must be booleans")

    rng = random.Random(seed)
    rows: list[dict[str, float | int | bool]] = []

    for user in network.users:
        neighbors = network.adjacency[user]
        neighbor_share = (
            sum(1 for neighbor in neighbors if assignment[neighbor]) / len(neighbors)
            if neighbors else 0.0
        )
        baseline_probability = rng.uniform(0.08, 0.35)
        baseline_log_odds = _logit(baseline_probability)
        no_direct_probability = _sigmoid(
            baseline_log_odds + spillover_effect_log_odds * neighbor_share
        )
        with_direct_probability = _sigmoid(
            baseline_log_odds
            + direct_effect_log_odds
            + spillover_effect_log_odds * neighbor_share
        )
        spillover_only_probability = _sigmoid(
            baseline_log_odds + spillover_effect_log_odds * neighbor_share
        )
        zero_exposure_probability = _sigmoid(baseline_log_odds)
        outcome_probability = (
            with_direct_probability if assignment[user] else no_direct_probability
        )

        rows.append({
            "user_id": user,
            "community": network.community[user],
            "degree": len(neighbors),
            "assigned": assignment[user],
            "treated_neighbor_share": neighbor_share,
            "baseline_probability": baseline_probability,
            "outcome_probability": outcome_probability,
            "direct_effect_probability": with_direct_probability - no_direct_probability,
            "spillover_effect_probability": (
                spillover_only_probability - zero_exposure_probability
            ),
            "outcome": int(rng.random() < outcome_probability),
        })

    return rows
