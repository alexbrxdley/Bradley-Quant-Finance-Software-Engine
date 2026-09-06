"""
Option Pricing: Black-Scholes (closed-form) vs. Monte Carlo vs. Quantum Amplitude
Estimation. Another classical-vs-quantum comparison module.
"""
import math
import numpy as np
from scipy.stats import norm


def black_scholes_call(spot: float, strike: float, r: float, sigma: float, t: float) -> float:
    """Black-Scholes closed-form price of a European call option."""
    d1 = (math.log(spot / strike) + (r + 0.5 * sigma ** 2) * t) / (sigma * math.sqrt(t))
    d2 = d1 - sigma * math.sqrt(t)
    return spot * norm.cdf(d1) - strike * math.exp(-r * t) * norm.cdf(d2)


def black_scholes_put(spot: float, strike: float, r: float, sigma: float, t: float) -> float:
    """Black-Scholes closed-form price of a European put option."""
    d1 = (math.log(spot / strike) + (r + 0.5 * sigma ** 2) * t) / (sigma * math.sqrt(t))
    d2 = d1 - sigma * math.sqrt(t)
    return strike * math.exp(-r * t) * norm.cdf(-d2) - spot * norm.cdf(-d1)


def monte_carlo_call(spot: float, strike: float, r: float, sigma: float, t: float,
                      n_simulations: int = 100_000, seed: int | None = 42) -> dict:
    """
    Monte Carlo price of a European call, simulating terminal stock prices under
    geometric Brownian motion and discounting the average payoff.
    """
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(n_simulations)
    terminal_prices = spot * np.exp((r - 0.5 * sigma ** 2) * t + sigma * math.sqrt(t) * z)
    payoffs = np.maximum(terminal_prices - strike, 0)
    price = math.exp(-r * t) * payoffs.mean()
    std_error = math.exp(-r * t) * payoffs.std() / math.sqrt(n_simulations)
    return {"price": price, "std_error": std_error, "n_simulations": n_simulations}


def black_scholes_greeks(spot: float, strike: float, r: float, sigma: float, t: float, option_type: str = "call") -> dict:
    """
    The five standard Black-Scholes Greeks -- how the option's price
    moves with respect to each input. Vega and Rho are scaled to a 1%
    (0.01) move in volatility/rates respectively, matching how they're
    conventionally quoted (raw calculus derivatives would otherwise be
    ~100x larger and non-intuitive to read).
    """
    d1 = (math.log(spot / strike) + (r + 0.5 * sigma ** 2) * t) / (sigma * math.sqrt(t))
    d2 = d1 - sigma * math.sqrt(t)
    pdf_d1 = norm.pdf(d1)

    gamma = pdf_d1 / (spot * sigma * math.sqrt(t))
    vega = spot * pdf_d1 * math.sqrt(t) / 100

    if option_type == "call":
        delta = norm.cdf(d1)
        theta = (-spot * pdf_d1 * sigma / (2 * math.sqrt(t))
                 - r * strike * math.exp(-r * t) * norm.cdf(d2)) / 365
        rho = strike * t * math.exp(-r * t) * norm.cdf(d2) / 100
    elif option_type == "put":
        delta = norm.cdf(d1) - 1
        theta = (-spot * pdf_d1 * sigma / (2 * math.sqrt(t))
                 + r * strike * math.exp(-r * t) * norm.cdf(-d2)) / 365
        rho = -strike * t * math.exp(-r * t) * norm.cdf(-d2) / 100
    else:
        raise ValueError("option_type must be 'call' or 'put'")

    return {"delta": delta, "gamma": gamma, "theta": theta, "vega": vega, "rho": rho}


def quantum_amplitude_estimation_call(spot: float, strike: float, r: float, sigma: float, t: float,
                                       num_uncertainty_qubits: int = 5):
    """
    Quantum Amplitude Estimation (QAE) pricing of a European call.

    QAE achieves a theoretical quadratic speedup over classical Monte Carlo in
    the number of samples needed for a given precision (O(1/eps) vs O(1/eps^2)).

    Requires qiskit-finance (pip install qiskit qiskit-finance qiskit-algorithms).
    This is the next module to build together -- see README.
    """
    try:
        from qiskit_finance.circuit.library import LogNormalDistribution
        from qiskit_algorithms import IterativeAmplitudeEstimation, EstimationProblem
        from qiskit.primitives import Sampler
    except ImportError as e:
        raise ImportError(
            "Quantum option pricing requires qiskit + qiskit-finance + qiskit-algorithms. "
            "Install with: pip install qiskit qiskit-finance qiskit-algorithms\n"
            "This is the next module to build together -- see README for the IBM Quantum setup."
        ) from e

    # Placeholder for the full QAE circuit build -- discretizing the log-normal
    # terminal price distribution, encoding the payoff function, and running
    # IterativeAmplitudeEstimation. Scaffolded here; implement together next.
    raise NotImplementedError("QAE circuit construction is the next build step -- see README.")


