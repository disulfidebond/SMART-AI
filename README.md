# SMART-AI: Artificial Intelligence Augmentation to Guide Clinicians in Hospital-Based Treatment of Substance Use Disorders

**NIDA R01DA051464** · Renewal 2R01DA051464-06A1 (09/01/2026 – 06/30/2030) · PI: Majid Afshar, MD, MS (University of Wisconsin–Madison)
**Sites:** UW–Madison / UW Health (prime) · Loyola University Chicago (site PI Dmitriy Dligach) · Rush University Medical Center (site PI Juan C. Rojas)

This is the public project site for the SMART-AI program. It holds released models, code, implementation playbooks, and the team wiki (governance, working groups, meeting minutes, publications). Project-management issues that contain budget or effort detail live in a separate private project. Nothing in this repository contains protected health information.

- **Wiki:** [Home](https://git.doit.wisc.edu/smph-public/dom/uw-icu-data-science-lab-public/smart-ai/-/wikis/home) · [Governance](https://git.doit.wisc.edu/smph-public/dom/uw-icu-data-science-lab-public/smart-ai/-/wikis/home/Governance#governance) · [Working groups](https://git.doit.wisc.edu/smph-public/dom/uw-icu-data-science-lab-public/smart-ai/-/wikis/home/Working-Groups) · [Meetings](https://git.doit.wisc.edu/smph-public/dom/uw-icu-data-science-lab-public/smart-ai/-/wikis/home/Meetings) · [Data and regulatory](https://git.doit.wisc.edu/smph-public/dom/uw-icu-data-science-lab-public/smart-ai/-/wikis/home/Data-and-regulatory) · [Publications](https://git.doit.wisc.edu/smph-public/dom/uw-icu-data-science-lab-public/smart-ai/-/wikis/home/Publications)
- **NIH RePORTER:** https://reporter.nih.gov/search/a-GPJrfHQUaCMzRHmViT2Q/project-details/11455604
- **Lab:** UW ICU Data Science Lab, Department of Medicine, UW School of Medicine and Public Health

## Program summary

The first award (2020–2025) developed and implemented the SMART-AI screener, a multi-label deep-learning model that reads clinical notes from the first 24 hours of a hospitalization and flags opioid misuse, alcohol misuse, and non-opioid drug misuse. The screener was validated at UW, Loyola, and Rush; integrated into the EHR at UW Health and Rush; and evaluated in pre–post implementation studies. The model and an HL7/FHIR interoperability playbook were released here under Apache 2.0.

The renewal (2026–2030) extends the screener into a multitask **AI Assistant** for addiction care:

| Aim | Deliverable | Primary metric |
|---|---|---|
| **1. AI Addiction Specialist** | Multi-agent LLM system that assesses buprenorphine eligibility and guides initiation for opioid use disorder; trained at UW and Loyola, tested at Rush | AUROC ≥ 0.80; PDSQI-9 ≥ 4.0; fairness by race, ethnicity, and Area Deprivation Index |
| **2. Individualized treatment effects for AUD medication** | Causal machine-learning models (naltrexone vs acamprosate) trained on Epic Cosmos and fine-tuned with the COMBINE trial | Qini coefficient; c-for-benefit; calibration |
| **3. AI Destigmatizing Assistant** | Rewrite model that returns non-stigmatizing language in clinical notes, prototyped in a non-production Epic environment and evaluated in an EHR-embedded usability study | UTAUT2 usability and acceptability; 52 participants × 24 cases |

Cross-cutting: TRIPOD-LLM reporting, drift monitoring, health-system AI governance review, and open-license release of models, code, and playbooks.

## Repository layout

```
README.md
code/          pipelines, evaluation harness, agent framework (see code/README.md)
models/        model cards and release notes; weights hosted on HuggingFace (see models/README.md)
playbooks/     SMART-on-FHIR interoperability, non-production EHR research, PTOps
docs/          architecture, evaluation plans, TRIPOD-LLM reports, data dictionaries (no PHI)
CONTRIBUTING.md
LICENSE        Apache 2.0
```

Wiki pages are edited in the GitLab wiki (not in this tree). Minutes and decisions are posted there within two business days of each meeting.

## Released models and playbooks

| Release | Description | Status |
|---|---|---|
| SMART-AI screener v1 (2022) | Multi-label CNN screener for opioid, alcohol, and non-opioid drug misuse from admission notes | Released; in clinical use at UW Health and Rush |
| HL7 interoperability playbook | Real-time EHR integration pattern used for the screener deployments | Released |
| AI Addiction Specialist (Aim 1) | Multi-agent LLM system | In development; release planned Year 3 |
| ITE models for AUD medication (Aim 2) | Meta-learner models with transfer learning from trial data | In development; release planned Years 3–4 |
| AI Destigmatizing Assistant (Aim 3) | Rewrite model and EHR prototype | In development |

Model cards follow the template in `models/MODEL_CARD_TEMPLATE.md`. Every release pins model versions, seeds, and evaluation data versions.

## Key publications

- Afshar M, et al. Development and multimodal validation of a substance misuse algorithm for referral to treatment using artificial intelligence (SMART-AI): a retrospective deep learning study. *Lancet Digit Health.* 2022. PMID:35623797.
- Joyce C, et al. The evaluation of a clinical decision support tool using natural language processing to screen hospitalized adults for unhealthy substance use: protocol for a quasi-experimental design. *JMIR Res Protoc.* 2022. PMID:36534461.
- Afshar M, et al. Clinical implementation of AI-based screening for risk for opioid use disorder in hospitalized adults. *Nat Med.* 2025. PMID:40181180.
- Rojas JC, et al. Clinical implementation of an AI algorithm for substance misuse screening in hospitalized adults. *medRxiv* 2025. doi:10.1101/2025.11.17.25340323 (under review, *npj Health Systems*).

The full list is maintained on the wiki [Publications](../../wikis/Publications) page.

## How the team works

- **Steering call** (all sites) monthly; **working groups** (Agentic Model Development and Frameworks; Human Factors Design, CDS Build, and Evaluation; ITE Model Development and Cosmos) biweekly; **lab operations** weekly.
- Schedule tasks, risks, and decisions are tracked as issues in the private PM project; milestones correspond to project years Y1 (NIH Year 6) through Y4 (NIH Year 9).
- See [CONTRIBUTING.md](CONTRIBUTING.md) for branch, review, and release conventions.

## Data use and privacy

All patient data remain within the originating health systems under IRB approval (UW–Madison Health Sciences IRB as single IRB, with Loyola and Rush ceding review) and data use agreements. This repository contains no patient-level data. Synthetic or fully de-identified examples are labeled as such.

## Funding and acknowledgment

Research reported in this repository is supported by the National Institute on Drug Abuse of the National Institutes of Health under award number R01DA051464. The content is solely the responsibility of the authors and does not necessarily represent the official views of the National Institutes of Health.

## License and citation

Code and models are released under the Apache License 2.0 (see `LICENSE`). If you use the screener or the playbooks, please cite the Lancet Digital Health 2022 and Nature Medicine 2025 papers above and this repository.

## Contact

Majid Afshar, MD, MS — mafshar@medicine.wisc.edu
Research program coordinator: Madeline Oguss, MS
