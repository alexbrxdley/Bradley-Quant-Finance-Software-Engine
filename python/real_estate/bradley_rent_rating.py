"""
Bradley Rent Rating: a composite score estimating how strong a property is
as a short-term rental (Airbnb-style) investment, distinct from the
traditional long-term-rental analysis in real_estate.py.

    BradleyRentRating = 0.35 * ValueScore + 0.35 * LocationScore
                       + 0.20 * RevenueScore + 0.10 * (100 - RiskPenalty)

This is informational only, not investment or legal advice. The RiskPenalty
component in particular reflects a hand-curated summary of short-term
rental regulations in a small set of cities and can go stale as laws
change -- always verify against the city's own current ordinance before
acting on it.
"""
import numpy_financial as npf


# Hand-curated starter set. Each city's rules are genuinely different, which
# is exactly the point -- a generic "is this a good STR investment"
# calculator that ignores local law is incomplete. Expand this table city by
# city; depth here matters more than breadth.
STR_REGULATIONS = {
    "boston": {
        "risk_penalty": 65,
        "summary": (
            "Boston's 2019 short-term rental ordinance requires the host to "
            "register with the city and to actually live in the unit for "
            "most rental types. Renting out units in a building you don't "
            "live in ('investor-unit' rentals) is restricted to a limited "
            "'Limited Share Unit' category, capped citywide, and mostly "
            "unavailable in new registrations. Owning the building does not "
            "by itself entitle you to rent out every unit on Airbnb."
        ),
    },
    "new york city": {
        "risk_penalty": 90,
        "summary": (
            "Local Law 18 (effective 2023) requires hosts to register with "
            "the Mayor's Office of Special Enforcement and to be physically "
            "present during the stay for rentals under 30 days, with a hard "
            "cap of two guests. This has made most traditional whole-unit "
            "Airbnb investing in NYC effectively non-viable."
        ),
    },
    "los angeles": {
        "risk_penalty": 55,
        "summary": (
            "L.A.'s Home-Sharing Ordinance restricts short-term rentals to "
            "a host's primary residence (one property per host), registered "
            "with the city, with an annual cap on nights rented when the "
            "host isn't present. Non-primary-residence investment "
            "properties generally cannot be legally operated as STRs."
        ),
    },
    "austin": {
        "risk_penalty": 35,
        "summary": (
            "Austin licenses short-term rentals in two types: Type 1 "
            "(owner-occupied) and Type 2 (non-owner-occupied, i.e. "
            "investment properties), both requiring a city license. Type 2 "
            "licenses exist but are capped in some residential zones, so "
            "availability varies by neighborhood -- check current zoning "
            "before assuming a Type 2 license is obtainable."
        ),
    },
    "miami": {
        "risk_penalty": 45,
        "summary": (
            "Regulation varies significantly by municipality within "
            "greater Miami -- Miami Beach in particular has some of the "
            "strictest and most heavily-fined STR restrictions in the "
            "country in single-family residential zones, while other parts "
            "of Miami-Dade are considerably more permissive. Always check "
            "the specific municipality, not just 'Miami' generally."
        ),
    },
}


def get_str_regulation(city: str) -> dict:
    """Looks up the curated regulation summary for a city (case-insensitive)."""
    key = city.strip().lower()
    if key in STR_REGULATIONS:
        return STR_REGULATIONS[key]
    return {
        "risk_penalty": 50,
        "summary": (
            f"No curated regulation data yet for '{city}'. Defaulting to a "
            "neutral risk penalty -- verify this city's actual short-term "
            "rental ordinance directly before relying on this score."
        ),
    }


def value_score(purchase_price: float, square_footage: float, comp_price_per_sqft: list[float]) -> float:
    """
    How does this property's price-per-square-foot compare to nearby
    comparable properties? Cheaper relative to comps scores higher.
    """
    if square_footage <= 0 or not comp_price_per_sqft:
        return 50.0
    this_price_per_sqft = purchase_price / square_footage
    cheaper_than_pct = sum(1 for c in comp_price_per_sqft if c > this_price_per_sqft) / len(comp_price_per_sqft)
    return round(cheaper_than_pct * 100, 1)


