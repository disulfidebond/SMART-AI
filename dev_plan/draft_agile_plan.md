# Agile Development Environment Preliminary Plan
- **Goal:** Reuse the OrchestraICU agent framework to build a similar framework for
  detecting substance use disorders (SUD) and planning their treatment. You lead a team
  with collaborators at two companies; both companies have access to GitLab (for issue
  tracking) and Azure.
- **Agents to build:**
  - a Screener agent that reviews ED notes;
  - an EHR retrieval agent, like the FHIR agent;
  - a Diagnostic agent that reviews the notes and makes a diagnosis;
  - a Guidelines agent, like the RAG agent;
  - a Planning agent that writes a plan;
  - an LLM-as-a-judge agent, like the PDSQI-9 agent;
  - an Addiction Specialist orchestrator, like the orchestrator agent.

## Setup Notes
**The framework to reuse already exists, in two copies:**
- **Backend copy (production):**
  - Where: [app/agents/note_agents/](backend/orchestra-icu-backend/app/agents/note_agents/spec.py).
  - How it works: each agent is described by one `NoteAgentSpec` and listed in
    `NOTE_AGENTS` ([registry.py:622](backend/orchestra-icu-backend/app/agents/note_agents/registry.py)).
    `runner.py` then handles order, timeouts, errors and passing results along.
- **Agents-repo copy (written to be copied):**
  - Where: the `orchestra-icu-agents` repo, `note_agents/` folder.
  - It adds `ADDING_AN_AGENT.md`, `example_agent.py` and `validation.py`.
  - The same repo also holds standalone versions of the FHIR, RAG, judge and orchestrator
    agents.
- **Stack:**
  - Microsoft Agent Framework (`agent-framework>=1.2.1,<2`) on Python 3.10 (backend
    `Dockerfile`: `python:3.10-slim`).
  - Per-role model routing through `AZURE_OPENAI_DEPLOYMENT_<ROLE>`.

Initial Tasks John will complete:
* Provide information and guidance on how to setup cTAKES in Azure (briefly: requires Docker and variable CPU cores/RAM) so that we can test against the SMART-AI screener.
* **Tooling gaps:**
  - There is no `pyproject`, ruff or pytest config.
  - `pytest-asyncio` isn't declared. The guide warns that async tests then skip silently and still show green.
  - Add test and scan to CI/CD GitLab pipelines. 


## The plan

### 1. Team and working agreement
- **Roles:**
  - Product owner: John
  - Clinical lead: the addiction specialist.
  - One tech lead per group: triage, reviews, and code owner of their agents.
  - Platform owner: your lab.
  - Compliance contact: UW privacy office and IRB.
- **`CONTRIBUTING.md` in the repo holds:**
  - the Definition of Ready and Definition of Done (below);
  - the merge-request rules;
  - **no real patient data anywhere in GitLab**, including issues, MRs and screenshots;
  - prompts kept in version-controlled files;
  - any change to the judge's rubric needs an Architecture Decision Record (ADR)
- **Commits:** you make the seed commit, and collaborators commit on their own branches.
  Claude never commits.
- **Definition of Ready:**
  - Given/When/Then acceptance criteria;
  - the synthetic test cases named;
  - for agent stories, the spec filled in: inputs, outputs, timeout, failure policy, metric;
  - estimated;
  - dependencies listed.
- **Definition of Done:**
  - merged through an MR with a green pipeline (lint, unit tests, contract check, secret scan);
  - the spec is registered and the registry check passes;
  - a timeout is set, and the "never raises" behaviour is tested;
  - the evaluation was run on the test set, with the result in the MR;
  - no PHI, and no note text in logs;
  - approved by the other company and the code owner;
  - demoed at sprint review.

### 2. GitLab setup (in the GitLab web UI)
1. **Subgroup and project:**
   - Create subgroup `sud-agents` and project `sud-agents`.
   - (ToDo) Investigate GitHub clone of UW-Madison GitLab
   - Roles: you are Owner; your lab are Maintainers; collaborators are Developers.
2. **Protect `main`:**
   - No direct pushes. Developers and Maintainers may merge.
   - The pipeline must pass, and merges are squashed.
