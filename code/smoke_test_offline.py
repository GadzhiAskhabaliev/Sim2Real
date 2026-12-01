#!/usr/bin/env python3
"""Offline smoke test: detector + plots + packaged trajectory sample.

Does not require a GPU or the full real2sim-eval stack.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

from failure_detector import ClipDistanceDetector, load_ee_traj, run_on_traj  # noqa: E402


def main() -> int:
    # 1) regenerate figures
    import plot_results

    plot_results.main()

    # 2) detector on packaged ACT sample (episode 0 fail, episode 1 success)
    sample = ROOT / "artifacts" / "traj_sample" / "act_baseline_sample"
    cal = json.loads((ROOT / "artifacts" / "detector" / "act_baseline_calibrated.json").read_text())["chosen"]
    det = ClipDistanceDetector(
        dist_thr=float(cal["dist_thr"]),
        min_steps=int(cal["min_steps"]),
        consec=int(cal["consec"]),
    )

    ep0 = sample / "episode_0000"
    ep1 = sample / "episode_0001"
    if not ep0.exists() or not ep1.exists():
        print("MISSING sample episodes under", sample)
        return 1

    f0, s0 = run_on_traj(det, load_ee_traj(ep0))
    f1, s1 = run_on_traj(det, load_ee_traj(ep1))
    print(f"episode_0000 (expected fail-ish): fired={f0} step={s0}")
    print(f"episode_0001 (expected success): fired={f1} step={s1}")

    # On the full baseline, ep0 failed success metric and was a detector FN (completed without fire).
    # ep1 succeeded and must not fire.
    if f1:
        print("FAIL: detector fired on successful episode_0001")
        return 1

    summary = ROOT / "results" / "summary.json"
    if not summary.exists():
        print("FAIL: missing results/summary.json")
        return 1

    figs = list((ROOT / "figures").glob("fig*.png"))
    if len(figs) < 4:
        print("FAIL: expected 4 figures, got", len(figs))
        return 1

    print("SMOKE_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