def location_score(walkability: float, safety: float, demand_proximity: float) -> float:
    """
    A simple weighted average of three 0-10 user-rated inputs relevant
    specifically to short-term rental demand (NOT school quality, which
    matters for long-term residents but not overnight guests):
      - walkability: how walkable the immediate area is
      - safety: perceived neighborhood safety
      - demand_proximity: closeness to what actually drives STR bookings
        (attractions, transit, event venues, downtown/waterfront, etc.)
    Each input is 0-10; the average is scaled to 0-100.
    """
    avg = (walkability + safety + demand_proximity) / 3
    return round(avg * 10, 1)


def revenue_score(estimated_nightly_rate: float, estimated_occupancy_pct: float, purchase_price: float) -> float:
    """
    Annualized STR revenue relative to purchase price -- effectively a
    revenue-based yield, the STR equivalent of cap rate. Scored against a
    rough 4%-14% annual-revenue-to-price range (below 4% is weak for an
    STR, above 14% is strong) rather than a hardcoded pass/fail cutoff.
    """
    if purchase_price <= 0:
        return 50.0
    annual_revenue = estimated_nightly_rate * 365 * (estimated_occupancy_pct / 100)
    yield_pct = (annual_revenue / purchase_price) * 100
    score = (yield_pct - 4) / (14 - 4) * 100
    return round(max(0.0, min(100.0, score)), 1)


def bradley_rent_rating(purchase_price: float, square_footage: float, comp_price_per_sqft: list[float],
                         walkability: float, safety: float, demand_proximity: float,
                         estimated_nightly_rate: float, estimated_occupancy_pct: float, city: str) -> dict:
    """
    Full composite Bradley Rent Rating for a potential short-term rental
    property.

    RiskPenalty is applied as a MULTIPLIER on the base score, not just
    another additive weighted term -- a purely additive 10% weight let an
    excellent-looking property in an essentially non-viable city (e.g. NYC,
    where whole-unit STR is now largely illegal) still score "Excellent,"
    which directly contradicted its own regulation summary. Severe legal
    risk needs to be able to meaningfully override an attractive base score,
    not just nudge it.
    """
    v = value_score(purchase_price, square_footage, comp_price_per_sqft)
    loc = location_score(walkability, safety, demand_proximity)
    rev = revenue_score(estimated_nightly_rate, estimated_occupancy_pct, purchase_price)
    reg = get_str_regulation(city)
    risk_penalty = reg["risk_penalty"]

    base_score = 0.40 * v + 0.40 * loc + 0.20 * rev
    # risk_penalty of 0 -> multiplier 1.0 (no dampening)
    # risk_penalty of 100 -> multiplier 0.25 (severe dampening, e.g. NYC-style bans)
    risk_multiplier = 1 - (risk_penalty / 100) * 0.75
    composite = base_score * risk_multiplier

    if composite >= 75:
        verdict = "Excellent STR Candidate"
    elif composite >= 60:
        verdict = "Strong Candidate"
    elif composite >= 40:
        verdict = "Worth Further Diligence"
    elif composite >= 25:
        verdict = "Weak Candidate"
    else:
        verdict = "Poor Candidate"

    return {
        "value_score": v,
        "location_score": loc,
        "revenue_score": rev,
        "risk_penalty": risk_penalty,
        "regulation_summary": reg["summary"],
        "composite_score": round(composite, 1),
        "verdict": verdict,
    }


if __name__ == "__main__":
    # A well-priced property in a high-demand area of a restrictive city
    result = bradley_rent_rating(
        purchase_price=450000, square_footage=900, comp_price_per_sqft=[550, 600, 580, 620],
        walkability=9, safety=8, demand_proximity=9,
        estimated_nightly_rate=220, estimated_occupancy_pct=65, city="New York City",
    )
    print("Great location, restrictive city:", result)

    # A cheap property in a permissive city but a weaker location
    result2 = bradley_rent_rating(
        purchase_price=280000, square_footage=1100, comp_price_per_sqft=[260, 250, 270],
        walkability=5, safety=6, demand_proximity=4,
        estimated_nightly_rate=110, estimated_occupancy_pct=50, city="Austin",
    )
    print("Cheap property, permissive city, weaker location:", result2)
