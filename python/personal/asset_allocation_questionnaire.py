"""
Asset Allocation Questionnaire.

IMPORTANT: This maps a risk-tolerance SCORE to a well-known, generic textbook
model portfolio (the kind found in any personal finance textbook or robo-advisor
questionnaire). It is an educational illustration of how risk tolerance
questionnaires work, NOT personalized financial advice, and it does not
account for your full financial picture (taxes, other holdings, timeline
nuances, etc.). Treat the output as a conversation-starter for further
research, not a recommendation to act on.
"""

QUESTIONS = [
    {
        "prompt": "How many years until you plan to use this money?",
        "options": [
            ("Less than 3 years", 0),
            ("3-7 years", 1),
            ("8-15 years", 2),
            ("More than 15 years", 3),
        ],
    },
    {
        "prompt": "If your portfolio dropped 20% in a month, what would you do?",
        "options": [
            ("Sell to prevent further loss", 0),
            ("Sell some to reduce risk", 1),
            ("Do nothing, wait it out", 2),
            ("Buy more while it's cheap", 3),
        ],
    },
    {
        "prompt": "How would you describe your investing experience?",
        "options": [
            ("None", 0),
            ("Some (a few years)", 1),
            ("Experienced (5-10 years)", 2),
            ("Very experienced (10+ years)", 3),
        ],
    },
]

# Generic textbook model portfolios by risk score range (out of 9 total points)
MODEL_PORTFOLIOS = [
    (0, 2, "Conservative", {"Stocks": 0.20, "Bonds": 0.70, "Cash": 0.10}),
    (3, 5, "Moderate", {"Stocks": 0.50, "Bonds": 0.45, "Cash": 0.05}),
    (6, 7, "Growth", {"Stocks": 0.75, "Bonds": 0.25, "Cash": 0.00}),
    (8, 9, "Aggressive Growth", {"Stocks": 0.90, "Bonds": 0.10, "Cash": 0.00}),
]


def score_to_portfolio(total_score: int) -> dict:
    for lo, hi, name, allocation in MODEL_PORTFOLIOS:
        if lo <= total_score <= hi:
            return {"risk_profile": name, "allocation": allocation, "score": total_score}
    return {"risk_profile": "Moderate", "allocation": MODEL_PORTFOLIOS[1][3], "score": total_score}


if __name__ == "__main__":
    # example: someone who answered option index 2 on all 3 questions
    example_score = 2 + 2 + 2
    result = score_to_portfolio(example_score)
    print(f"Risk profile: {result['risk_profile']} (score {result['score']}/9)")
    print(f"Generic model allocation: {result['allocation']}")
