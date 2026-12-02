"""
6G Vehicle Handover Latency Simulation
Baseline (core-network re-authentication) vs. Local MEC Pre-Authentication

Run:  pip install -r requirements.txt
      streamlit run app.py

NOTE: latencies come from the model parameters in the sidebar (assumed values),
not from real network measurements. Describe results as "simulated".
"""
import numpy as np
import pandas as pd


# ---------------------------------------------------------------- model ----
def simulate(speed_kmh, cell_diameter_m, road_length_m, base_mean_ms, base_sd_ms,
             mec_mean_ms, mec_sd_ms, pred_accuracy, provision_s, horizon_m, seed=0):
    """Vehicle drives along a straight road through equal-sized cells.
    Each cell boundary crossing is one handover. Returns a DataFrame (one row per handover)."""
    rng = np.random.default_rng(seed)
    v = speed_kmh / 3.6                                   # m/s
    boundaries = np.arange(cell_diameter_m, road_length_m, cell_diameter_m)
    n = len(boundaries)
    if n == 0:
        return pd.DataFrame(columns=["handover", "time_s", "position_m", "baseline_ms", "proposed_ms", "fallback"])
    times = boundaries / v

    # Baseline: full re-authentication via the core network at every handover
    baseline = np.clip(rng.normal(base_mean_ms, base_sd_ms, n), 1.0, None)

    # Proposed: the next cell's MEC is given an ephemeral credential ahead of time, based on the
    # predicted trajectory. Provisioning takes `provision_s`, so the vehicle must be predictable
    # at least v * provision_s metres before the boundary; if that exceeds the prediction horizon
    # (or the prediction is wrong) the handover falls back to full core re-authentication.
    local = np.clip(rng.normal(mec_mean_ms, mec_sd_ms, n), 0.05, None)
    predicted_ok = rng.random(n) < pred_accuracy
    in_horizon = v * provision_s <= horizon_m
    use_local = predicted_ok & in_horizon
    proposed = np.where(use_local, local, baseline)

    return pd.DataFrame({
        "handover": np.arange(1, n + 1),
        "time_s": times.round(2),
        "position_m": boundaries,
        "baseline_ms": baseline.round(3),
        "proposed_ms": proposed.round(3),
        "fallback": ~use_local,
    })


def summarize(df):
    if df.empty:
        return {}
    return {
        "handovers": len(df),
        "baseline_mean_ms": df.baseline_ms.mean(),
        "proposed_mean_ms": df.proposed_ms.mean(),
        "baseline_p95_ms": df.baseline_ms.quantile(.95),
        "proposed_p95_ms": df.proposed_ms.quantile(.95),
        "reduction_pct": 100 * (1 - df.proposed_ms.mean() / df.baseline_ms.mean()),
        "fallback_pct": 100 * df.fallback.mean(),
    }


# ------------------------------------------------------------------- UI ----
def main():
    import streamlit as st
    st.set_page_config(page_title="6G Handover Simulation", layout="wide")
    st.title("6G Vehicle Handover: Core Re-Authentication vs. Local MEC Pre-Authentication")
    st.caption("Simulation. Latencies come from the assumed parameters in the sidebar, not real network measurements.")

    with st.sidebar:
        st.header("Scenario")
        speed = st.slider("Vehicle speed (km/h)", 10, 200, 80, 5)
        cell = st.slider("Cell diameter (m)", 100, 2000, 500, 50)
        road = st.slider("Road length (m)", 1000, 20000, 10000, 500)
        st.header("Baseline (core network)")
        bm = st.slider("Mean re-auth latency (ms)", 5.0, 100.0, 35.0, 0.5)
        bs = st.slider("Std dev (ms)", 0.0, 20.0, 5.0, 0.5)
        st.header("Proposed (local MEC)")
        mm = st.slider("Mean local verification (ms)", 0.1, 5.0, 0.6, 0.1)
        ms = st.slider("Std dev (ms) ", 0.0, 2.0, 0.1, 0.05)
        acc = st.slider("Trajectory prediction accuracy", 0.5, 1.0, 0.95, 0.01)
        prov = st.slider("Credential provisioning time (s)", 0.5, 5.0, 2.0, 0.5)
        hor = st.slider("Prediction horizon (m)", 20, 300, 100, 10)
        seed = st.number_input("Random seed", 0, 9999, 0)

    df = simulate(speed, cell, road, bm, bs, mm, ms, acc, prov, hor, int(seed))
    s = summarize(df)
    if not s:
        st.warning("Road is shorter than one cell, so there are no handovers. Increase road length or reduce cell size.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Handovers", s["handovers"])
    c2.metric("Baseline mean", f"{s['baseline_mean_ms']:.1f} ms")
    c3.metric("Proposed mean", f"{s['proposed_mean_ms']:.2f} ms", f"-{s['reduction_pct']:.1f}%")
    c4.metric("Fallbacks to core auth", f"{s['fallback_pct']:.1f}%")

    st.subheader("Latency at each handover")
    st.line_chart(df.set_index("handover")[["baseline_ms", "proposed_ms"]])

    left, right = st.columns(2)
    with left:
        st.subheader("Summary")
        st.table(pd.DataFrame({
            "Mean (ms)": [s["baseline_mean_ms"], s["proposed_mean_ms"]],
            "95th percentile (ms)": [s["baseline_p95_ms"], s["proposed_p95_ms"]],
        }, index=["Baseline", "Proposed"]).round(2))
    with right:
        st.subheader("Mean latency vs. vehicle speed")
        speeds = list(range(10, 201, 10))
        rows = []
        for sp in speeds:
            d = simulate(sp, cell, road, bm, bs, mm, ms, acc, prov, hor, int(seed))
            if not d.empty:
                rows.append({"speed_kmh": sp, "Baseline": d.baseline_ms.mean(), "Proposed": d.proposed_ms.mean()})
        st.line_chart(pd.DataFrame(rows).set_index("speed_kmh"))

    with st.expander("Handover log"):
        st.dataframe(df, use_container_width=True)
        st.download_button("Download CSV", df.to_csv(index=False), "handover_results.csv")


if __name__ == "__main__":
    main()
