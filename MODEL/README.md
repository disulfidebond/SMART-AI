# models/

Model cards and release notes for every model released by the SMART-AI program. Weights are hosted on HuggingFace; this folder holds the documentation.

| Folder | Model | Aim | Status |
|---|---|---|---|
| `smart-ai-screener-v1/` | Multi-label CNN screener (opioid, alcohol, non-opioid drug misuse) | Prior R01 | Released 2022 |
| `ai-addiction-specialist/` | Multi-agent LLM system for buprenorphine eligibility and initiation | 1 | In development |
| `aud-ite/` | Individualized treatment effect models for naltrexone vs acamprosate | 2 | In development |
| `destigmatizing-assistant/` | Rewrite model for non-stigmatizing documentation | 3 | In development |

Each folder contains `MODEL_CARD.md` (from `MODEL_CARD_TEMPLATE.md`), `RELEASE_NOTES.md`, the pinned config used for training and evaluation, and the TRIPOD-LLM report.
