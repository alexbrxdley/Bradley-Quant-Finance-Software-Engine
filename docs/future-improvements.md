---
layout: page
title: Future Improvements
---

<ul class="bq-scroll-list">
<li><strong>Complete the quantum computing modules.</strong> <code>quantum_portfolio_optimize</code> (in <code>quant/portfolio_optimization.py</code>) and <code>quantum_amplitude_estimation_call</code> (in <code>quant/option_pricing.py</code>) are scaffolded with the correct QUBO and circuit framing, but still need to run against real IBM Quantum hardware access through Qiskit.</li>
<li><strong>True live stock data.</strong> Currently near real-time through yfinance polling; a future version could add a genuine streaming feed via a paid provider such as Polygon.io, IEX Cloud, or Finnhub, enabling sub-second updates.</li>
<li><strong>Deploy the standalone AI backend.</strong> <code>ai_assistant/server/app.py</code> is a structurally complete Flask server built for a future deployment outside Streamlit, for example a custom chat widget on this site talking to its own hosted backend. The Streamlit dashboard's built-in AI tab remains the primary, fully working version for now.</li>
<li><strong>Expand automated testing.</strong> The calculation layer is manually regression-tested against known values; a proper test suite built with pytest would formalize that process.</li>
<li><strong>More novel visualizations</strong>, in the same spirit as the Sankey money-flow diagram and the diagnostic radar chart already built.</li>
</ul>
