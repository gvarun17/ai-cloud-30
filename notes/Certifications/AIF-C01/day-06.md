# Day 06 — AIF-C01 Domains 4 and 5 (14% each)

> [← Day 05](day-05.md) · [Day 06 plan](../../daily-plan/day-06.md) · [Day 07 →](day-07.md) · [AIF-C01 index](README.md)

### Domain 4: Guidelines for Responsible AI

**Features of responsible AI**
- **Fairness / bias:** the model must not treat groups unfairly.
- **Inclusivity** and **diversity** of training data.
- **Robustness:** works with noisy or unusual inputs.
- **Safety:** avoids harmful output.
- **Veracity:** truthful output.
- **Transparency and explainability:** people can understand how the model works and why it gave an output.
- **Privacy and security**, **governance**, **controllability**.

**Sources of bias**
- Sampling bias (data does not represent the population), measurement bias, labeling bias, historical bias, and feedback loops.
- Effects: unfair decisions, legal risk, loss of trust.

**AWS tools for responsible AI**
- **SageMaker Clarify:** bias detection before and after training, and explainability (SHAP feature importance).
- **SageMaker Model Monitor:** drift and quality in production.
- **Amazon Augmented AI (A2I):** human review of low-confidence predictions.
- **Guardrails for Amazon Bedrock:** content filters, denied topics, word filters, PII redaction, contextual grounding checks.
- **SageMaker Model Cards:** document intended use, risks and evaluation.
- **AWS AI Service Cards:** AWS documentation on its own AI services.

**Trade-offs**
- Interpretable models (linear regression, decision trees) vs high-performance but opaque models (deep learning). Choose based on the need to explain decisions.
- Environmental impact: larger models use more energy.
- Legal risks: IP infringement, biased output, loss of customer trust, hallucinations used as facts.

### Domain 5: Security, Compliance, and Governance for AI Solutions

**Securing AI systems**
- IAM roles and least privilege for every service that calls a model.
- Encryption at rest (KMS) and in transit (TLS).
- **PrivateLink / VPC endpoints** for Bedrock and SageMaker, so traffic stays off the public internet.
- **Macie** to find PII in S3 training data.
- Data lineage and source citation; secure data engineering (data quality, access control, logging).
- Bedrock does not use your prompts and outputs to train its base models, and it does not share them with model providers.
- Threats to know: prompt injection, data poisoning, model inversion, training data extraction.

**Compliance and governance**
- **AWS Artifact:** download AWS compliance reports (SOC, ISO, PCI) and agreements.
- **AWS Audit Manager:** collect evidence for audits.
- **AWS Config:** track resource configuration and rules.
- **CloudTrail:** log every API call, including Bedrock and SageMaker calls.
- **Amazon Inspector:** vulnerability scanning.
- **AWS Trusted Advisor:** best-practice checks.
- Data governance: data residency, retention, lifecycle, logging, monitoring.
- Standards to know by name: ISO 42001 (AI management system), the EU AI Act, NIST AI RMF.

### Deep dive: responsible AI and governance as the exam frames them

Domains 4 and 5 are 28% of the exam together. The questions are practical: a risk is described, and you choose the AWS tool or practice that addresses it.

**Bias and fairness.** Bias usually comes from the **data**: a hiring model trained on past hires repeats past patterns; a voice model trained mostly on one accent works worse for others. Detect it **before training** (data imbalance) and **after training** (different error rates across groups) with **SageMaker Clarify**. Fix it with more representative data, re-sampling, and monitoring in production (**Model Monitor** with Clarify bias drift).

**Explainability and transparency.** Regulated decisions (loans, insurance) need explanations. Clarify gives feature importance (SHAP) per prediction. Simpler models (linear, trees) are easier to explain than deep networks — a real trade-off with accuracy. Document intended use, limits and evaluation results in **SageMaker Model Cards**; AWS publishes **AI Service Cards** for its own services.

**Human oversight.** **Amazon A2I** sends low-confidence predictions (for example a Textract field with confidence < 80%) to human reviewers, and records their decisions.

**Safety for GenAI.** **Guardrails for Amazon Bedrock**: content filters (hate, violence, sexual, misconduct, prompt attacks), denied topics, word filters, PII masking/blocking, and **contextual grounding** checks to catch answers not supported by the source.

**Security and privacy.** Encrypt data with **KMS**, keep traffic private with **VPC endpoints (PrivateLink)**, use least-privilege **IAM**, find PII in training data with **Macie**, and know that Bedrock does not use your prompts to train the base models. Watch for threats: prompt injection, data poisoning, model inversion/extraction.

**Governance and compliance.** **CloudTrail** (who called which API), **AWS Config** (configuration history and rules), **Audit Manager** (collect evidence for audits), **Artifact** (AWS's compliance reports), **Trusted Advisor** and **Inspector**. Data governance means knowing data **lineage** (where training data came from), retention, residency and access logging.

**Worked example.** "A bank's model rejects more applicants from one region; regulators ask why." → Clarify to measure bias and explain features, Model Cards to document, A2I for human review of borderline cases, CloudTrail/Config/Audit Manager for evidence.

### Self-check

1. Which tool detects bias in a training dataset before you train?
2. Which service sends low-confidence predictions to human reviewers?
3. How do you stop a Bedrock app from answering questions about competitors?
4. Where do you download AWS's SOC 2 report?
5. Your training data in S3 may contain credit card numbers. Which service finds them?
6. How do you keep Bedrock calls off the public internet?

<details><summary>Answers</summary>

1. SageMaker Clarify. 2. Amazon A2I. 3. Guardrails for Amazon Bedrock (denied topics). 4. AWS Artifact. 5. Amazon Macie. 6. A VPC interface endpoint (PrivateLink) for Bedrock.
</details>
