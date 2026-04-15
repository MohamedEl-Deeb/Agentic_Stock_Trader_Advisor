from __future__ import annotations


def calibration_error(observations: list[tuple[float, bool]]) -> float:
    if not observations:
        return 0.0
    err = 0.0
    for confidence, success in observations:
        err += abs(confidence - (1.0 if success else 0.0))
    return err / len(observations)
