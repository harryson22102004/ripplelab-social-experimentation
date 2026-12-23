"""Command-line runner for the RippleLab simulation study."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .analysis import (
    difference_in_means,
    interference_diagnostic,
    sample_ratio_mismatch,
    summarize_replications,
)
from .engine import (
    assign_by_community,
    assign_individual,
    build_network,
    simulate_trial,
)


def run_study(
    users: int = 600,
    communities: int = 12,
    repetitions: int = 100,
    seed: int = 42,
) -> dict[str, object]:
    if repetitions < 1:
        raise ValueError("repetitions must be at least 1")
    if users < communities or communities < 2:
        raise ValueError("use at least two communities and at least one user per community")

    replications: list[dict[str, object]] = []
    for replication in range(repetitions):
        trial_seed = seed + replication * 101
        network = build_network(
            users=users,
            communities=communities,
            seed=trial_seed,
        )
        for design in ("individual", "community"):
            assignment_seed = trial_seed + (1 if design == "individual" else 2)
            outcome_seed = trial_seed + (11 if design == "individual" else 12)
            if design == "individual":
                assignment = assign_individual(network, seed=assignment_seed)
            else:
                assignment = assign_by_community(network, seed=assignment_seed)

            rows = simulate_trial(network, assignment, seed=outcome_seed)
            contrast = difference_in_means(rows)
            exposure = interference_diagnostic(rows)
            direct_reference = sum(
                float(row["direct_effect_probability"]) for row in rows
            ) / len(rows)
            control_exposure = sum(
                float(row["treated_neighbor_share"])
                for row in rows if not bool(row["assigned"])
            ) / max(1, sum(1 for row in rows if not bool(row["assigned"])))
            allocation = sample_ratio_mismatch(list(assignment.values()))

            replications.append({
                "design": design,
                "replication": replication + 1,
                "observed_itt": float(contrast["estimate"]),
                "direct_effect_reference": direct_reference,
                "observed_minus_direct_reference": (
                    float(contrast["estimate"]) - direct_reference
                ),
                "control_neighbor_exposure": control_exposure,
                "control_outcome_rate": float(contrast["control_mean"]),
                "treatment_outcome_rate": float(contrast["treatment_mean"]),
                "control_n": int(contrast["control_n"]),
                "treatment_n": int(contrast["treatment_n"]),
                "ci_95_low": float(contrast["ci_95_low"]),
                "ci_95_high": float(contrast["ci_95_high"]),
                "control_exposure_diagnostic": exposure["observed_spillover_difference"],
                "allocation_flagged": bool(allocation["flagged"]),
                "observed_treatment_share": float(allocation["observed_treatment_share"]),
            })

    designs: dict[str, object] = {}
    for design in ("individual", "community"):
        selected = [row for row in replications if row["design"] == design]
        designs[design] = summarize_replications(selected)

    return {
        "study": {
            "users_per_replication": users,
            "communities": communities,
            "repetitions": repetitions,
            "seed": seed,
            "designs": ["individual", "community"],
        },
        "designs": designs,
        "replications": replications,
    }


def write_study(result: dict[str, object], output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    summary = {key: value for key, value in result.items() if key != "replications"}
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    rows = result["replications"]
    if not rows:
        raise ValueError("study has no replication rows")
    with (output / "replications.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a network-interference experiment study.")
    parser.add_argument("--users", type=int, default=600)
    parser.add_argument("--communities", type=int, default=12)
    parser.add_argument("--repetitions", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("artifacts"))
    args = parser.parse_args()

    result = run_study(
        users=args.users,
        communities=args.communities,
        repetitions=args.repetitions,
        seed=args.seed,
    )
    write_study(result, args.output)
    print(f"Wrote {len(result['replications'])} replication rows to {args.output}")
    for name, values in result["designs"].items():
        print(
            f"{name:>10}: mean ITT={values['mean_observed_itt']:.4f}, "
            f"mean direct reference={values['mean_direct_effect_reference']:.4f}, "
            f"control neighbour exposure={values['mean_control_neighbor_exposure']:.4f}"
        )


if __name__ == "__main__":
    main()