3. **Labels:**
   - `type::` story, bug, spike, chore
   - `agent::` screener, ehr, diagnostic, guidelines, planning, judge, orchestrator, platform
   - `workflow::` ready, in-progress, review, done
   - `priority::` 1–3
   - `needs-privacy-review`
4. **Planning:**
   - Boards: a sprint board with workflow columns, and an agent board by agent label.
   - Sprints: Iterations on Premium, otherwise Milestones.
   - Epics: one per epic on Premium, otherwise a parent issue for each.
5. **Templates:**
   - Issue templates in `.gitlab/issue_templates/`: user story, agent spec, bug, spike, ADR.
   - Merge-request template: the Definition of Done checklist.
   - `CODEOWNERS`: one line per agent folder.

### 3. Repository and framework seed
Planned layout:
```
sud-agents/
  framework/      spec.py runner.py registry.py validation.py example_agent.py
  agents/<screener|ehr_retrieval|diagnostic|guidelines|planning|judge|orchestrator>/
                  agent.py  prompt.txt  README.md  tests/
  service/        thin FastAPI app (lifespan, routes, telemetry setup modeled on telemetry_setup.py)
  fhir/  rag/     client/tools and RagIndex, from the backend modules
  eval/           harness, metrics, judge calibration
  data/synthetic/ synthetic ED notes + Synthea bundles (versioned)
  docs/adr/  docs/onboarding.md
  docker-compose.yml  pyproject.toml  uv.lock  .env.example  .gitlab-ci.yml  CODEOWNERS  CONTRIBUTING.md
```
- **Seeding:** use `git archive` so no `.git` folder or credentials come along. First diff
  the backend's `note_agents/` (7 specs, production) against the agents repo's copy, and
  seed from whichever is newer.
- **Generalising the contract (Sprint 1, ADR-002):**
  - `NoteContext` becomes a `CaseContext`. Its fields are `ed_note`, `screen`,
    `ehr_evidence`, `diagnosis`, `guideline_excerpts`, `plan` and `judge_scores`.
  - `result_fields` are checked against a new SUD case schema instead of
    `GeneratedICUNoteBase`.
  - The four rules enforced at startup stay, and so does the requirement that every agent
    has a timeout.
- **Orchestrator:**
  - Seed the agents-as-tools pattern from the backend's `orchestrator.py` and
    `conversation_capture.py` as well as `note_agents/`.
  - Each registered agent is exposed to the orchestrator as a tool. The spec still
    supplies its timeout, never-raise behaviour and startup checks; the tool wrapper
    enforces them.
  - `runner.py`'s fixed order is not used for the main flow.
- **Tooling:**
  - `pyproject.toml` on Python 3.10, with ruff and pytest config.
  - `pytest-asyncio` declared, which closes the silent-skip trap.
  - `uv` as the package manager (the rag-agent already uses it).

### 4. Developer environment
- **Offline tests:** `make test` runs with no Azure at all. It uses a fake chat client with
  canned replies and the stub approach from `tests/conftest.py`.
- **Local stack:** `docker compose up` starts the service and HAPI FHIR, loaded with
  synthetic data
- **Real model calls:**
  - Each developer signs in with `az login --tenant <tenant>` using their account.
  - The code uses `DefaultAzureCredential`. No API keys exist to share.
- **Logs:** local runs log to stdout; in Azure they go to App Insights, as
  `telemetry_setup.py` does today.

