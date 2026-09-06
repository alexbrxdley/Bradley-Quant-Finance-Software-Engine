"""
Bradley Quant AI Financial Guide -- standalone Flask backend.

This is a COMPLETE, working implementation -- the same tool-dispatch logic
as the Streamlit dashboard's built-in AI Financial Guide tab, packaged as a
standalone server for a future deployment that doesn't run through
Streamlit at all (e.g. a custom chat widget on the GitHub Pages site).

For most uses, the Streamlit dashboard's AI Financial Guide tab is simpler
to run (no separate server needed) -- use this instead when you specifically
need a standalone API endpoint.

Uses Groq (not Anthropic) -- free API access, no credit card required to
start, and it supports the tool-calling this backend relies on to actually
run the calculators. Get a free key at https://console.groq.com/keys

Run locally with:
    pip install -r ../requirements.txt
    cp ../.env.example ../.env   (then add your real GROQ_API_KEY)
    python app.py
"""
import os
import json
import re
import sys

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from groq import Groq
import groq as groq_module

load_dotenv()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "python"))

from classical import tvm, bonds, capital_budgeting
from quant import portfolio_optimization, option_pricing
from personal import retirement_planning, traditional_vs_roth, debt_payoff, debt_to_income, emergency_fund
from valuation import dcf
from visuals import charts, tables

app = Flask(__name__)
CORS(app)  # TODO: restrict this to your actual GitHub Pages domain before going live

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
# Confirmed working on this account via console.groq.com/playground
# (openai/gpt-oss-120b supports tool calling, which this backend needs)
MODEL = "openai/gpt-oss-120b"

with open(os.path.join(os.path.dirname(__file__), "..", "tools_schema.json")) as f:
    TOOLS_SCHEMA = json.load(f)["tools"]

with open(os.path.join(os.path.dirname(__file__), "..", "system_prompt.md")) as f:
    SYSTEM_PROMPT = f.read()

# Groq's tool-calling format is OpenAI-compatible: {"type": "function",
# "function": {name, description, parameters}} -- different shape than
# Anthropic's {name, description, input_schema}, so we convert here.
API_TOOLS = [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                                "parameters": t["input_schema"]}} for t in TOOLS_SCHEMA]


