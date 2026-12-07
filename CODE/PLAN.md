# Initial Experiments

## Objective

Evaluate the zero-shot and fine-tuned capability of an LLM to screen for Opioid Use Disorder (OUD) risk across 24 hours to determine with what method an LLM can achieve reliable screening performance compared to the 24-hour baseline of existing SMARTAI responses.

## Cohort \& Data Preparation

* Inclusion Criteria: match inclusion criteria used in SMARTAI paper; using the same dataset as the original SMARTAI project
* Notes: span 2007-2017, 70-15-15 (\~700, 150, 150 unique encounters)

## Experimental Strategy (prompts on second page)

* Prompt A (Minimal Zero-Shot): Simple binary classification prompt asking whether the patient is at risk for OUD (Yes / No), requesting constrained output to prevent parsing errors.
* Prompt B (Guideline-Augmented Zero-Shot): Identical binary classification prompt, supplemented with standardized OUD screening criteria/guidelines in the system prompt.
* LoRA fine-tuning: using training split of \~700

## Evaluation \& Benchmarking

* Primary Comparison (24h Baseline vs. SMARTAI): Directly compare T+24h zero-shot outputs against SMARTAI responses
* LLMs (1 PHI-compliant azure foundry model, 3 open source models locally run on HIPPA compliant servers)

  * gpt-6.2-sol
  * MedGemma-27B, gpt-oss-120b, deepseek/qwen?
* Bootstrapping: 1000 bootstraps to calculate confidence intervals for evaluation metrics
* Metrics: Accuracy, Sensitivity, Specificity, F1

  * AUROC by converting LLM output logits to a continuous probability score (softmax)

## Prompts

Prompt A:


–System– (will apply appropriate tags)


You are a clinical decision-support assistant screening patient encounters for Opioid Use Disorder (OUD) risk. Review the chronological clinical notes provided and determine whether the patient is at elevated risk for or has evidence of OUD.



Rules:

* Respond with a single word only: Yes or No.
* Do not include punctuation, explanations, markdown, or additional text.



–User–


Clinical Notes (Chronological):


{concatenated\_notes}


Is this patient at risk for Opioid Use Disorder (OUD)? Respond with Yes or No only:


—--------------------------------


Prompt B: Prompt A + screening guidelines (DAST-10)


—--------------------------------


LoRA Prompt: Prompt A



## Future ideas

* Mimimum clinical documentation window required for accuarate screening with notes from the first 2h vs 4h vs 8h vs 12h vs 24h; this takes advanage of a time-independent agentic system vs a time-constrained tool
* Continual learning

