from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

SEED = 42
REQUEST_COUNT = 5_000
LOCATION_COUNT = 100
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "data"

STATES = ["Tamil Nadu", "Karnataka", "Maharashtra", "West Bengal", "Telangana"]
CATEGORIES = [
    "Healthcare",
    "Education",
    "Water",
    "Roads",
    "Transportation",
    "Electricity",
    "Sanitation",
    "Housing",
    "Digital Connectivity",
    "Agriculture",
    "Public Safety",
]
ISSUES = {
    "Healthcare": ("Primary Healthcare", "healthcare access"),
    "Education": ("School Facilities", "school facilities"),
    "Water": ("Drinking Water", "drinking water"),
    "Roads": ("Road Repair", "road repair"),
    "Transportation": ("Public Transport", "public transport"),
    "Electricity": ("Power Supply", "electricity supply"),
    "Sanitation": ("Waste Management", "sanitation"),
    "Housing": ("Affordable Housing", "housing"),
    "Digital Connectivity": ("Internet Access", "internet connectivity"),
    "Agriculture": ("Irrigation", "irrigation"),
    "Public Safety": ("Street Lighting", "public safety"),
}


def write_csv(filename: str, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    with (OUTPUT_DIR / filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def build_locations() -> list[dict[str, object]]:
    locations = []
    for index in range(LOCATION_COUNT):
        state = STATES[index % len(STATES)]
        district_number = index % 20 + 1
        locations.append(
            {
                "location": f"Village {chr(65 + index // 26)}{index % 26 + 1}",
                "state": state,
                "district": f"District {district_number:02d}",
                "latitude": round(8.1 + (index % 20) * 0.42, 5),
                "longitude": round(74.2 + (index // 20) * 1.75, 5),
            }
        )
    return locations


def build_requests(locations: list[dict[str, object]], rng: random.Random) -> list[dict[str, object]]:
    rows = []
    templates = {
        "English": "Our community needs urgent {issue} support.",
        "Tamil": "எங்கள் பகுதியில் {issue} வசதி தேவை.",
        "Hindi": "हमारे क्षेत्र में {issue} की जरूरत है।",
    }
    tamil_issue = {category: "குடிநீர்" if category == "Water" else "மேம்பாடு" for category in CATEGORIES}
    hindi_issue = {category: "पीने के पानी" if category == "Water" else "सुविधाओं" for category in CATEGORIES}
    start = datetime(2025, 1, 1)
    languages = ["English", "Tamil", "Hindi"]
    for index in range(REQUEST_COUNT):
        place = rng.choice(locations)
        category = rng.choice(CATEGORIES)
        language = rng.choice(languages)
        issue = ISSUES[category][1]
        display_issue = issue if language == "English" else (tamil_issue[category] if language == "Tamil" else hindi_issue[category])
        text = templates[language].format(issue=display_issue)
        rows.append(
            {
                "request_id": f"CP-{index + 1:06d}",
                "citizen_text": text,
                "language": language,
                "translated_text": templates["English"].format(issue=issue),
                "category": category,
                "subcategory": ISSUES[category][0],
                "state": place["state"],
                "district": place["district"],
                "location": place["location"],
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "urgency": rng.choices(["Low", "Medium", "High", "Critical"], weights=[20, 35, 35, 10])[0],
                "sentiment": rng.choice(["Concerned", "Neutral", "Urgent"]),
                "timestamp": (start + timedelta(days=rng.randrange(600))).isoformat(),
                "status": rng.choice(["Submitted", "Analyzed", "Prioritized", "Recommended"]),
            }
        )
    return rows


def build_area_data(locations: list[dict[str, object]], rng: random.Random) -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]], list[dict[str, object]]]:
    infrastructure, demographics, investments, projects = [], [], [], []
    for place in locations:
        population = rng.randint(8_000, 40_000)
        water = rng.randint(35, 98)
        electricity = rng.randint(45, 99)
        internet = rng.randint(20, 92)
        road = rng.randint(25, 95)
        sanitation = rng.randint(30, 96)
        gap = round(100 - (water + electricity + internet + road + sanitation) / 5, 2)
        infrastructure.append({**place, "population": population, "water_coverage": water, "electricity_coverage": electricity, "internet_coverage": internet, "road_quality": road, "hospital_count": rng.randint(0, 5), "school_count": rng.randint(2, 14), "sanitation_coverage": sanitation, "healthcare_access": rng.randint(30, 95), "infrastructure_gap": gap})
        demographics.append({**place, "population": population, "poverty_index": rng.randint(15, 90), "vulnerability_index": rng.randint(10, 95), "children_percentage": rng.randint(12, 32), "elderly_percentage": rng.randint(5, 20), "population_density": rng.randint(100, 4_000)})
        investments.append({"location": place["location"], "sector": rng.choice(CATEGORIES), "investment_amount": rng.randint(10, 500), "investment_year": rng.randint(2021, 2025), "project_count": rng.randint(0, 8)})
        projects.append({"project_id": f"PRJ-{len(projects) + 1:04d}", "location": place["location"], "category": rng.choice(CATEGORIES), "project_name": "Community Development Initiative", "estimated_cost_crore": rng.randint(8, 60), "estimated_beneficiaries": rng.randint(1_000, 25_000), "status": rng.choice(["Recommended", "Approved", "In Progress", "Completed"])})
    return infrastructure, demographics, investments, projects


def main() -> None:
    rng = random.Random(SEED)
    OUTPUT_DIR.mkdir(exist_ok=True)
    locations = build_locations()
    write_csv("citizen_requests.csv", build_requests(locations, rng))
    area_data = build_area_data(locations, rng)
    for filename, rows in zip(("infrastructure.csv", "demographics.csv", "investments.csv", "projects.csv"), area_data):
        write_csv(filename, rows)
    print(f"Generated {REQUEST_COUNT} requests across {len(locations)} locations in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
