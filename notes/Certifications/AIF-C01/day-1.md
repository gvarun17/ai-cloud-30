# Sprint Day 1 — Domain 1 (20%) and Domain 2 (24%)

> AIF-C01 4-day sprint · Day 1 of 4 · Teach · [Sprint overview](README.md) · Next: [Day 2](day-2.md)

**Today's target:** you can classify any scenario as AI, ML, deep learning or generative AI. You can pick the ML type and the AWS AI service. You can explain how a foundation model works, what it costs and where it fails.

| Block | Time | Work |
| --- | --- | --- |
| Session 1 | 2 h 30 min | Domain 1: fundamentals of AI and ML → 5-question check → cheat sheet |
| Session 2 | 2 h 30 min | Domain 2: fundamentals of generative AI → 5-question check → cheat sheet |
| Review | 30 min | Write each wrong check answer in `notes/weak-answers.md` with the domain number |

**How to read this file.** Each topic has 3 parts: the idea, **How the exam tests it**, and **Trap**. Read the idea once. Spend more time on the test and trap lines. Those lines are where you lose points.

---

# Session 1 — Domain 1: Fundamentals of AI and ML (20%)

## 1.1 The vocabulary ladder

| Term | Plain meaning | Example |
| --- | --- | --- |
| **AI** | Any system that does a task that usually needs human intelligence | A rules engine, a chess program, a chatbot |
| **Machine learning (ML)** | A subset of AI. The system learns patterns from data. You do not write the rules. | A fraud model that learns from past transactions |
| **Deep learning (DL)** | A subset of ML. It uses neural networks with many layers. It works well on unstructured data. | Image recognition, speech-to-text |
| **Neural network** | Layers of connected nodes ("neurons") with weights. Training adjusts the weights. | — |
| **Generative AI** | A subset of DL. The model creates new content (text, images, code, audio). | Claude on Amazon Bedrock writes an email |
| **Foundation model (FM)** | A large model that is pre-trained on very large, broad data. You adapt it to many tasks. | Claude, Llama, Amazon Nova, Titan |
| **Large language model (LLM)** | An FM for text (and often code) | — |
| **Agentic AI** | A system where a model plans steps, calls tools, and acts toward a goal, with little human input per step | An agent that reads a ticket, queries logs and opens a pull request |
| **Computer vision (CV)** | AI that understands images and video | Defect detection on a factory line |
| **Natural language processing (NLP)** | AI that understands or produces human language | Sentiment analysis of reviews |

Other key terms:
- **Algorithm** is the method (for example, XGBoost or linear regression). **Model** is the result after you train the algorithm on data.
- **Training** is when the model learns from data. **Inference** is when the trained model makes a prediction on new data.
- **Fit**: **overfitting** = very good on training data, bad on new data (the model memorized). **Underfitting** = bad on both (the model is too simple). Good fit = good on both.
- **Bias** (model): the model gives unfair or wrong results for some groups. **Fairness** = equal treatment across groups.

**How the exam tests it.** "A company wants to … Which type of AI is this?" or "Which term describes …?"
**Trap.** "Uses rules that a developer writes" is AI but **not** ML. Not every AI is ML. Not every ML model is deep learning.

## 1.2 Learning types

| Type | Data | Goal | Example scenario |
| --- | --- | --- | --- |
| **Supervised** | **Labeled** (input + correct answer) | Predict a label or a number | Predict house price; mark email spam / not spam |
| **Unsupervised** | **Unlabeled** | Find structure | Group customers into segments; detect anomalies |
| **Reinforcement learning (RL)** | An environment + rewards | Learn actions that get the most reward | Robot navigation, AWS DeepRacer, game play |
| **Self-supervised** | Unlabeled; the data makes its own labels | Pre-train FMs (predict the next token) | How LLMs are pre-trained |
| **RLHF** | Human preference ratings | Align an FM with human preferences | Make a chatbot more helpful and safe |

Supervised tasks have 2 kinds:
- **Classification** → a category. Binary (fraud / not fraud) or multi-class (cat / dog / bird).
- **Regression** → a number (price, temperature, demand).

