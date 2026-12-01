---
license: mit
tags:
  - robotics
  - sim-to-real
  - soft-body
  - failure-detection
  - rope-routing
pretty_name: Sim2Real Soft Assembly Artifacts
---

# Sim2real — soft assembly artifacts

Companion data for [github.com/GadzhiAskhabaliev/Sim2Real](https://github.com/GadzhiAskhabaliev/Sim2Real).

Includes success flags, detector calibration, retry summaries, example frames, a small trajectory sample, figures, and the report PDF.

Offline check (no simulator):

```bash
git clone https://github.com/GadzhiAskhabaliev/Sim2Real.git
cd Sim2Real
pip install -r requirements.txt
python scripts/smoke_test_offline.py
```

Upstream simulator: [Zhang et al. real2sim-eval](https://github.com/kywind/real2sim-eval) (arXiv:2511.04665).
