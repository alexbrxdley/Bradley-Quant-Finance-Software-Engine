---
layout: page
title: Installation
---

<h2 class="bq-scroll-heading">Clone the Repository</h2>

```bash
git clone https://github.com/alexbrxdley/Bradley-Quant-Finance-Software-Engine.git
cd "Bradley Quant"
```

<h2 class="bq-scroll-heading">Install Python Dependencies</h2>

```bash
pip install -r requirements.txt
```

<h2 class="bq-scroll-heading">Run the Terminal CLI</h2>

<p class="bq-scroll-fade"><strong>Windows:</strong></p>

```bash
.\bradley.bat
```

<p class="bq-scroll-fade"><strong>Mac/Linux:</strong></p>

```bash
python3 python/main.py
```

<h2 class="bq-scroll-heading">Run the Interactive Dashboard</h2>

```bash
pip install -r streamlit/requirements.txt
streamlit run streamlit/app.py
```

<h2 class="bq-scroll-heading">Activate the AI Financial Guide (optional)</h2>

<p class="bq-scroll-fade">Create <code>.streamlit/secrets.toml</code> in the project root:</p>

```toml
GROQ_API_KEY = "your-key-here"
```

<p class="bq-scroll-fade">Full details in the <a href="https://github.com/alexbrxdley/Bradley-Quant-Finance-Software-Engine#the-ai-financial-guide">README</a>.</p>
