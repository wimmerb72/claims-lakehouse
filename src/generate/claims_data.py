"""Synthetic claims data. Same seed gives the same rows."""

import random
from datetime import date, timedelta
from decimal import Decimal

SPECIALTIES = ["family", "cardiology", "orthopedics", "radiology"]
PAYER_TYPES = ["commercial", "medicare", "medicaid", "self_pay"]
STATUSES = ["paid", "denied", "pending"]
START = date(2025, 1, 1)


def _money(rng, low, high):
    cents = rng.randint(low * 100, high * 100)
    return Decimal(cents).scaleb(-2)


def _members(rng, count):
    return [
        {
            "member_id": f"M{i:06d}",
            "birth_date": date(1940, 1, 1)
            + timedelta(days=rng.randrange(29000)),
            "payer_type": rng.choice(PAYER_TYPES),
        }
        for i in range(1, count + 1)
    ]


def _providers(rng, count):
    return [
        {
            "provider_id": f"P{i:04d}",
            "specialty": rng.choice(SPECIALTIES),
        }
        for i in range(1, count + 1)
    ]


def _claims(rng, count, members, providers):
    claims, lines = [], []
    for i in range(1, count + 1):
        claim_id = f"C{i:08d}"
        service = START + timedelta(days=rng.randrange(365))
        status = rng.choices(STATUSES, weights=[80, 12, 8])[0]
        claims.append(
            {
                "claim_id": claim_id,
                "member_id": rng.choice(members)["member_id"],
                "provider_id": rng.choice(providers)["provider_id"],
                "service_date": service,
                "submitted_date": service
                + timedelta(days=rng.randint(1, 30)),
                "claim_status": status,
            }
        )
        for number in range(1, rng.randint(1, 4) + 1):
            billed = _money(rng, 50, 2000)
            paid = Decimal("0.00")
            if status == "paid":
                share = Decimal(rng.randint(40, 90)) / 100
                paid = (billed * share).quantize(Decimal("0.01"))
            lines.append(
                {
                    "claim_id": claim_id,
                    "line_number": number,
                    "procedure_code": f"PROC{rng.randint(1, 50):03d}",
                    "billed_amount": billed,
                    "paid_amount": paid,
                }
            )
    return claims, lines


def _add_defects(rng, claims):
    """Bad rows on purpose, for silver to catch."""
    duplicates = [dict(row) for row in rng.sample(claims, 5)]
    orphans = [dict(row) for row in rng.sample(claims, 3)]
    for n, row in enumerate(orphans, 1):
        row["claim_id"] = f"BAD{n:05d}"
        row["member_id"] = None
    return claims + duplicates + orphans


def generate(seed=42, members=500, providers=40, claims=3000):
    rng = random.Random(seed)
    member_rows = _members(rng, members)
    provider_rows = _providers(rng, providers)
    claim_rows, line_rows = _claims(
        rng, claims, member_rows, provider_rows
    )
    return {
        "members": member_rows,
        "providers": provider_rows,
        "claims": _add_defects(rng, claim_rows),
        "claim_lines": line_rows,
    }