Unsupervised tasks:
- **Clustering** → groups (customer segments). Example algorithm: k-means.
- **Anomaly detection** → unusual points (strange login patterns).
- **Dimensionality reduction** → fewer features (PCA).

**How the exam tests it.** The scenario describes the data and the output. You pick the type.
- "Historical data with known outcomes" → supervised.
- "No labels, find groups" → clustering (unsupervised).
- "Trial and error with a reward" → reinforcement learning.

**Trap.** "Predict *whether* a customer will churn" is classification (yes/no), not regression. "Predict *how much* a customer will spend" is regression.

## 1.3 Data types

| Data | Example | Notes |
| --- | --- | --- |
| **Labeled vs unlabeled** | Images tagged "cat" vs raw images | Labels cost money. **SageMaker Ground Truth** creates labels with human workers (and active learning). |
| **Structured / tabular** | Rows and columns in a database or CSV | Classic ML (XGBoost) works well |
| **Unstructured** | Text, images, audio, video | Deep learning and FMs work well |
| **Time-series** | Values in time order (sales per day, CPU per minute) | Forecasting; order matters, so do not shuffle randomly |
| **Image** | Photos, scans | CV, Rekognition |
| **Text** | Documents, reviews | NLP, Comprehend, LLMs |

## 1.4 Inference types

| Type | When to use | AWS (SageMaker AI) option |
| --- | --- | --- |
| **Real-time** | Low latency, one request at a time, steady traffic | Real-time endpoint |
| **Serverless** | Spiky or rare traffic; cold starts are OK | Serverless inference |
| **Asynchronous** | Large payloads (up to 1 GB) or long processing (up to 1 hour); queue the request | Asynchronous inference |
| **Batch** | Score a full dataset; no need for an immediate answer | Batch transform |

**How the exam tests it.** "Predictions for 10 million records every night" → batch. "Response in milliseconds in a checkout flow" → real-time. "Traffic is unpredictable and has idle periods; reduce cost" → serverless. "Large video files, results can take minutes" → asynchronous.
**Trap.** Batch is the **lowest cost** for big offline jobs. Do not pick a real-time endpoint for nightly scoring.

## 1.5 When AI/ML is a good fit, and when it is not

Use ML when:
- the rules are too complex to write by hand (fraud patterns, image content);
- the patterns change over time, and the model can retrain;
- you have enough good data;
- you need scale (millions of decisions).

**Do not** use ML when:
- you need an **exact, deterministic** result that a simple rule or formula can give (tax calculation, a fixed discount rule);
- you need **full explainability** by law and a simple rule meets the need;
- you have **no data** or very little data;
- the **cost is more than the benefit**.

**Traditional ML vs a foundation model** (new in exam guide v1.2):

| Pick traditional ML when | Pick an FM / generative AI when |
| --- | --- |
| Tabular prediction (churn, price, fraud score) | Open-ended language or content tasks (summarize, draft, chat) |
| You need strong explainability or the regulator asks for it | You need to handle many tasks with one model |
| Low cost per prediction and low latency matter most | You have little labeled data, but the FM already "knows" the domain |
| The output is a number or a class | The output is free text, code or an image |

**How the exam tests it.** "A bank must explain each loan decision to regulators" → a simple, explainable model (or rules), not a large FM.
**Trap.** "Use generative AI" is not the default right answer. If a rule or a classic model solves it more cheaply and more clearly, that is the answer.

## 1.6 AWS managed AI services (no ML expertise needed)

Learn this table. Many questions are "which service?"