def merton_default_probability(asset_value: float, debt_face_value: float, r: float,
                                asset_sigma: float, t: float) -> dict:
    """
    Merton structural credit risk model: treats a firm's equity as a
    call option on its assets, with the debt's face value as the
    strike. Default happens if asset value falls below the debt
    obligation at maturity. Uses the same d1/d2 machinery as the
    options above, applied to asset value/volatility instead of a
    stock's -- default probability is N(-d2), the risk-neutral
    probability the option (equity) expires worthless.
    """
    d1 = (math.log(asset_value / debt_face_value) + (r + 0.5 * asset_sigma ** 2) * t) / (asset_sigma * math.sqrt(t))
    d2 = d1 - asset_sigma * math.sqrt(t)
    equity_value = asset_value * norm.cdf(d1) - debt_face_value * math.exp(-r * t) * norm.cdf(d2)
    default_probability = norm.cdf(-d2)
    distance_to_default = d2
    return {
        "equity_value": equity_value,
        "default_probability": default_probability,
        "distance_to_default": distance_to_default,
    }


if __name__ == "__main__":
    bs_price = black_scholes_call(spot=100, strike=105, r=0.05, sigma=0.2, t=1.0)
    mc_result = monte_carlo_call(spot=100, strike=105, r=0.05, sigma=0.2, t=1.0)
    print("Black-Scholes call price:", round(bs_price, 4))
    print("Monte Carlo call price:", round(mc_result["price"], 4), "+/-", round(mc_result["std_error"], 4))


def binomial_tree_option(spot: float, strike: float, r: float, sigma: float, t: float,
                          n_steps: int = 100, option_type: str = "call", american: bool = False) -> dict:
    """
    Cox-Ross-Rubinstein binomial tree -- a third, genuinely different
    approach from black_scholes_call/put() (a closed-form continuous
    formula) and monte_carlo_call() (simulated random paths) above:
    this discretizes time into n_steps and builds every possible
    up/down price path explicitly, working backward from expiry to
    price the option today.

    The real reason to reach for this over Black-Scholes: it's the only
    one of the three that can price American-style options correctly
    (american=True checks, at every single node in the tree, whether
    exercising immediately is worth more than holding -- something a
    closed-form or forward-simulated method has no way to represent).
    With american=False and enough steps, this converges to the same
    price Black-Scholes gives for a European option, which is the
    built-in check that it's actually correct in the first place.
    """
    dt = t / n_steps
    u = math.exp(sigma * math.sqrt(dt))     # up factor
    d = 1 / u                                # down factor, u*d=1 (recombining tree)
    p = (math.exp(r * dt) - d) / (u - d)    # risk-neutral probability of an up move
    discount = math.exp(-r * dt)

    # Terminal spot prices at every node of the final step, and their
    # option payoffs
    spot_prices = np.array([spot * (u ** j) * (d ** (n_steps - j)) for j in range(n_steps + 1)])
    if option_type == "call":
        values = np.maximum(spot_prices - strike, 0.0)
    else:
        values = np.maximum(strike - spot_prices, 0.0)

    # Work backward one step at a time, discounting expected value under
    # the risk-neutral probabilities -- at each node, American-style
    # additionally compares against the payoff from exercising right now
    for step in range(n_steps - 1, -1, -1):
        values = discount * (p * values[1:] + (1 - p) * values[:-1])
        if american:
            spot_at_step = np.array([spot * (u ** j) * (d ** (step - j)) for j in range(step + 1)])
            intrinsic = np.maximum(spot_at_step - strike, 0.0) if option_type == "call" else np.maximum(strike - spot_at_step, 0.0)
            values = np.maximum(values, intrinsic)

    return {
        "price": float(values[0]),
        "up_factor": u,
        "down_factor": d,
        "risk_neutral_prob": p,
        "n_steps": n_steps,
    }