### 5. CI/CD (`.gitlab-ci.yml`)
| Stage | Runs on | What it does |
|---|---|---|
| lint | every MR | `ruff check`, `ruff format --check` |
| test | every MR | Offline `pytest`, the registry check, coverage |
| scan | every MR | GitLab Secret Detection and SAST templates (both on Free); `pip-audit` (GitLab's own dependency scanning needs Ultimate) |
| build | `main` only | Image tagged with the **commit SHA**, which can't be overwritten, pushed to ACR |
| deploy_dev | `main` only | Points the dev web app at that SHA |
| eval | nightly, and on demand with label `run-eval` | Runs the evaluation harness against dev Azure OpenAI on the synthetic test set; publishes metrics as an artifact |

- **Azure sign-in from CI uses OIDC** (GitLab `id_tokens`, then `az login --federated-token`).
  - CI variables hold only IDs: client, tenant and subscription. There's no secret to leak.
  - Only `main` can get an Azure token, so branches can't spend money.
- **Check first:** Entra must be able to reach git.doit.wisc.edu's
  `/.well-known/openid-configuration` from the internet. If it can't, the fallback is a
  certificate credential stored as a protected file variable.

### 6. Azure dev environment
Exact commands are in Appendix A (Azure CLI and Portal for every step).
- **Resources** (all in one resource group):
  - Log Analytics and App Insights, with a daily cap;
  - Azure OpenAI with key access turned off;
  - Cosmos DB, serverless, with key access off;
  - Storage with shared keys off;
  - Key Vault using Azure RBAC;
  - Container Registry;
  - App Service on Linux, restricted to the team's IP ranges;
  - a CI identity;
  - a budget.
- **Three model deployments to start:**
  - `sud-reasoner`: orchestrator, diagnostic, planning;
  - `sud-retrieval`: screener, EHR retrieval, guidelines;
  - `sud-judge`: the judge.
  - A judge from a different model family than the planner is commonly recommended, to
    avoid it favouring its own style. ADR-003 decides.
- **Access:**
  - Group `sg-sud-agents-dev`, holding both companies and your lab, gets:
    - Reader on the resource group;
    - OpenAI User on Azure OpenAI;
    - Cosmos data contributor;
    - Blob data contributor;
    - Log Analytics Reader.
  - Nobody else gets write access to Azure resources, apart from the platform group and
    the CI identity.

### 7. Data and evaluation
- Using patient datasets that will be loaded directly into Azure Blobs or CosmoDB.
- **Metrics per agent:**

  | Agent | Metric |
  |---|---|
  | Screener | Sensitivity and specificity |
  | EHR retrieval | Recall of required facts; citation validity (reuse `fhir-agent/citation_validator.py`) |
  | Diagnostic | Agreement with the specialist (kappa) |
  | Guidelines | recall@k (reuse `rag-agent/eval`) |
  | Planning | Judge score plus specialist review |
  | Judge | Correlation with clinician ratings, checked before its scores are trusted |

- **Regressions:** evaluation regressions are advisory at first. They become
  merge-blocking once the test set is stable.

### 8. Backlog
- **Epics:**
  - E0 Platform and environment
  - E1 SUD contract
  - E2 Screener
  - E3 EHR retrieval
  - E4 Diagnostic
  - E5 Guidelines
  - E6 Planning
  - E7 Judge
  - E8 Orchestrator
  - E9 Data and evaluation
  - E10 Compliance
- **Sprint 0 stories:**
  - GitLab setup;
  - repo seed with green CI;
  - Azure resource group, groups, guests and RBAC;
  - OIDC build and deploy to dev;
  - compose file with HAPI FHIR and Synthea;
  - `CONTRIBUTING`, `CODEOWNERS`, DoR/DoD;
  - ADR-001 (fixed pipeline or tool-calling orchestrator), ADR-002 (case schema),
    ADR-003 (model per role);
  - compliance kick-off (S2);
  - the specialist drafts acceptance criteria for the screener and the diagnostic agent.
- **Sprint 1, the walking skeleton:**
  - all 7 agents registered as stubs;
  - one synthetic case runs end to end through the API, with per-agent statuses;
  - an evaluation harness skeleton.
  - The interfaces are fixed here, so both companies can then build in parallel against
    stubs.
- **Sprints 2–6:** each workstream builds out its agents in parallel, with a demo every
  sprint.
- **MVP:** all agents running end to end on the synthetic test set, with a metrics report.
  Epic sandbox integration and any real-data validation come after, each in its own plan.
- **Example story:**
  - "As an addiction specialist, I want each ED note screened for substance-use risk with
    quoted evidence, so I review only flagged patients."
  - Acceptance criteria:
    - Given a synthetic note documenting daily opioid use, the screener returns
      `positive` with at least one verbatim quote.
    - Given a note with no mention of substance use, it returns `negative`.
    - A model failure returns status `error`; it doesn't raise.
    - No note text appears in the logs.

## Verification: Sprint 0 exit criteria
1. One collaborator from each company signs in to GitLab and sees only the `sud-agents`
   subgroup.
2. A fresh clone runs `make test` green with no Azure access.
3. An MR runs lint, tests, contract check and scans, and needs the cross-company approval
   before it merges.
4. A merge to `main` deploys the SHA-tagged image to dev through OpenID Connect (OIDC). CI holds no secrets.
5. One synthetic case runs through all 7 stub agents. Traces show in App Insights with no
   note text.
6. A guest sees only the dev resource group, can call Azure OpenAI with their own
   identity, and can't read any keys.
7. A test budget alert reaches you.


### 9. Architecture decision records (ADRs)
- **What an ADR is:** a one-page file in `docs/adr/` that records one technical decision,
  the options considered, and why (format and process in Q3).
- **How they differ from D1–D8:** D1–D8 are setup decisions for you, made before
  Sprint 0. ADRs are design decisions the team makes together during Sprint 0 and keeps
  in the repo.
- **Why these three come first:** Sprint 1 fixes the interfaces so both companies can build
  in parallel against stubs. Each of the three changes those interfaces, so all three must
  be "Accepted" before Sprint 1 starts.
- **Status at a glance:**

  | ADR | Topic | Status |
  |---|---|---|
  | ADR-001 | How the orchestrator runs the other agents | **Accepted** (2026-12-07): option B, tool-calling orchestrator |
  | ADR-002 | SUD case schema (`CaseContext`) | **Open**: needs discussion in Sprint 0 |
  | ADR-003 | Model per role | **Open**: needs discussion in Sprint 0 |

- **ADR-002 and ADR-003 below show:** the question, the points to discuss, a starting
  proposal to open the discussion (not a decision), who drafts it, and who signs off.

**ADR-002: The SUD case schema (`CaseContext`)**
- **Status:** **Open, needs discussion** in Sprint 0 with both companies and the
  specialist.
- **Question:** what data passes between the agents, and exactly what each agent must
  return? This replaces the ICU `NoteContext` and `GeneratedICUNoteBase` (section 3).
- **Starting fields:** `ed_note`, `screen`, `ehr_evidence`, `diagnosis`,
  `guideline_excerpts`, `plan`, `judge_scores`.
- **What the ADR must settle:**
  - each agent's output: e.g. `screen` = result (positive / negative / indeterminate),
    substances and verbatim quotes; `diagnosis` = DSM-5-TR criteria met per substance and
    severity (mild / moderate / severe), with evidence;
  - one citation format for note quotes and FHIR resources;
  - one set of status values for every agent: ok, skipped, error, timeout;
  - which fields may contain PHI and must never be logged;
  - how the schema is versioned when it changes.
  - **Raised by ADR-001 (tool-calling):**
    - what each tool takes as input. Today's tools take one free-text `question`; the SUD
      agents may need structured input instead;
    - whether agents write structured results into a shared case state that the next
      tool reads, or return text into the orchestrator's conversation. Shared state
      avoids the orchestrator paraphrasing or dropping evidence between agents, and keeps
      less note text in its context;
    - that citations in the final plan point to the original evidence, not to the
      orchestrator's restatement of it.
- **Starting proposal (for discussion):** the fields above, Pydantic models, a
  `schema_version`, the four startup checks from the existing contract, and structured
  results kept in shared case state.
- **Drafted by:** your lab (platform owner). **Sign-off:** both tech leads (they code
  against it) and the specialist (clinical fields).

**ADR-003: Which model each agent uses**
- **Status:** **Open, needs discussion** in Sprint 0.
- **Question:** which Azure OpenAI or Foundry model serves each role, and does the judge
  use a different model family from the planner?
- **Starting proposal:** three deployments (section 6): `sud-reasoner` (orchestrator,
  diagnostic, planning), `sud-retrieval` (screener, EHR retrieval, guidelines),
  `sud-judge` (judge).
- **What the ADR must settle:**
  - the model and version behind each deployment, chosen from what the UW tenant and
    region offer;
  - whether the judge comes from a different model family, to reduce its tendency to
    favour text written in its own style;
  - pinned model versions, so evaluation results stay comparable between sprints;
  - keeping the existing rule that the judge never falls back to the cheaper model;
  - that changing a model later needs a new ADR and an evaluation re-run;
  - **raised by ADR-001:** the orchestrator's model must call tools reliably (correct
    tool choice and arguments, stopping when done). Test candidates on this, not only on
    answer quality.