| Need | Service |
| --- | --- |
| Speech → text (call transcripts, subtitles) | **Amazon Transcribe** (Transcribe Call Analytics for contact centers) |
| Text → speech (natural voice) | **Amazon Polly** |
| Translate text between languages | **Amazon Translate** |
| Text insights: sentiment, entities, key phrases, language, **PII detection** | **Amazon Comprehend** (Comprehend Medical for health text) |
| Extract text, forms, tables from scanned documents | **Amazon Textract** |
| Image and video analysis: objects, faces, labels, unsafe content, text in images | **Amazon Rekognition** |
| Chatbot with voice or text (intents, slots) | **Amazon Lex** |
| Personalized recommendations ("customers who bought…") | **Amazon Personalize** |
| Intelligent enterprise search over documents | **Amazon Kendra** |
| Time-series forecasting | Amazon Forecast (closed to new customers) → today use **SageMaker Canvas** forecasting |
| Fraud detection | Amazon Fraud Detector (closed to new customers) → today use SageMaker AI |
| Human review of ML predictions | **Amazon Augmented AI (A2I)** |
| Build, train, deploy any custom model | **Amazon SageMaker AI** |
| Generative AI with FMs through one API | **Amazon Bedrock** (Day 2) |
| Generative AI assistant for business users: answers from company data, BI dashboards, research, automation | **Amazon Quick** (Quick Suite; it includes the former QuickSight and Amazon Q Business capabilities) |
| AI coding assistant / agentic IDE that turns a spec into code | **Kiro** (and **Amazon Q Developer** in the IDE and CLI) |

**How the exam tests it.** A short business scenario. Pick one service.
**Traps (look-alikes).**
- **Textract vs Rekognition**: text and tables from *documents* → Textract. Objects or faces in *photos* → Rekognition. (Rekognition can read short text in a scene, such as a street sign, but not forms and tables.)
- **Comprehend vs Textract**: Comprehend *understands* text that you already have. Textract *extracts* text from images and PDFs. A pipeline often uses Textract, then Comprehend.
- **Transcribe vs Polly**: Transcribe = audio in, text out. Polly = text in, audio out.
- **Lex vs Kendra vs Bedrock**: Lex = a structured bot that has intents and slots ("book a hotel"). Kendra = search that finds documents. Bedrock = generative answers.
- **Personalize vs Comprehend**: recommendations → Personalize, not Comprehend.

## 1.7 The ML development lifecycle

Learn this order. Ordering questions use it.

1. **Business goal** and success metric
2. **Data collection** (S3, data lake, AWS Glue)
3. **Exploratory data analysis (EDA)** and **data preparation**: clean, fix missing values, remove duplicates (SageMaker **Data Wrangler**, AWS Glue DataBrew)
4. **Feature engineering**: create and select the inputs that the model uses (store them in SageMaker **Feature Store**)
5. **Model training** (SageMaker training jobs, built-in algorithms, or **JumpStart** pre-trained models)
6. **Hyperparameter tuning**: change settings such as learning rate, epochs and batch size (SageMaker **automatic model tuning**)
7. **Evaluation** on held-out test data
8. **Deployment** (endpoints; register versions in the SageMaker **Model Registry**)
9. **Monitoring** for data drift and quality (SageMaker **Model Monitor**) → **retrain**

Supporting services:
- **SageMaker Pipelines** — automate the steps (CI/CD for ML).
- **SageMaker Clarify** — bias detection and explainability (Day 2, Domain 4).
- **SageMaker Canvas** — no-code ML for business analysts.
- **SageMaker JumpStart** — a hub of pre-trained models and solutions that you deploy in your account.
- **SageMaker Model Cards** — document a model's purpose, risks and training data.
- **SageMaker Ground Truth** — data labeling.

**Data splits.** Training set (the model learns), validation set (tune hyperparameters), test set (final, unbiased score). Never test on training data.

**Hyperparameters vs parameters.** Parameters (weights) are what the model *learns*. Hyperparameters are what *you set* before training (learning rate, number of epochs, tree depth).

**Fixes for fit problems:**
- Overfitting → more data, data augmentation, regularization, early stopping, a simpler model, fewer features.
- Underfitting → a more complex model, more features, train longer.

**Sources of models.** Use an open-source pre-trained model, or train a custom model. **Production options:** a **managed API service** (Bedrock: no servers, pay per token, fast to start) or a **self-hosted API** (a SageMaker endpoint or EC2/EKS: more control, you manage scaling and patching).

**MLOps** — DevOps ideas applied to ML: experiment tracking, **repeatable processes**, **scalable systems**, version control for data, code and models, automated retraining, **model monitoring**, and controlling **technical debt** (models break silently as the data changes). **Production readiness** = tested, monitored, versioned, secure, with a rollback plan.

**How the exam tests it.**
- "Store and share features across teams" → Feature Store.
- "Model accuracy is dropping in production" → Model Monitor (data drift) → retrain.
- "Business analysts with no code" → Canvas.
- "Automate the workflow from data to deployment" → Pipelines.
- "Label 100,000 images" → Ground Truth.

