# Week 12: AI assistant and finish

**This week your project gains:** an Ask AI page (Groq or ChatGPT) that answers questions about your data, a README, and (optional) automatic tests.

```
CST1510_CW2/
  app_model/ai.py             (new)
  pages/4_Ask_AI.py           (new)
  requirements.txt            (new)
  README.md                   (new)
  tests/test_project.py       (new, optional)
  .streamlit/secrets.toml     (private, never uploaded)
```

---

## Workshop

| Do |
|---|
| **Demo:** ask the Ask AI page a question about the earthquake data; then run `python -m pytest` |
| Topic: `01 - API Keys, Reviewed/` (keeping a key out of code) |
| Topic: `02 - Calling the ChatGPT API/` (messages, roles, history, Groq, a Streamlit chat page) |
| Topic: `03 - Testing Your App/` (optional: pytest, `tmp_path`, fakes instead of the network) |
| Topic: `04 - Deploying/` (optional: putting it online) |

## Lab

Everything is in `LAB/W12_Lab.ipynb`.

| Part | |
|---|---|
| Steps 1 to 3 | key, first call, conversation history |
| Step 4 | `app_model/ai.py` |
| Step 5 | the chat page |
| Step 6 | tests (optional) |
| Step 7 | README, final walk-through, commit |

## Folder

| | |
|---|---|
| `DEMO/project/` | the instructor's finished example (earthquakes) |
| `LAB/` | the step-by-step notebook |
| `0x - topic folders` | walkthrough + examples |
