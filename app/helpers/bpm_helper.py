from typing import Tuple

import numpy as np


def calculate_bpm_with_confidence(beats: np.ndarray, min_bpm: int, max_bpm: int) -> Tuple[float, float]:
    """
    Calculate BPM with confidence score - essential for song analysis
    Guitar can have irregular rhythms that need confidence checking
    """
    if len(beats) < 2:
        return (min_bpm + max_bpm) / 2, 0.0

    # Calculate intervals between beats
    intervals = np.diff(beats)

    if len(intervals) == 0:
        return (min_bpm + max_bpm) / 2, 0.0

    # Use median since guitar may have complex rhythms
    median_interval = np.median(intervals)
    bpm = 60.0 / median_interval

    # Clamp to range
    bpm = np.clip(bpm, min_bpm, max_bpm)

    # Calculate confidence
    if len(intervals) > 1:
        # Coefficient of variation (lower = more consistent = higher confidence)
        mean_interval = np.mean(intervals)
        std_interval = np.std(intervals)

        if mean_interval > 0:
            cv = std_interval / mean_interval
            # Cofidence range 0 to 1
            confidence = 1.0 / (1.0 + cv)
            confidence = np.clip(confidence, 0.0, 1.0)
        else:
            confidence = 0.0
    else:
        confidence = 0.5

    return float(bpm), float(confidence)

