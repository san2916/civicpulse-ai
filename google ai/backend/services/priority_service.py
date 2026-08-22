from __future__ import annotations

from pathlib import Path

import pandas as pd

WEIGHTS = {
    "citizen_demand": 0.30,
    "infrastructure_gap": 0.25,
    "population_impact": 0.20,
    "vulnerability": 0.15,
    "investment_gap": 0.10,
}


def _normalize(values: pd.Series) -> pd.Series:
    minimum = values.min()
    maximum = values.max()
    if maximum == minimum:
        return pd.Series(50.0, index=values.index)
    return (values - minimum) / (maximum - minimum) * 100


def priority_level(score: float) -> str:
    if score >= 80:
        return "Critical"
    if score >= 60:
        return "High"
    if score >= 40:
        return "Medium"
    return "Low"


def load_priority_table(data_dir: Path) -> pd.DataFrame:
    requests = pd.read_csv(data_dir / "citizen_requests.csv")
    infrastructure = pd.read_csv(data_dir / "infrastructure.csv")
    demographics = pd.read_csv(data_dir / "demographics.csv")
    investments = pd.read_csv(data_dir / "investments.csv")

    demand = requests.groupby("location", as_index=False).agg(
        request_count=("request_id", "count"),
        top_issue=("category", lambda values: values.mode().iat[0]),
    )
    table = demand.merge(infrastructure, on="location", how="left", suffixes=("", "_infra"))
    table = table.merge(
        demographics[["location", "poverty_index", "vulnerability_index"]],
        on="location",
        how="left",
    )
    investment_totals = investments.groupby("location", as_index=False)["investment_amount"].sum()
    table = table.merge(investment_totals, on="location", how="left")

    table["citizen_demand"] = _normalize(table["request_count"])
    table["population_impact"] = _normalize(table["population"])
    table["vulnerability"] = table["vulnerability_index"].fillna(0)
    table["investment_gap"] = 100 - _normalize(table["investment_amount"].fillna(0))
    table["infrastructure_gap"] = table["infrastructure_gap"].fillna(0).clip(0, 100)
    table["priority_score"] = sum(table[name] * weight for name, weight in WEIGHTS.items())
    table["priority_score"] = table["priority_score"].round(2)
    table["priority"] = table["priority_score"].map(priority_level)
    return table.sort_values("priority_score", ascending=False).reset_index(drop=True)