**Trap.** Model Monitor watches a deployed model. Clarify explains a model and checks it for bias. Model Registry stores versions. Model Cards are documentation. These four are easy to mix up.

## 1.8 Metrics

**Classification** (from the confusion matrix: TP, FP, TN, FN):

| Metric | Formula | Use when |
| --- | --- | --- |
| **Accuracy** | (TP+TN) / all | Classes are balanced |
| **Precision** | TP / (TP+FP) | A false positive is expensive (a spam filter that blocks real email) |
| **Recall** (sensitivity) | TP / (TP+FN) | A false negative is expensive (missed cancer, missed fraud) |
| **F1 score** | Harmonic mean of precision and recall | Classes are imbalanced, and you need a balance |
| **AUC-ROC** | Area under the ROC curve (0.5 = random, 1.0 = perfect) | Compare classifiers across thresholds |

**Regression:** MAE (average error), **RMSE** (punishes large errors more), R² (how much of the variance the model explains; closer to 1 is better).

**Business metrics:** ROI, cost per user or per transaction, development cost, customer feedback, conversion rate, time saved.

**How the exam tests it.** "Fraud is 0.1% of transactions. The model has 99.9% accuracy, but it catches no fraud." → accuracy is misleading; use recall / F1.
**Trap.** For "do not miss any positive case" → **recall**. For "when the model says positive, it must be right" → **precision**.

---

## Session 1 check — 5 questions

1. A retailer has 3 years of daily sales and wants to predict next month's daily sales. Which kind of problem is this?
   A. Clustering B. Time-series forecasting (regression) C. Binary classification D. Reinforcement learning
2. A hospital model screens scans for a disease. Missing a sick patient is the worst outcome. Which metric should the team maximize?
   A. Precision B. Accuracy C. Recall D. RMSE
3. A company has scanned PDF invoices and needs the vendor name, the totals and the line-item tables in a database. Which service?
   A. Amazon Rekognition B. Amazon Comprehend C. Amazon Textract D. Amazon Kendra
4. A model scores 98% on training data and 61% on test data. What is the problem, and what is one fix?
   A. Underfitting; add layers B. Overfitting; add more training data or regularization C. Data drift; use Model Monitor D. Bias; use Clarify
5. A team must score 50 million customer records every Sunday night. Latency does not matter. Cost matters. Which inference option?
   A. Real-time endpoint B. Serverless inference C. Batch transform D. Asynchronous inference

<details><summary>Answers</summary>

1. **B.** A number over time = regression on time-series data. Clustering has no target. Classification predicts a category.
2. **C.** Recall reduces false negatives (missed sick patients). Precision reduces false positives.
3. **C.** Textract extracts text, forms and tables from documents. Rekognition is for images and video. Comprehend analyzes text that you already have.
4. **B.** A large gap between training and test scores = overfitting. Drift is a production problem over time.
5. **C.** Batch transform scores a full dataset offline at the lowest cost. Endpoints are for on-demand requests.
</details>

## Session 1 cheat sheet

- AI ⊃ ML ⊃ deep learning ⊃ generative AI. Hand-written rules = AI, not ML.
- Labeled data → supervised (classification = category, regression = number). No labels → unsupervised (clustering, anomaly detection). Reward → reinforcement learning.
- Inference: real-time (ms), serverless (spiky traffic), asynchronous (big payloads, long jobs), batch (offline, cheapest).
- Do not use ML for deterministic rules, when there is no data, or when the cost is more than the benefit.
- Transcribe = speech→text · Polly = text→speech · Translate · Comprehend = text insights + PII · Textract = documents → text and tables · Rekognition = images/video · Lex = bot · Kendra = search · Personalize = recommendations · A2I = human review · Quick = business AI assistant + BI · Kiro / Q Developer = coding.
- Lifecycle: goal → collect → EDA/prep → features → train → tune → evaluate → deploy → monitor → retrain.
- SageMaker map: Data Wrangler (prep) · Feature Store (features) · Ground Truth (labels) · JumpStart (pre-trained models) · Canvas (no-code) · Pipelines (automation) · Model Registry (versions) · Model Monitor (drift) · Clarify (bias + explainability) · Model Cards (documentation).
- Overfit = great on training, bad on test → more data, regularization, early stopping. Underfit = bad on both → more complex model.
- Precision = "when it says yes, it is right." Recall = "it finds all the yeses." Imbalanced data → F1, not accuracy.

