# 6G Vehicle Handover Simulation

A Python/Streamlit simulation comparing **core-network re-authentication** with **local MEC pre-authentication** for vehicle handovers in 6G networks.

> **This is a simulation.** All latencies come from adjustable model parameters (assumed values), not from real network measurements.

![Dashboard](docs/dashboard.png)

## Background

When a connected vehicle moves between cells, it has to be re-authenticated at every handover. If that goes through a central core network, each handover adds latency, which is a problem for autonomous vehicles. This project models an alternative: the **Multi-Access Edge Computing (MEC)** node of the next cell receives an **ephemeral credential ahead of time**, based on the vehicle's predicted trajectory, so authentication can be verified locally.

It is part of our Innovative Design Project on ultra-low latency handover and slice security for 6G vehicular networks (VIT Vellore).

## What the model does

- A vehicle drives along a straight road at a chosen speed through equally sized cells. Each cell boundary crossing is one handover.
- **Baseline:** every handover re-authenticates through the core network (latency drawn from a normal distribution).
- **Proposed:** the next cell's MEC holds a pre-issued ephemeral credential and verifies it locally (much lower latency).
- **Fallback:** the proposed method falls back to full core re-authentication when
  - the trajectory prediction is wrong (probability = `1 - prediction accuracy`), or
  - the vehicle is too fast for the credential to be provisioned in time (`speed x provisioning time > prediction horizon`).

## Default parameters

| Parameter | Default | Notes |
|---|---|---|
| Vehicle speed | 80 km/h | adjustable 10-200 km/h |
| Cell diameter | 500 m | adjustable |
| Road length | 10,000 m | adjustable |
| Baseline re-auth latency | 35 ms (std 5 ms) | assumed |
| Local MEC verification | 0.6 ms (std 0.1 ms) | assumed |
| Trajectory prediction accuracy | 95% | assumed |
| Credential provisioning time | 2 s | assumed |
| Prediction horizon | 100 m | assumed |

## Example result (default settings, seed 0)

| | Mean | 95th percentile |
|---|---|---|
| Baseline | ~33.8 ms | ~39.9 ms |
| Proposed | ~0.6 ms | ~0.7 ms |

19 handovers, about a 98% reduction in mean handover latency **under these modeled conditions**. Change the sidebar values to see how the result depends on the assumptions.

## Run it

```bash
git clone https://github.com/<dhruvidronawat1-bot>/6g-handover-preauth-simulation.git
cd 6g-handover-preauth-simulation
pip install -r requirements.txt
streamlit run app.py
```

The dashboard shows per-handover latency, mean and 95th-percentile summaries, a mean-latency-vs-speed chart, and a downloadable CSV log.

## Limitations

- Latency values are assumptions, not measurements from a real or emulated network.
- Straight-road, constant-speed mobility and equal-sized cells only.
- Trajectory prediction is modeled as a single accuracy probability.
- The security of the pre-authentication scheme itself (credential issuance, encryption, revocation) is not simulated here.

## Future work

- Replace assumed latencies with values from the literature or an emulated network (for example ns-3).
- More realistic mobility (variable speed, turns, handover between overlapping cells).
- Model credential encryption and expiry costs.

## Tech

Python, Streamlit, NumPy, pandas

## License

MIT