def dispatch_tool_call(tool_name: str, tool_input: dict) -> dict:
    """Maps each tool name to a real call into this project's calculator functions."""
    if tool_name == "time_value_of_money":
        return {"future_value": tvm.fv_lump_sum(tool_input["pv"], tool_input["r"], tool_input["n"])}

    if tool_name == "bond_price":
        return {"price": bonds.bond_price(tool_input["face_value"], tool_input["coupon_rate"],
                                           tool_input["ytm"], tool_input["n"])}

    if tool_name == "npv_irr":
        cfs = tool_input["cash_flows"]
        return {"npv": capital_budgeting.npv(tool_input["discount_rate"], cfs),
                "irr": capital_budgeting.irr(cfs)}

    if tool_name == "portfolio_optimization":
        import numpy as np
        mean_returns = np.array(tool_input["mean_returns"])
        cov_matrix = np.array(tool_input["covariance_matrix"])
        result = portfolio_optimization.classical_min_variance(mean_returns, cov_matrix)
        return {"weights": {name: float(w) for name, w in zip(tool_input["asset_names"], result["weights"])},
                "expected_return": float(result["expected_return"]), "volatility": float(result["volatility"])}

    if tool_name == "option_pricing":
        bs = option_pricing.black_scholes_call(tool_input["spot"], tool_input["strike"],
                                                tool_input["risk_free_rate"], tool_input["volatility"],
                                                tool_input["time_to_expiration_years"])
        mc = option_pricing.monte_carlo_call(tool_input["spot"], tool_input["strike"],
                                              tool_input["risk_free_rate"], tool_input["volatility"],
                                              tool_input["time_to_expiration_years"])
        return {"black_scholes_price": bs, "monte_carlo_price": mc["price"]}

    if tool_name == "retirement_projection":
        result = retirement_planning.project_retirement_balance(
            tool_input["current_age"], tool_input["retirement_age"], tool_input["current_balance"],
            tool_input["monthly_contribution"], tool_input["employer_match_pct"], tool_input["annual_return"])
        return {"final_balance": result["final_balance"], "total_contributed": result["total_contributed"],
                "total_growth": result["total_growth"]}

    if tool_name == "traditional_vs_roth":
        result = traditional_vs_roth.compare_traditional_vs_roth(
            tool_input["annual_contribution"], tool_input["years"], tool_input["annual_return"],
            tool_input["current_tax_rate"], tool_input["retirement_tax_rate"])
        return {"traditional_after_tax_value": result["traditional_after_tax_value"],
                "roth_after_tax_value": result["roth_after_tax_value"]}

    if tool_name == "debt_payoff_strategy":
        avalanche = debt_payoff.simulate_payoff(tool_input["debts"], tool_input["extra_monthly_payment"], "avalanche")
        snowball = debt_payoff.simulate_payoff(tool_input["debts"], tool_input["extra_monthly_payment"], "snowball")
        return {"avalanche": {"months": avalanche["months_to_payoff"],
                               "total_interest": avalanche["total_interest_paid"]},
                "snowball": {"months": snowball["months_to_payoff"],
                             "total_interest": snowball["total_interest_paid"]}}

    if tool_name == "dcf_valuation":
        result = dcf.dcf_valuation(tool_input["free_cash_flows"], tool_input["discount_rate"],
                                    tool_input["terminal_growth_rate"], tool_input["shares_outstanding"],
                                    tool_input.get("net_debt", 0.0))
        return {"enterprise_value": result["enterprise_value"], "equity_value": result["equity_value"],
                "implied_share_price": result["implied_share_price"]}

    if tool_name == "financial_health_scorecard":
        dti = debt_to_income.dti_ratio(tool_input["monthly_debt_payments"], tool_input["gross_monthly_income"])
        ef_months = emergency_fund.months_covered_by_current_savings(
            tool_input["current_emergency_savings"], tool_input["monthly_essential_expenses"])
        savings_rate = (tool_input["monthly_savings_amount"] / tool_input["gross_monthly_income"]
                         if tool_input["gross_monthly_income"] else 0)
        return {"dti_ratio": dti["dti_ratio"], "emergency_fund_months": ef_months, "savings_rate": savings_rate}

    if tool_name == "generate_visualization":
        chart_fn = getattr(charts, tool_input["chart_type"], None) or getattr(tables, tool_input["chart_type"], None)
        if not chart_fn:
            return {"error": f"Unknown chart_type: {tool_input['chart_type']}"}
        try:
            path = chart_fn(**tool_input["data"], color_mode=tool_input.get("color_mode", "default"))
            return {"chart_path": path, "is_primary": bool(tool_input.get("is_primary", False))}
        except TypeError as e:
            return {"error": f"Couldn't generate that chart -- {e}. "
                              "The numeric answer above is still correct either way."}

    return {"error": f"Tool '{tool_name}' is not yet wired up in dispatch_tool_call()."}