---

# Session 2 — Domain 2: Fundamentals of Generative AI (24%)

## 2.1 Core concepts

| Concept | Meaning | Why it matters on the exam |
| --- | --- | --- |
| **Token** | A piece of text (about ¾ of an English word). Models read and write tokens. | **Pricing** is per input token and per output token. The **context window** is measured in tokens. |
| **Context window** | The maximum number of tokens that the model can process at once (the prompt + the output) | A long document may not fit → use chunking + RAG |
| **Chunking** | Split documents into smaller pieces before you embed them | Too large = noisy retrieval; too small = lost meaning. Use overlap between chunks. |
| **Embedding** | A list of numbers (a **vector**) that represents the meaning of text or an image | Similar meanings have vectors that are near each other → semantic search |
| **Vector database** | Stores embeddings and finds the nearest ones fast | OpenSearch Serverless, Aurora/RDS PostgreSQL with pgvector, S3 Vectors, Neptune Analytics, MemoryDB, DocumentDB |
| **Transformer** | The neural network architecture behind LLMs. **Self-attention** lets each token "look at" all other tokens. | Explains why LLMs understand context |
| **Foundation model** | A large model pre-trained on broad data; adapt it with prompts, RAG or fine-tuning | — |
| **Multimodal model** | Takes or makes more than one data type (text + image + audio) | "Describe this image" or "answer questions about a chart" |
| **Diffusion model** | Makes images by starting from noise and removing it step by step | Image generation (Stable Diffusion, Amazon Nova Canvas) |
| **Prompt engineering** | Design the input to get a better output | Day 2 |
| **Context engineering** | Control *everything* that goes into the context window: the system prompt, retrieved documents, tool results, memory, conversation history. Include what helps. Leave out noise. | New in v1.2. Better context → fewer hallucinations, lower token cost |

**Inference parameters** (you set these per request):

| Parameter | Effect |
| --- | --- |
| **Temperature** | Low (0–0.3) = focused, repeatable, factual. High (0.8+) = creative, varied. |
| **Top P** (nucleus sampling) | Sample only from the most likely tokens whose probabilities add up to P. Lower = more focused. |
| **Top K** | Sample only from the K most likely tokens |
| **Maximum tokens (length)** | Limits the output length → controls cost and latency |
| **Stop sequences** | Strings that end the generation |

**How the exam tests it.** "Responses are too random for a compliance FAQ" → lower the temperature. "Outputs are cut off" → increase max tokens. "Costs are too high" → shorter prompts, a smaller model, limit max tokens, batch inference, prompt caching.
**Trap.** Temperature does **not** make the model more accurate about facts that it does not know. Hallucinations about company data need **RAG**, not a temperature change.

## 2.2 Use cases

Generative AI fits: summarization, chatbots and customer service assistants, translation, code generation, content drafting (marketing, email), image / video / audio generation, semantic search, question answering over documents, recommendation explanations, data extraction from free text, and **customer service agents** that take actions.

**Trap.** Precise numeric prediction on tabular data (demand forecast, credit score) → traditional ML, not an LLM.

## 2.3 The foundation model lifecycle

1. **Data selection** (large, broad, cleaned data)
2. **Model selection** (or pre-training your own — very rare and expensive)
3. **Pre-training** (self-supervised, next-token prediction)
4. **Fine-tuning / alignment** (instruction tuning, RLHF)
5. **Evaluation** (benchmarks, human review, task metrics)
6. **Deployment**
7. **Feedback** → improve

For most companies: **select an existing FM → adapt it → evaluate → deploy → collect feedback.** You do not pre-train.

## 2.4 Agentic AI concepts (new emphasis in v1.2)