- **Starting proposal (for discussion):** accept the three deployments in Sprint 0 with provisional
  models, then confirm or replace them with a superseding ADR after the v0 test set runs
  in Sprint 1.
- **Drafted by:** Company B (reasoning and judge workstream). **Sign-off:** you and both
  tech leads.


## Appendix A: Azure steps (CLI and Portal)
```bash
TENANT=<tenant id>; SUB=<subscription id>; LOC=<region with the models you need>
RG=rg-sud-agents-dev; P=sudagdev
az account set --subscription $SUB
```

**A1. Resource group**
- CLI:
  ```bash
  az group create -n $RG -l $LOC --tags project=sud-agents env=dev data=synthetic
  ```
- Portal: Resource groups → Create → set the name and region → Tags tab → Review + create.

**A2. Groups and guests**
UW may restrict guest invitations to admins. If so, this step is a DoIT request.
- CLI:
  ```bash
  az ad group create --display-name sg-sud-agents-dev --mail-nickname sg-sud-agents-dev
  az ad group create --display-name sg-sud-agents-platform --mail-nickname sg-sud-agents-platform
  az rest --method POST --url https://graph.microsoft.com/v1.0/invitations --body '{"invitedUserEmailAddress":"<collaborator email>","inviteRedirectUrl":"https://portal.azure.com","sendInvitationMessage":true}'
  az ad group member add --group sg-sud-agents-dev --member-id <invitedUser.id from the reply>
  ```
