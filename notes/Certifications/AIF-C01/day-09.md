# Day 09 — AIF-C01 practice exam 3

> [← Day 08](day-08.md) · [Day 09 plan](../../daily-plan/day-09.md) · [Day 10 →](day-10.md) · [AIF-C01 index](README.md)

### Deep dive: the SageMaker and AI-services map (fast recall for the exam)

Many wrong answers on AIF-C01 come from mixing up services with similar names. Learn them by job.

**SageMaker AI (build your own ML):**
| Job | Feature |
| --- | --- |
| Label data with humans | Ground Truth |
| Prepare data visually | Data Wrangler |
| Store/reuse features | Feature Store |
| No-code models for analysts | Canvas |
| Pre-trained/open models to start from | JumpStart |
| Train and tune | Training jobs, automatic model tuning |
| Bias + explainability | Clarify |
| Watch production quality/drift | Model Monitor |
| Version and approve models | Model Registry |
| Automate the workflow (MLOps) | Pipelines |
| Document a model | Model Cards |
| Host models | Real-time / serverless / async endpoints, batch transform |

**Ready-made AI services (no ML skill needed):**
| Input → output | Service |
| --- | --- |
| Images/video → labels, faces, unsafe content | Rekognition |
| Text → sentiment, entities, key phrases, PII, language | Comprehend |
| Scanned documents → text, forms, tables | Textract |
| Speech → text | Transcribe |
| Text → speech | Polly |
| Text → another language | Translate |
| Chatbot (voice/text) | Lex |
| Enterprise search over documents | Kendra |
| Recommendations | Personalize |
| Time-series forecasts | Forecast |
| Fraud detection | Fraud Detector |
| Business assistant over company data | Amazon Q Business |
| Coding assistant | Amazon Q Developer |

**How to use the maps.** Read the scenario, find the **input → output**, and pick the service from the second table if no customization is needed; if custom training is needed, pick from the first table; if generation is needed, Bedrock.

**Worked examples.** "Detect PII in customer emails before storing them" → Comprehend PII detection. "Extract line items from invoices" → Textract (AnalyzeExpense). "Moderate user-uploaded images" → Rekognition content moderation. "Analysts with no coding skills want churn predictions" → SageMaker Canvas. "Track if the input data to a deployed model changes" → Model Monitor.

### Steps

1. A new full practice exam (do not repeat the same set).
2. 65 questions in 90 minutes. **Target: 80% or more.**
3. If you score under 70%: tonight and tomorrow, study only your two weakest domains.
4. Update `weak-answers.md`.

### Review: Domains 4 and 5 scenario patterns

| The question says | The answer is usually |
| --- | --- |
| "Detect bias", "explain predictions" | SageMaker Clarify |
| "Human review of low-confidence results" | Amazon A2I |
| "Document model use and risks" | SageMaker Model Cards |
| "Find PII in S3" | Amazon Macie |
| "Compliance reports", "SOC", "ISO" | AWS Artifact |
| "Track configuration changes" | AWS Config |
| "Who called which API" | AWS CloudTrail |
| "Private connection to Bedrock" | VPC interface endpoint (PrivateLink) |
| "Filter harmful content", "denied topics" | Guardrails for Amazon Bedrock |
