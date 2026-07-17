from __future__ import annotations

import csv
import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parent
random.seed(6502026)

departments = [
    ("Cardiology", "Cardiac Sciences"),
    ("Nephrology", "Renal Sciences"),
    ("Urology", "Surgical Sciences"),
    ("Emergency", "Emergency Medicine"),
    ("Orthopedics", "Surgical Sciences"),
    ("Neurology", "Neurosciences"),
    ("ICU", "Critical Care"),
    ("Laboratory", "Diagnostics"),
    ("Radiology", "Diagnostics"),
    ("Pharmacy", "Retail and Inpatient")
]

doctors = [
    ("D001", "Dr. Meera Rao", "Cardiology"),
    ("D002", "Dr. Arjun Menon", "Nephrology"),
    ("D003", "Dr. Priya Shah", "Urology"),
    ("D004", "Dr. Karthik Iyer", "Emergency"),
    ("D005", "Dr. Farah Khan", "Orthopedics"),
    ("D006", "Dr. Vivek Nair", "Neurology"),
    ("D007", "Dr. Nandita Bose", "ICU"),
    ("D008", "Dr. Ramesh Pillai", "Laboratory"),
    ("D009", "Dr. Latha Srinivasan", "Radiology")
]

cities = ["Chennai", "Coimbatore", "Bengaluru", "Hyderabad", "Madurai", "Trichy"]
payers = ["Cash", "Insurance", "Corporate", "Package"]
genders = ["Female", "Male", "Other"]
visit_types = ["OP", "IP", "Emergency", "Daycare"]
diagnoses = ["I25.10", "N18.9", "N20.0", "S72.0", "G40.9", "J18.9", "E11.9", "A41.9"]
procedures = ["CARD-CATH", "DIALYSIS", "URS", "TKA", "MRI-BRAIN", "CT-CHEST", "LAB-CBC", "VENT-CARE"]


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_sample() -> dict[str, list[dict[str, object]]]:
    start = date(2026, 4, 1)
    patients: list[dict[str, object]] = []
    visits: list[dict[str, object]] = []
    billing: list[dict[str, object]] = []
    budgets: list[dict[str, object]] = []
    quality_events: list[dict[str, object]] = []
    inventory: list[dict[str, object]] = []
    ar_aging: list[dict[str, object]] = []

    for index in range(1, 241):
        patients.append(
            {
                "patient_key": f"P{index:05d}",
                "age": random.randint(1, 88),
                "age_band": random.choice(["0-17", "18-30", "31-45", "46-60", "61+"]),
                "gender": random.choice(genders),
                "city": random.choice(cities),
                "state": random.choice(["Tamil Nadu", "Karnataka", "Telangana"]),
                "country": "India",
                "patient_category": random.choice(["General", "Senior Citizen", "Corporate", "International"])
            }
        )

    for month in range(4, 8):
        period_start = date(2026, month, 1)
        for dept_name, service_line in departments:
            plan = random.randint(75, 320) * 100000
            actual = round(plan * random.uniform(0.86, 1.18), 2)
            budgets.append(
                {
                    "period_start": period_start.isoformat(),
                    "department": dept_name,
                    "service_line": service_line,
                    "budget_amount": plan,
                    "actual_amount": actual,
                    "variance_amount": round(actual - plan, 2),
                    "approval_status": random.choice(["Approved", "Pending Revision", "CFO Review"])
                }
            )

    for index in range(1, 721):
        doctor_code, doctor_name, dept = random.choice(doctors)
        visit_date = start + timedelta(days=random.randint(0, 107))
        visit_type = random.choices(visit_types, weights=[55, 25, 14, 6], k=1)[0]
        patient = random.choice(patients)
        visit_id = f"V{index:06d}"
        payer = random.choices(payers, weights=[42, 31, 18, 9], k=1)[0]
        amount_base = {
            "OP": random.randint(800, 4500),
            "IP": random.randint(45000, 380000),
            "Emergency": random.randint(2500, 85000),
            "Daycare": random.randint(12000, 95000)
        }[visit_type]
        gross = round(amount_base * random.uniform(0.9, 1.3), 2)
        discount = round(gross * random.choice([0, 0.03, 0.05, 0.08]), 2)
        net = round(gross - discount, 2)
        cost = round(net * random.uniform(0.48, 0.76), 2)
        visits.append(
            {
                "visit_id": visit_id,
                "patient_key": patient["patient_key"],
                "department": dept,
                "doctor_code": doctor_code,
                "doctor_name": doctor_name,
                "visit_type": visit_type,
                "visit_started_at": datetime.combine(visit_date, datetime.min.time()).replace(hour=random.randint(7, 22)).isoformat(),
                "payer_type": payer,
                "city": patient["city"],
                "diagnosis_code": random.choice(diagnoses),
                "procedure_code": random.choice(procedures),
                "admission_type": random.choice(["Elective", "Emergency", "Referral", "Transfer"])
            }
        )
        billing.append(
            {
                "bill_id": f"B{index:06d}",
                "visit_id": visit_id,
                "bill_date": visit_date.isoformat(),
                "department": dept,
                "doctor_name": doctor_name,
                "payer_type": payer,
                "gross_amount": gross,
                "discount_amount": discount,
                "net_amount": net,
                "cost_amount": cost,
                "payment_status": random.choices(["Paid", "Partial", "Pending"], weights=[68, 18, 14], k=1)[0]
            }
        )

    for index in range(1, 91):
        event_date = start + timedelta(days=random.randint(0, 107))
        quality_events.append(
            {
                "event_id": f"Q{index:05d}",
                "event_at": event_date.isoformat(),
                "department": random.choice(departments)[0],
                "event_type": random.choice(["Medication Error", "Fall", "Pressure Injury", "Complaint", "HAI", "TAT Breach"]),
                "severity": random.choices(["Low", "Medium", "High"], weights=[55, 34, 11], k=1)[0],
                "capa_status": random.choice(["Open", "In Progress", "Closed"])
            }
        )

    for index, item in enumerate(
        ["Meropenem", "Heparin", "Normal Saline", "Contrast Dye", "Dialyzer", "Stent", "Implant Kit", "CBC Reagent", "Surgical Gloves", "Ventilator Circuit"],
        start=1
    ):
        stock = random.randint(12, 980)
        reorder = random.randint(40, 220)
        inventory.append(
            {
                "item_code": f"INV{index:04d}",
                "item_name": item,
                "category": random.choice(["Pharmacy", "Consumable", "Implant", "Lab", "Biomedical"]),
                "stock_qty": stock,
                "reorder_level": reorder,
                "stock_value": round(stock * random.uniform(80, 5500), 2),
                "expiry_date": (date(2026, 7, 17) + timedelta(days=random.randint(15, 420))).isoformat(),
                "abc_class": random.choice(["A", "B", "C"]),
                "ved_class": random.choice(["Vital", "Essential", "Desirable"]),
                "vendor": random.choice(["Medline", "Apollo Supply", "CarePlus", "BioTrack"])
            }
        )

    for index, payer in enumerate(["MediSure", "Star TPA", "Corporate TPA", "Govt Scheme", "Global Assist"], start=1):
        current = random.randint(700000, 2600000)
        ar_aging.append(
            {
                "payer": payer,
                "current_amount": current,
                "days_31_60": random.randint(400000, 1800000),
                "days_61_90": random.randint(200000, 1200000),
                "days_over_90": random.randint(100000, 900000),
                "claims_pending": random.randint(12, 94),
                "owner": random.choice(["Insurance Desk", "Finance", "Corporate Billing"])
            }
        )

    return {
        "patients": patients,
        "visits": visits,
        "billing": billing,
        "budgets": budgets,
        "quality_events": quality_events,
        "inventory": inventory,
        "ar_aging": ar_aging
    }


def main() -> None:
    sample = build_sample()
    for name, rows in sample.items():
        write_csv(ROOT / f"{name}.csv", rows)

    summary = {
        "generated_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "seed": 6502026,
        "row_counts": {name: len(rows) for name, rows in sample.items()},
        "date_range": {"from": "2026-04-01", "to": "2026-07-17"},
        "tables": {
            "patients.csv": "Masked patient demographics for filter and cohort testing.",
            "visits.csv": "Visit-level OP, IP, Emergency, and Daycare activity.",
            "billing.csv": "Billing facts for revenue, profitability, payer mix, and doctor performance.",
            "budgets.csv": "Monthly department budget vs actual records.",
            "quality_events.csv": "NABH, infection control, complaint, and incident testing events.",
            "inventory.csv": "Stock, expiry, ABC, VED, and vendor testing records.",
            "ar_aging.csv": "Insurance and corporate outstanding balances for AR testing."
        }
    }
    (ROOT / "sample_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