- Portal:
  - Entra ID → Groups → New group (Security).
  - Entra ID → Users → New user → Invite external user.
  - The group → Members → Add.

**A3. Monitoring**
- CLI:
  ```bash
  az extension add -n application-insights
  az monitor log-analytics workspace create -g $RG -n log-$P -l $LOC --retention-time 30 --quota 1
  az monitor app-insights component create -g $RG -a appi-$P -l $LOC --workspace $(az monitor log-analytics workspace show -g $RG -n log-$P --query id -o tsv)
  ```
- Portal:
  - Log Analytics workspaces → Create. Then Usage and estimated costs → Daily cap.
  - Application Insights → Create → Workspace-based → pick `log-$P`.

**A4. Azure OpenAI** (repeat the deployment line for `sud-retrieval` and `sud-judge`)
- CLI:
  ```bash
  az cognitiveservices account create -g $RG -n oai-$P -l $LOC --kind OpenAI --sku S0 --custom-domain oai-$P --yes
  az resource update --ids $(az cognitiveservices account show -g $RG -n oai-$P --query id -o tsv) --set properties.disableLocalAuth=true
  az cognitiveservices account deployment create -g $RG -n oai-$P --deployment-name sud-reasoner --model-name <model> --model-version <version> --model-format OpenAI --sku-name Standard --sku-capacity 10
  ```
- Portal:
  - Azure OpenAI → Create.
  - Deployments: Azure AI Foundry portal → Deployments → Deploy model.
  - If you can't find a key-access switch in the Portal, use the `az resource update` line
    above.

**A5. Cosmos DB**
- CLI:
  ```bash
  az cosmosdb create -g $RG -n cosmos-$P --capabilities EnableServerless --locations regionName=$LOC
  az resource update --ids $(az cosmosdb show -g $RG -n cosmos-$P --query id -o tsv) --set properties.disableLocalAuth=true
  az cosmosdb sql database create -g $RG -a cosmos-$P -n sud
  az cosmosdb sql container create -g $RG -a cosmos-$P -d sud -n cases -p /id
  az cosmosdb sql role assignment create -g $RG -a cosmos-$P --scope "/" --role-definition-id 00000000-0000-0000-0000-000000000002 --principal-id <sg-sud-agents-dev object id>
  ```
  Run the role-assignment line again for the web app's identity.
- Portal:
  - Azure Cosmos DB → Create → NoSQL → Capacity mode: Serverless.
  - Data Explorer → New Container.
  - Data-plane role assignments are CLI-only as far as I know.

**A6. Storage**
- CLI:
  ```bash
  az storage account create -g $RG -n st$P -l $LOC --sku Standard_LRS --kind StorageV2 --allow-shared-key-access false --allow-blob-public-access false --min-tls-version TLS1_2
  az storage container create --account-name st$P -n eval --auth-mode login
  ```
- Portal: Storage accounts → Create → Advanced tab:
  - Turn off "Allow enabling anonymous access".
  - Turn off "Enable storage account key access".
  - Set minimum TLS 1.2.

