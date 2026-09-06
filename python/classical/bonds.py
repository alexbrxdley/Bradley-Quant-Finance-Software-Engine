"""
Bond valuation formulas. Direct port of Finance_Formulas_Reference.xlsx, 'Bonds' tab.
"""
from scipy.optimize import brentq


def bond_price(face_value: float, coupon_rate: float, ytm: float, n: float) -> float:
    """
    Price of a coupon-paying bond.
    Price = PMT*[1-(1+YTM)^-n]/YTM + FaceValue/(1+YTM)^n
    """
    pmt = face_value * coupon_rate
    pv_coupons = pmt * (1 - (1 + ytm) ** -n) / ytm
    pv_face = face_value / (1 + ytm) ** n
    return pv_coupons + pv_face


def zero_coupon_price(face_value: float, r: float, n: float) -> float:
    """Price of a zero-coupon bond / T-bill. Price = FaceValue / (1+r)^n"""
    return face_value / (1 + r) ** n


def current_yield(annual_coupon: float, price: float) -> float:
    """Current Yield = Annual Coupon / Current Price"""
    return annual_coupon / price


def yield_to_maturity(price: float, face_value: float, coupon_rate: float, n: float) -> float:
    """
    Solve for YTM given a bond's price, using root-finding
    (equivalent to Excel's RATE() function for this cash-flow shape).
    """
    pmt = face_value * coupon_rate

    def f(ytm):
        return bond_price(face_value, coupon_rate, ytm, n) - price

    return brentq(f, 1e-6, 5.0)


def implied_coupon_rate(price: float, face_value: float, ytm: float, n: float) -> float:
    """Back out the coupon rate implied by a given price, YTM, and maturity."""
    # Solve PMT such that bond_price(...) == price, then coupon_rate = PMT / face_value
    def f(pmt):
        pv_coupons = pmt * (1 - (1 + ytm) ** -n) / ytm
        pv_face = face_value / (1 + ytm) ** n
        return pv_coupons + pv_face - price

    pmt = brentq(f, 0.0, face_value)
    return pmt / face_value


if __name__ == "__main__":
    price = bond_price(face_value=1000, coupon_rate=0.0625, ytm=0.055, n=18)
    print("Bond price (Face=1000, Coupon=6.25%, YTM=5.5%, n=18):", round(price, 2))
    ytm = yield_to_maturity(price=904.04, face_value=1000, coupon_rate=0.0625, n=17)
    print("YTM (Price=904.04, Face=1000, Coupon=6.25%, n=17):", round(ytm, 4))


def bond_duration_convexity(face_value: float, coupon_rate: float, ytm: float, n: float) -> dict:
    """
    Macaulay duration, modified duration, and convexity -- the standard
    measures of how sensitive a bond's price is to a change in interest
    rates, pairing naturally with bond_price()/yield_to_maturity()
    above rather than replacing them.

    Macaulay duration: the cash-flow-weighted average time (in years)
    until the bond's value is received -- longer duration means more
    interest-rate sensitivity.
    Modified duration: Macaulay duration / (1 + YTM) -- converts that
    into an actual price-sensitivity estimate: %ΔPrice ≈ -ModDur x ΔYTM.
    Convexity: captures the curvature duration misses (duration alone
    is a linear/first-order approximation) -- refines that estimate to
    %ΔPrice ≈ -ModDur x ΔYTM + 0.5 x Convexity x ΔYTM^2, more accurate
    for larger rate moves.
    """
    pmt = face_value * coupon_rate
    price = bond_price(face_value, coupon_rate, ytm, n)

    weighted_time_sum = 0.0
    convexity_sum = 0.0
    n_periods = int(round(n))
    for t in range(1, n_periods + 1):
        cash_flow = pmt + (face_value if t == n_periods else 0)
        pv_cf = cash_flow / (1 + ytm) ** t
        weighted_time_sum += t * pv_cf
        convexity_sum += t * (t + 1) * pv_cf

    macaulay_duration = weighted_time_sum / price
    modified_duration = macaulay_duration / (1 + ytm)
    convexity = convexity_sum / (price * (1 + ytm) ** 2)

    return {
        "macaulay_duration": macaulay_duration,
        "modified_duration": modified_duration,
        "convexity": convexity,
        "price": price,
    }
