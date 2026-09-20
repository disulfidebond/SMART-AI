# playbooks/

Implementation playbooks written so that another health system can reproduce what the SMART-AI team did.

| Playbook | Purpose | Status |
|---|---|---|
| `hl7-interoperability/` | Real-time HL7 integration pattern used for the SMART-AI screener at UW Health and Rush (prior R01) | Released |
| `smart-on-fhir-interoperability/` | SMART-on-FHIR app reading EHR data and writing recommendations back; Model Context Protocol tool calls | Drafting (Year 1–2) |
| `non-production-ehr-research/` | Running design sessions and usability studies in a non-production Epic environment | Drafting (Year 2) |
| `ptops/` | Pragmatic trial operations: non-production → silent testing → pragmatic trial → routine use, with drift monitoring and governance checkpoints | Drafting (Years 2–3) |

Each playbook has a `README.md` with prerequisites, steps, artifacts, and lessons learned.
