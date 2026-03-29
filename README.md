# Spec-to-Design Copilot

A Streamlit demo that converts natural language chip design requirements into structured design artifacts, architecture guidance, PPA reasoning, Verilog scaffolding, review insights, and comparison of design options.

## Project structure

- `app.py` – application entrypoint
- `spec_to_design_copilot/` – package modules
  - `config.py` – environment configuration and app metadata
  - `llm_client.py` – raw Groq client wrapper and output parsing helpers
  - `prompts.py` – system/user prompt templates
  - `services.py` – orchestration of LLM calls for artifacts, review, and comparison
  - `ui.py` – Streamlit rendering and session management

## Setup

1. Install the dependencies:

```bash
pip install -r requirements.txt
```

2. Add credentials to a `.env` file or to your environment:

```text
GROQ_API_KEY=your_api_key
GROQ_MODEL=your_model_name
```

3. Run the app:

```bash
streamlit run app.py
```

## Notes

- The generator button appears first.
- After artifact generation, the UI reveals Review and Compare actions.
- Review and comparison results are cached in Streamlit session state.
