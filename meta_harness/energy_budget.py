"""Pure arithmetic for ENERGY_BUDGET.md; no sensor, authority or live claim."""


def calculate(*, scope, idle_uj, work_uj, idle_ms, work_ms, completed,
              uncertainty_uj, evidence_verified=False):
    """Compute from externally verified, adjacent equal-duration windows.

    The caller owns sensor identity, calibration, clock, continuity (including
    reset/wrap checks), configuration, attribution and independent completion
    witness. This function does not verify any of those facts or read a meter.
    uncertainty_uj is a conservative bound on the difference of window energies.
    A CALCULATED result is arithmetic, not attestation or resource admission.
    """
    def missing(cause, **values):
        return {"state": "NO_DATA", "cause": cause, **values}

    if type(scope) is not str or scope not in ("package", "board", "wall"):
        return missing("scope_unknown")
    if evidence_verified is not True:
        return missing("evidence_not_verified")
    values = (idle_uj, work_uj, idle_ms, work_ms, completed, uncertainty_uj)
    if any(type(x) is not int or not 0 <= x < 2**63 for x in values):
        return missing("invalid_measurement")
    if idle_ms == 0 or idle_ms != work_ms:
        return missing("control_window_invalid")
    gross = work_uj / 1_000_000
    net = work_uj - idle_uj
    common = {"scope": scope, "gross_j": gross, "idle_w": idle_uj / (1000 * idle_ms)}
    if completed == 0:
        return missing("no_verified_completion", **common)
    if net <= uncertainty_uj:
        return missing("net_not_resolved", **common)
    return {"state": "CALCULATED", **common, "completed": completed,
            "gross_j_per_completion": gross / completed,
            "net_j_per_completion": net / 1_000_000 / completed,
            "net_uncertainty_j_per_completion": uncertainty_uj / 1_000_000 / completed}
