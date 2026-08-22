from __future__ import annotations

STATUSES = (
    "Submitted",
    "Analyzed",
    "Prioritized",
    "Recommended",
    "Approved",
    "In Progress",
    "Completed",
    "Impact Measured",
)


def validate_transition(current_status: str, next_status: str) -> None:
    if next_status not in STATUSES:
        raise ValueError(f"Unknown status: {next_status}")
    if current_status not in STATUSES:
        raise ValueError(f"Unknown current status: {current_status}")
    if STATUSES.index(next_status) != STATUSES.index(current_status) + 1:
        raise ValueError(f"Status must move from {current_status} to the next lifecycle stage")
