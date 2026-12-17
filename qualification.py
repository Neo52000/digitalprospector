"""Qualification explicable, sans données personnelles."""
def score(row, activity="", city=""):
    points = 0
    reasons = []
    for key, target, weight in (("activity", activity, 60), ("city", city, 40)):
        if target.strip() and str(row.get(key) or "").strip().casefold() == target.strip().casefold():
            points += weight
            reasons.append(f"{key}: correspondance (+{weight})")
    return points, reasons
