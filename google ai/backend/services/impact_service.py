from __future__ import annotations


def simulated_impact(category: str, request_count: int, population: int) -> dict[str, float | int | str]:
    before_coverage = 38 if category == "Water" else 45
    after_coverage = 82 if category == "Water" else 78
    before_complaints = request_count
    after_complaints = max(20, round(request_count * 0.17))
    coverage_improvement = round(after_coverage - before_coverage, 1)
    complaint_reduction = round((before_complaints - after_complaints) / before_complaints * 100, 1) if before_complaints else 0
    impact_score = round((coverage_improvement + complaint_reduction) / 2, 1)
    return {
        "category": category,
        "population_reached": int(population * 0.8),
        "before_coverage": before_coverage,
        "after_coverage": after_coverage,
        "before_complaints": before_complaints,
        "after_complaints": after_complaints,
        "coverage_improvement": coverage_improvement,
        "complaint_reduction": complaint_reduction,
        "impact_score": impact_score,
    }