@app.route("/chat", methods=["POST"])
def chat():
    if not GROQ_API_KEY:
        return jsonify({"error": "GROQ_API_KEY not set. Copy .env.example to .env and add your key "
                                  "(free at https://console.groq.com/keys)."}), 500

    body = request.get_json(force=True)
    # Cap history to the last 10 messages -- see the same note in streamlit/app.py
    history = body.get("messages", [])[-10:]
    if not history:
        return jsonify({"error": "Request body must include a non-empty 'messages' list."}), 400

    client = Groq(api_key=GROQ_API_KEY)
    conversation = [{"role": "system", "content": SYSTEM_PROMPT}] + history
    final_text = ""
    generated_charts = []
    primary_chart_path = None
    used_calculation_tool = False

    try:
        # Tool-use loop: keep calling the model until it stops requesting tools
        for _ in range(6):
            response = client.chat.completions.create(
                model=MODEL, max_tokens=3000, messages=conversation, tools=API_TOOLS,
            )
            choice_msg = response.choices[0].message
            if choice_msg.content:
                final_text = choice_msg.content

            if not choice_msg.tool_calls:
                break

            conversation.append({
                "role": "assistant", "content": choice_msg.content,
                "tool_calls": [tc.model_dump() for tc in choice_msg.tool_calls],
            })
            for tool_call in choice_msg.tool_calls:
                if tool_call.function.name != "generate_visualization":
                    used_calculation_tool = True
                tool_args = json.loads(tool_call.function.arguments)
                result = dispatch_tool_call(tool_call.function.name, tool_args)
                if isinstance(result, dict) and "chart_path" in result:
                    generated_charts.append(result["chart_path"])
                    if result.get("is_primary") and primary_chart_path is None:
                        primary_chart_path = result["chart_path"]
                conversation.append({
                    "role": "tool", "tool_call_id": tool_call.id,
                    "content": json.dumps(result, default=str),
                })

        # Safety net: the model sometimes computes an answer but skips the
        # chart step it was instructed to do. If that happened, force one
        # more call that MUST call generate_visualization.
        if used_calculation_tool and not generated_charts:
            conversation.append({
                "role": "user",
                "content": "Now call generate_visualization for the result above.",
            })
            response = client.chat.completions.create(
                model=MODEL, max_tokens=3000, messages=conversation, tools=API_TOOLS,
                tool_choice={"type": "function", "function": {"name": "generate_visualization"}},
            )
            choice_msg = response.choices[0].message
            if choice_msg.tool_calls:
                for tool_call in choice_msg.tool_calls:
                    tool_args = json.loads(tool_call.function.arguments)
                    result = dispatch_tool_call(tool_call.function.name, tool_args)
                    if isinstance(result, dict) and "chart_path" in result:
                        generated_charts.append(result["chart_path"])
                        if result.get("is_primary") and primary_chart_path is None:
                            primary_chart_path = result["chart_path"]
    except groq_module.NotFoundError:
        return jsonify({"error": f"Model '{MODEL}' doesn't exist or isn't available anymore. Check "
                                  "console.groq.com/docs/models for a current model and update MODEL "
                                  "in this file."}), 502
    except groq_module.AuthenticationError:
        return jsonify({"error": "Groq rejected the API key -- double check GROQ_API_KEY."}), 502
    except groq_module.RateLimitError:
        return jsonify({"error": "Hit Groq's rate limit -- wait a moment and try again."}), 429
    except groq_module.BadRequestError as e:
        if "tool_use_failed" in str(e):
            return jsonify({"error": "The model's chart request got cut off mid-generation (usually from "
                                      "trying to cram in too many data points) and came back as broken JSON. "
                                      "Try asking again -- it may generate a shorter, valid chart this time."}), 502
        return jsonify({"error": f"Groq rejected the request: {e}"}), 502
    except Exception as e:
        return jsonify({"error": f"Something went wrong calling Groq: {e}"}), 502

    # Defensive cleanup: strip any fake tool-call JSON blocks or narration
    # lines the model might still write as plain text despite the system
    # prompt instructing it not to.
    final_text = re.sub(r"```(?:json)?\s*\{[^`]*?chart_type[^`]*?\}\s*```", "", final_text, flags=re.DOTALL)
    final_text = re.sub(r"(?im)^.*\bgenerating chart\b.*$", "", final_text)
    final_text = re.sub(r"(?im)^.*\[chart generated.*?\].*$", "", final_text)
    final_text = re.sub(r"\n{3,}", "\n\n", final_text).strip()

    dashboard_path = None
    if len(generated_charts) > 1:
        try:
            from visuals import dashboard
            dashboard_path = dashboard.build_dashboard(generated_charts, title="Combined View")
        except Exception:
            pass  # if the dashboard fails to build, the individual charts still stand

    return jsonify({
        "reply": final_text,
        "charts": generated_charts,
        "dashboard": dashboard_path,
        "primary_chart": primary_chart_path,
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "tools_loaded": len(TOOLS_SCHEMA), "api_key_configured": bool(GROQ_API_KEY)})


if __name__ == "__main__":
    app.run(debug=True, port=5001)
