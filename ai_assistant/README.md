# AI Financial Guide

This is a working AI assistant: describe a financial situation in plain
language, and it identifies which calculator(s) in this project apply,
asks for the specific numbers it needs, runs the real underlying Python
functions, and returns both the answer and an auto-generated chart.

**Two ways to run it, same logic either way:**

1. **Streamlit dashboard (recommended, simplest):** the "AI Financial
   Guide" tab in `streamlit/app.py` runs this directly in-process -- no
   separate server needed. Just add your API key (see below) and it works.
2. **Standalone Flask backend (`server/app.py`):** the same tool-dispatch
   logic, packaged as its own `/chat` API endpoint, for a future
   deployment that doesn't run through Streamlit at all (e.g. a custom
   chat widget on the GitHub Pages site talking to its own hosted server).
   GitHub Pages itself still can't run this directly (see below) -- it
   needs to be hosted separately.

## Activating it

Needs a free Groq API key (get one at console.groq.com/keys, no credit card required):

- **Streamlit, local run:** create `.streamlit/secrets.toml` in the
  project root with `GROQ_API_KEY = "your-key-here"`
- **Streamlit Community Cloud:** add `GROQ_API_KEY` under your
  deployed app's Settings -> Secrets
- **Standalone Flask backend:** copy `.env.example` to `.env` in this
  folder and add your key there

Without a key, the Streamlit AI tab explains this clearly instead of
failing -- every other part of the dashboard works with zero configuration
regardless.

## Why GitHub Pages still can't run this directly

GitHub Pages only serves static files (HTML/CSS/JS) -- it cannot run a
Python backend or safely hold an API key. The Streamlit dashboard (hosted
free on Streamlit Community Cloud) is what actually runs the AI logic;
GitHub Pages just embeds it via iframe. The standalone Flask backend has
the same constraint if you ever deploy it separately -- it needs real
Python hosting (Render, Railway, Fly.io, a Vercel/Cloudflare serverless
function), not GitHub Pages.

## What's in this folder

- `tools_schema.json` -- every calculator function in this project,
  described in the format the Groq API's tool use expects (OpenAI-compatible)
- `system_prompt.md` -- the assistant's instructions. Still a starter
  template with TODOs -- you said you'd write the actual tone/behavior
  yourself, so the mechanics are complete but the personality is yours to
  finish
- `server/app.py` -- the complete standalone Flask backend (real
  tool-dispatch logic, real tool-use loop, not a stub)
- `requirements.txt` and `.env.example` -- what the standalone server
  needs installed, and where its API key goes

## How it works

`tools_schema.json` describes every calculator function in the format the
Groq API's tool use expects. When you send a message, the model
decides which tool(s) to call and with what inputs; the app executes the
real Python function (see `dispatch_tool_call()` in either `streamlit/app.py`
or `server/app.py`) and feeds the result back to the model, which turns it
into a plain-language answer plus a chart via the `generate_visualization`
tool. This is the current standard "tool use" / "function calling" pattern
for building AI agents -- scoped here to this project's own calculators.