| Concept | Meaning |
| --- | --- |
| **Agent** | An FM in a loop: reason → choose a tool → act → observe the result → repeat until the goal is met |
| **Tool use (function calling)** | The model outputs a structured request to call an API, a database query or code. Your code runs it and returns the result. |
| **Memory** | **Short-term** = the current session and conversation. **Long-term** = facts kept across sessions (user preferences, past outcomes). |
| **Orchestration / workflow** | The control logic that orders the steps: fixed workflows (predictable) or model-driven planning (flexible) |
| **Multi-agent system** | Several specialized agents. A **supervisor** agent routes work to sub-agents (for example, a billing agent and a technical agent). |
| **Model Context Protocol (MCP)** | An open standard that connects agents to external tools and data sources in one consistent way. An MCP server exposes tools; the agent (MCP client) discovers and calls them. Build once, use with many agents. |
| **Agent-to-agent communication** | Agents pass tasks and results to each other (for example, with the A2A protocol) |
| **Human in the loop** | A person approves high-risk actions (refunds, deletes, payments) |

**How the exam tests it.** "Connect an agent to many internal systems through a standard interface" → MCP. "One agent routes requests to specialist agents" → multi-agent with a supervisor. "Remember the user's preferences across sessions" → long-term memory.
**Trap.** An agent is not the same as RAG. RAG *retrieves information* to answer. An agent *takes actions* and can use RAG as one of its tools.

## 2.5 Advantages and limits of generative AI

**Advantages:** adaptability (one model, many tasks), responsiveness, simplicity (natural-language interface), speed to market, lower barrier to entry, personalization at scale.

**Limits and risks:**

| Limit | Meaning | Mitigation |
| --- | --- | --- |
| **Hallucination** | Fluent but false output | RAG grounding, Guardrails contextual grounding check, human review, cite sources |
| **Nondeterminism** | The same prompt can give different outputs | Low temperature; evaluate with many samples |
| **Interpretability** | It is hard to explain *why* the model produced an output | Use simpler models where explanation is required; document with Model Cards |
| **Inaccuracy / stale knowledge** | The training data has a cutoff date | RAG with current data |
| **Bias and toxicity** | Learned from the training data | Guardrails, evaluation, diverse data |
| **IP and privacy** | The output can resemble copyrighted or private data | Data governance, filters, indemnified models |
| **Cost and latency** | Large models are slow and expensive | Smaller models, distillation, caching, batch |

## 2.6 How to select a generative AI model

Criteria: **model type and modality** (text, image, multimodal, embeddings), **performance** on your task (evaluate it), **capabilities** (languages, context window length, tool use), **constraints** (latency, cost per token), **compliance** (data residency, licensing), customization support, and **prompt caching support** (it lowers the cost of repeated long prompts).

**Business metrics for generative AI:** conversion rate, **average revenue per user (ARPU)**, **customer lifetime value (CLV)**, cross-domain performance, efficiency (time saved, tickets deflected), accuracy, user satisfaction (CSAT).

**How the exam tests it.** "How will the company measure the business value of a shopping assistant?" → conversion rate, ARPU, CLV — not ROUGE or F1.
**Trap.** Technical metrics (ROUGE, BLEU, F1) measure the model. Business metrics measure value. Read whether the question asks about the *model* or about the *business*.

## 2.7 AWS infrastructure for generative AI

| Service | What it is | Pick it when |
| --- | --- | --- |
| **Amazon Bedrock** | Fully managed, serverless access to many FMs (Anthropic Claude, Meta Llama, Amazon Nova and Titan, Mistral, Cohere, AI21, Stability AI, and others) through one API | Build generative AI apps fast; no infrastructure; your data is not used to train the base models |
| **Amazon SageMaker JumpStart** | Hub of pre-trained and open models that you deploy and fine-tune **on SageMaker in your account** | You need full control of the model, the instance type or the training |
| **PartyRock** | A free playground (on Bedrock) to build small generative AI apps with no code | Learning and quick experiments |
| **Amazon Quick** | Business AI assistant over company data, with BI, research and automation | Employees ask questions about company data; no build needed |
| **Kiro / Amazon Q Developer** | AI coding help | Developers |
| **Amazon Bedrock AgentCore** | Managed services to deploy and run agents securely at scale (Day 2) | Production agents |

