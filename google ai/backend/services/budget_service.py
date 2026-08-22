from __future__ import annotations

from itertools import combinations


def optimize_portfolio(projects: list[dict[str, float]], budget: float) -> dict[str, object]:
    best_projects: tuple[dict[str, float], ...] = ()
    best_impact = -1.0
    for size in range(len(projects) + 1):
        for selection in combinations(projects, size):
            total_cost = sum(project["cost"] for project in selection)
            if total_cost > budget:
                continue
            impact = sum(project["beneficiaries"] * project["priority"] for project in selection)
            if impact > best_impact:
                best_projects = selection
                best_impact = impact
    total_cost = sum(project["cost"] for project in best_projects)
    return {
        "selected_projects": list(best_projects),
        "total_cost": round(total_cost, 2),
        "remaining_budget": round(budget - total_cost, 2),
        "estimated_beneficiaries": int(sum(project["beneficiaries"] for project in best_projects)),
        "expected_impact_score": round(best_impact / 100_000, 2),
    }