**A7. Key Vault** (for the Epic sandbox key later)
- CLI:
  ```bash
  az keyvault create -g $RG -n kv-$P -l $LOC --enable-rbac-authorization true
  ```
- Portal: Key vaults → Create → Access configuration → Azure role-based access control.

**A8. Registry and web app**
- CLI:
  ```bash
  az acr create -g $RG -n acr$P --sku Basic --admin-enabled false
  az appservice plan create -g $RG -n asp-$P --is-linux --sku B1
  az webapp create -g $RG -p asp-$P -n app-$P --container-image-name acr$P.azurecr.io/sud-agents:bootstrap
  az webapp identity assign -g $RG -n app-$P
  az webapp config set -g $RG -n app-$P --generic-configurations '{"acrUseManagedIdentityCreds": true}'
  az webapp update -g $RG -n app-$P --https-only true
  az webapp config access-restriction add -g $RG -n app-$P --rule-name team --action Allow --ip-address <team CIDR> --priority 100
  az resource update -g $RG --name scm --namespace Microsoft.Web --resource-type basicPublishingCredentialsPolicies --parent sites/app-$P --set properties.allow=false
  az webapp config appsettings set -g $RG -n app-$P --settings WEBSITES_PORT=8080 APPLICATIONINSIGHTS_CONNECTION_STRING="<from appi-$P>" AZURE_OPENAI_ENDPOINT=https://oai-$P.openai.azure.com/
  ```
- Portal:
  - Container registries → Create, with Admin user off.
  - Web App → Create → Publish: Container.
  - Identity → System assigned: On.
  - Deployment Center → ACR, authenticating with the managed identity.
  - Networking → Access restriction.
  - Configuration → General settings → SCM Basic Auth: Off, HTTPS Only: On.

**A9. Role assignments**
`<id>` is each resource's `--query id`.
- CLI:
  ```bash
  DEV=$(az ad group show --group sg-sud-agents-dev --query id -o tsv)
  APP=$(az webapp identity show -g $RG -n app-$P --query principalId -o tsv)
  az role assignment create --assignee-object-id $DEV --assignee-principal-type Group --role Reader --scope $(az group show -n $RG --query id -o tsv)
  az role assignment create --assignee-object-id $DEV --assignee-principal-type Group --role "Cognitive Services OpenAI User" --scope <oai id>
  az role assignment create --assignee-object-id $DEV --assignee-principal-type Group --role "Storage Blob Data Contributor" --scope <st id>
  az role assignment create --assignee-object-id $DEV --assignee-principal-type Group --role "Log Analytics Reader" --scope <log id>
  az role assignment create --assignee-object-id $APP --assignee-principal-type ServicePrincipal --role AcrPull --scope <acr id>
  ```
  Repeat the OpenAI User and Blob Data Contributor lines for `$APP`. Give
  `sg-sud-agents-platform` Contributor on the resource group.
- Portal: each resource → Access control (IAM) → Add role assignment.

**A10. CI identity (OIDC)**
- CLI:
  ```bash
  az identity create -g $RG -n id-$P-ci
  az identity federated-credential create -g $RG --identity-name id-$P-ci -n gitlab-main --issuer https://git.doit.wisc.edu --subject "project_path:<group path>/sud-agents:ref_type:branch:ref:main" --audiences https://git.doit.wisc.edu
  CI=$(az identity show -g $RG -n id-$P-ci --query principalId -o tsv)
  ```
  Then give `$CI` these roles: AcrPush on the registry, Website Contributor on `app-$P`,
  and Cognitive Services OpenAI User on `oai-$P` (for the eval job).
- Portal:
  - Managed Identities → Create.
  - The identity → Federated credentials → Add → Other issuer → issuer, subject, audience.
  - Roles: the IAM pages, as in A9.

**A11. Budget**
- CLI:
  ```bash
  az consumption budget create --budget-name sud-dev-monthly --amount <USD> --time-grain Monthly --start-date 2026-12-01 --end-date 2027-12-01 --category cost --resource-group $RG
  ```
- Portal: Cost Management → Budgets → Add → scope `$RG` → set the amount → alerts at 50,
  80 and 100%. The Portal is easier for setting up alerts.

