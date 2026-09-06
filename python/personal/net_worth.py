"""
Net Worth Calculator: Assets - Liabilities = Net Worth, with category breakdown.
"""


def calculate_net_worth(assets: dict, liabilities: dict) -> dict:
    """
    assets / liabilities: dict of {category_name: amount}
    e.g. assets = {"Cash": 10000, "Brokerage": 25000, "401k": 40000, "Home Value": 350000}
         liabilities = {"Mortgage": 280000, "Credit Card": 3000, "Student Loans": 20000}
    """
    total_assets = sum(assets.values())
    total_liabilities = sum(liabilities.values())
    net_worth = total_assets - total_liabilities
    return {
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "net_worth": net_worth,
        "assets_breakdown": assets,
        "liabilities_breakdown": liabilities,
    }


if __name__ == "__main__":
    assets = {"Cash": 10000, "Brokerage": 25000, "401k": 40000, "Home Value": 350000}
    liabilities = {"Mortgage": 280000, "Credit Card": 3000, "Student Loans": 20000}
    result = calculate_net_worth(assets, liabilities)
    print(f"Net Worth: ${result['net_worth']:,.2f}")
