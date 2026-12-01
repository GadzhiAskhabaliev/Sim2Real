"""Clip-distance failure detector for rope-routing rollouts.

Idea: successful attempts bring the gripper near the clip; failures stay far away.
After a warmup, if the end-effector stays beyond a distance threshold for long enough,
mark the attempt as failed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple
import json

import numpy as np

CLIP_XY = np.array([0.62, 0.05], dtype=np.float64)


@dataclass
class ClipDistanceDetector:
    min_steps: int = 400
    dist_thr: float = 0.13
    consec: int = 45
    clip_xy: np.ndarray = field(default_factory=lambda: CLIP_XY.copy())

    def __post_init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self._pos: List[np.ndarray] = []
        self._far = 0
        self.fired = False
        self.fire_step: Optional[int] = None

    def update(self, ee_pos) -> bool:
        p = np.asarray(ee_pos, dtype=np.float64).reshape(-1)[:3]
        self._pos.append(p)
        t = len(self._pos) - 1
        if self.fired or t < self.min_steps:
            return self.fired

        dist = float(np.linalg.norm(p[:2] - self.clip_xy))
        if dist > self.dist_thr:
            self._far += 1
        else:
            self._far = 0

        if self._far >= self.consec:
            self.fired = True
            self.fire_step = t
        return self.fired


def load_ee_traj(episode_dir: Path) -> np.ndarray:
    files = sorted((Path(episode_dir) / "robot").glob("*.json"))
    if not files:
        raise FileNotFoundError(f"No robot/*.json under {episode_dir}")
    pos = []
    for f in files:
        with open(f) as fh:
            d = json.load(fh)
        pos.append(d["obs.ee_pos"])
    return np.asarray(pos, dtype=np.float64)


def run_on_traj(det: ClipDistanceDetector, traj: np.ndarray) -> Tuple[bool, Optional[int]]:
    det.reset()
    for p in traj:
        det.update(p)
        if det.fired:
            return True, det.fire_step
    return False, None