**Advantages of AWS managed generative AI:** accessibility, lower barrier to entry, efficiency, cost-effectiveness, speed to market, and security / compliance / privacy built in (encryption, IAM, VPC endpoints, data stays in the Region).

**Cost trade-offs:**

| Option | Notes |
| --- | --- |
| **On-demand** (per token) | Pay as you go. Good for variable or low traffic. |
| **Batch inference** | About 50% lower price than on-demand for large offline jobs |
| **Provisioned Throughput** | Buy model units for a fixed term → guaranteed throughput for steady, high traffic. Many custom (fine-tuned) models are served this way. |
| **Prompt caching** | Reuse a long, repeated prompt prefix → lower cost and latency |
| **Model choice** | A smaller model is cheaper and faster. Use a large model only when the task needs it. |
| **Cross-Region inference** | More throughput and availability across Regions |

Other trade-offs: responsiveness (latency), availability, redundancy, performance, Regional coverage (not every model is in every Region).

**How the exam tests it.** "Steady, predictable, high volume; must guarantee throughput" → Provisioned Throughput. "Unpredictable, low volume" → on-demand. "Process 1 million documents overnight, at the lowest cost" → batch inference.
**Trap.** Provisioned Throughput is not the cheapest option for low traffic. It costs money even when it is idle.

---

## Session 2 check — 5 questions

1. A legal team wants a contract summarizer to give the same style of summary every time, with no creative wording. Which change helps most?
   A. Increase temperature B. Decrease temperature C. Increase Top K D. Remove stop sequences
2. A support chatbot gives confident but wrong answers about the company's current return policy. What is the best fix?
   A. Increase max tokens B. Pre-train a new model C. Use RAG to ground answers in the current policy documents D. Increase temperature
3. A company wants one agent to use 20 internal tools. The tools must also work with other agents later, through one standard interface. What should they use?
   A. Model Context Protocol (MCP) servers B. Amazon Lex intents C. A larger context window D. SageMaker Pipelines
4. A startup has a steady, high volume of requests and needs guaranteed throughput for its Bedrock model. Which pricing option fits?
   A. On-demand B. Batch inference C. Provisioned Throughput D. PartyRock
5. Which metrics best show the business value of a generative AI shopping assistant? (Choose TWO.)
   A. Conversion rate B. ROUGE score C. Average revenue per user D. Perplexity E. BLEU score

<details><summary>Answers</summary>

1. **B.** Low temperature = more consistent, less random. Higher temperature or Top K = more variety.
2. **C.** RAG gives the model current company facts. Pre-training is expensive and still goes stale. Length and temperature do not add facts.
3. **A.** MCP is the open standard that connects agents to tools and data. Lex is for bots with intents.
4. **C.** Provisioned Throughput guarantees capacity for steady load. On-demand has no guarantee. Batch is for offline jobs.
5. **A, C.** These are business metrics. ROUGE, BLEU and perplexity measure the model's text, not business value.
</details>

## Session 2 cheat sheet

- Token = billing unit and context-window unit. Chunk → embed → store vectors → search by meaning.
- Transformer + self-attention = LLM. Diffusion = images from noise. Multimodal = several data types.
- Temperature low = consistent, high = creative. Max tokens = length and cost. Top P / Top K = how wide the sampling is.
- Hallucination about company data → RAG (not temperature, not pre-training).
- Context engineering = put the right content (instructions, documents, tool results, memory) in the window and leave out the noise.
- Agent = reason → tool → observe → repeat. MCP = the standard way to connect agents to tools and data. Supervisor + specialist agents = multi-agent. Memory: short-term (session) and long-term (across sessions).
- Limits: hallucination, nondeterminism, interpretability, stale knowledge, bias, IP/privacy, cost.
- Select a model by modality, task performance, context length, latency, cost, compliance and caching support.
- Business value = conversion rate, ARPU, CLV, efficiency, CSAT. Model quality = ROUGE / BLEU / F1.
- Bedrock = managed FMs through one API (serverless). JumpStart = models on SageMaker in your account (control). PartyRock = playground. Quick = business assistant. Kiro / Q Developer = coding.
- Pricing: on-demand (variable), batch (~50% less, offline), Provisioned Throughput (steady, guaranteed, many custom models), prompt caching (repeated long prompts).
</content>
</invoke>
