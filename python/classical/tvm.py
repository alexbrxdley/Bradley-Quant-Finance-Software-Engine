"""
Time Value of Money (TVM) formulas.

Direct Python port of the formulas in Finance_Formulas_Reference.xlsx,
'Time Value of Money' tab.
"""
import math


def fv_lump_sum(pv: float, r: float, n: float) -> float:
    """Future Value of a lump sum. FV = PV * (1+r)^n"""
    return pv * (1 + r) ** n


def pv_lump_sum(fv: float, r: float, n: float) -> float:
    """Present Value of a lump sum. PV = FV / (1+r)^n"""
    return fv / (1 + r) ** n


def fv_lump_sum_compounded(pv: float, r: float, n: float, m: float) -> float:
    """FV with m compounding periods per year. FV = PV*(1+r/m)^(m*n)"""
    return pv * (1 + r / m) ** (m * n)


def pv_lump_sum_compounded(fv: float, r: float, n: float, m: float) -> float:
    """PV with m compounding periods per year."""
    return fv / (1 + r / m) ** (m * n)


def fv_continuous(pv: float, r: float, n: float) -> float:
    """FV under continuous compounding. FV = PV * e^(r*n)"""
    return pv * math.exp(r * n)


def solve_n(pv: float, fv: float, r: float) -> float:
    """Solve for the number of years given PV, FV, and r."""
    return math.log(fv / pv) / math.log(1 + r)


def fv_annuity(pmt: float, r: float, n: float) -> float:
    """FV of an ordinary annuity. FVA = PMT * [(1+r)^n - 1] / r"""
    return pmt * ((1 + r) ** n - 1) / r


def pv_annuity(pmt: float, r: float, n: float) -> float:
    """PV of an ordinary annuity. PVA = PMT * [1 - (1+r)^-n] / r"""
    return pmt * (1 - (1 + r) ** -n) / r


def annuity_due(ordinary_value: float, r: float) -> float:
    """Convert an ordinary annuity value (PVA or FVA) to an annuity due."""
    return ordinary_value * (1 + r)


def pv_perpetuity(pmt: float, r: float) -> float:
    """PV of a perpetuity. PV = PMT / r"""
    return pmt / r


def pv_growing_perpetuity(pmt: float, r: float, g: float) -> float:
    """PV of a growing perpetuity. PV = PMT / (r - g)"""
    return pmt / (r - g)


def solve_pmt_from_pva(pva: float, r: float, n: float) -> float:
    """Solve for payment (PMT) given a PV of annuity. PMT = PVA*r / [1-(1+r)^-n]"""
    return pva * r / (1 - (1 + r) ** -n)


if __name__ == "__main__":
    # quick sanity check against the Excel workbook values
    print("FV lump sum (PV=1000, r=6%, n=10):", round(fv_lump_sum(1000, 0.06, 10), 2))
    print("PVA (PMT=1000, r=7%, n=3):", round(pv_annuity(1000, 0.07, 3), 2))
    print("PV perpetuity (PMT=120, r=5%):", round(pv_perpetuity(120, 0.05), 2))
