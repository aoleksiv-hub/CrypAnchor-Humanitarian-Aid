def match_partners(item, quantity, country):
    partners = [
        {
            "name": f"{country} Community Relief (Simulated)",
            "id": "SIM-NGO-001",
            "country": country,
            "needs": ["Winter jackets", "Blankets"],
            "demand": 650,
            "capacity": 800,
            "documentation": True
        },
        {
            "name": f"{country} Humanitarian Network (Simulated)",
            "id": "SIM-NGO-002",
            "country": country,
            "needs": ["Clothing", "Winter jackets"],
            "demand": 350,
            "capacity": 400,
            "documentation": True
        },
        {
            "name": f"{country} Family Support (Simulated)",
            "id": "SIM-NGO-003",
            "country": country,
            "needs": ["Hygiene kits", "Clothing"],
            "demand": 900,
            "capacity": 1000,
            "documentation": True
        },
        {
            "name": f"{country} Regional Aid (Simulated)",
            "id": "SIM-NGO-004",
            "country": country,
            "needs": ["Winter jackets", "Blankets"],
            "demand": 700,
            "capacity": 900,
            "documentation": False
        }
    ]

    results = []

    for p in partners:
        reasons = []

        if not p["documentation"]:
            reasons.append("Incomplete documentation")

        if item not in p["needs"]:
            reasons.append("Donation type not requested")

        if p["capacity"] < quantity:
            reasons.append("Insufficient storage capacity")

        if p["demand"] < quantity:
            reasons.append("Demand below donation quantity")

        eligible = not reasons

        score = round(
            40 * int(item in p["needs"])
            + 30 * min(p["demand"] / quantity, 1)
            + 30 * min(p["capacity"] / quantity, 1),
            1
        ) if eligible else 0

        results.append({
            **p,
            "eligible": eligible,
            "score": score,
            "reason": "; ".join(reasons) if reasons
                      else "Meets simulated screening criteria"
        })

    return sorted(
        results,
        key=lambda p: (p["eligible"], p["score"], p["demand"]),
        reverse=True
    )
