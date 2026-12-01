# Sim2Real — Soft Assembly (rope routing)

Work for Wanli Ma / PIRLab on soft-material assembly in simulation: policy baselines, rope stiffness sensitivity, a simple failure detector, and a retry loop.

**GitHub:** https://github.com/GadzhiAskhabaliev/Sim2Real  
**Artifacts (tables, figures, trajectories, report):** https://huggingface.co/gadzhiaskhabaliev/Sim2real

Author: Gadzhi Askhabaliev (Skoltech). Hardware used for the GPU runs: NVIDIA Tesla V100 32 GB.

---

## What is in this repository

| Path | Contents |
|------|----------|
| `report/` | PDF/HTML write-up of the study |
| `figures/` | Plots used in the report |
| `results/summary.json` | Numbers in one place |
| `code/` | Failure detector and plotting |
| `artifacts/` | Success flags, detector calibration, retry summaries, sample images and trajectories |
| `scripts/smoke_test_offline.py` | Checks that plots + detector run on the packaged sample |

The full physics stack is [Zhang et al. real2sim-eval](https://github.com/kywind/real2sim-eval) (Gaussian Splatting + PhysTwin). This repo does **not** vendor that codebase. It keeps the analysis layer, numbers, and figures so the report is checkable without re-downloading multi-GB assets.

---

## Main results (short)

1. **Baseline (27 random starts).** ACT 19/27 (70.4%). π0 13/27 (48.1%).
2. **Stiffness sweep (ACT).** Softening (0.5×) ≈ default. Stiffening (2.0×) → 25/27 (92.6%).
3. **Detector.** End-effector distance to the clip. On ACT calibration: true positive rate 62.5%, true negative rate 100%. Transfers to π0 with similar specificity.
4. **Retry (ACT, max 3 attempts, same seed).** Success on first try = success within three tries = 19/27. Retries recovered **0** extra successes, because ACT + identical seed repeats the same motion.

Details and wording: `report/Report_SimToReal_SoftAssembly.pdf`.

---

## Offline check (no GPU)

```bash
cd Sim2Real
python3 -m pip install -r requirements.txt
python3 scripts/smoke_test_offline.py
```

This regenerates the four figures, runs the detector on two packaged ACT trajectories (success / failure episodes), and confirms `results/summary.json` exists.

---

## Full simulation runs (GPU, optional)

Needs the upstream `real2sim-eval` install, CUDA, and the paper’s rope assets / policy checkpoints (see their README and Hugging Face collection).

Rough outline of what was run:

1. ACT and π0 on the paper’s 27-condition grid.
2. ACT again with PhysTwin spring scale 0.5× / 1.0× / 2.0×.
3. Calibrate the clip-distance detector on ACT successes; evaluate on π0 and stiffness runs.
4. ACT eval with early abort + up to 3 attempts per episode (`eval_policy_retry`-style loop).

Success files used for the tables live under `artifacts/success/`. Detector calibration: `artifacts/detector/`. Retry per-episode logs: `artifacts/retry/run/`.

---

## Figures

Regenerate anytime:

```bash
python3 code/plot_results.py
```

- `figures/fig1_baseline_success.png`
- `figures/fig2_stiffness_sweep.png`
- `figures/fig3_detector_metrics.png`
- `figures/fig4_retry.png`

---

## Citation / upstream

Zhang et al., *Real-to-Sim Policy Evaluation with Gaussian Splatting Soft-Body Interactions*, arXiv:2511.04665.  
https://real2sim-eval.github.io/
