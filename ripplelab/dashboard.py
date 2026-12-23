"""Optional local view of a completed RippleLab study."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st


SUMMARY_PATH = Path("artifacts/summary.json")


def main() -> None:
    st.set_page_config(page_title="RippleLab", layout="wide")
    st.title("RippleLab")
    st.caption("What changes when the randomisation unit changes on a connected graph?")

    if not SUMMARY_PATH.exists():
        st.warning("Run python -m ripplelab.study first. No study summary was found.")
        st.stop()

    report = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    study = report["study"]
    designs = report["designs"]

    st.write(
        f"{study['repetitions']} repetitions · {study['users_per_replication']} users "
        f"per repetition · {study['communities']} graph communities · seed {study['seed']}"
    )

    individual = designs["individual"]
    community = designs["community"]
    left, right = st.columns(2)
    left.metric(
        "Mean individual-assignment contrast",
        f"{individual['mean_observed_itt']:.4f}",
    )
    right.metric(
        "Mean community-assignment contrast",
        f"{community['mean_observed_itt']:.4f}",
    )

    st.subheader("Assignment design comparison")
    chart_rows = {
        "Individual assignment": individual,
        "Community assignment": community,
    }
    st.dataframe(
        [
            {"design": name, **values}
            for name, values in chart_rows.items()
        ],
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Neighbour exposure among control users")
    st.bar_chart({
        "Individual assignment": individual["mean_control_neighbor_exposure"],
        "Community assignment": community["mean_control_neighbor_exposure"],
    })

    st.info(
        "The control-exposure comparison is descriptive. It is not a causal "
        "spillover estimate, and the direct-effect reference is available only "
        "because the simulator knows its own data-generating process."
    )


if __name__ == "__main__":
    main()
