# Sprint Day 1 (plain English) — Domain 1 (20%) and Domain 2 (24%)

> AIF-C01 4-day sprint · Day 1 of 4 · Teach · [Sprint overview](README.md) · Next: [Day 2](day-2-plain.md) · Same content in the compact style: [day-1.md](day-1.md)

By the end of today you should be able to look at almost any business scenario and say whether it's AI, ML, deep learning or generative AI, which kind of ML it needs, and which AWS service would handle it. You should also be able to explain how a foundation model works, what drives its cost, and where it tends to go wrong.

| Block | Time | What you'll do |
| --- | --- | --- |
| Session 1 | 2 h 30 min | Domain 1 (fundamentals of AI and ML), then the 5-question check and the cheat sheet |
| Session 2 | 2 h 30 min | Domain 2 (fundamentals of generative AI), then the 5-question check and the cheat sheet |
| Review | 30 min | Copy every question you missed into `notes/weak-answers.md`, tagged with its domain |

Each topic below follows the same pattern: the concept itself, then **How the exam tests it**, then **Trap**. The concept sections are there so you understand the material; the last two lines are where most people actually lose points, so slow down there.

---

# Session 1 — Domain 1: Fundamentals of AI and ML (20%)

## 1.1 The vocabulary, from broadest to narrowest

Think of these terms as nested circles. AI is the biggest circle, machine learning sits inside it, deep learning sits inside machine learning, and generative AI sits inside deep learning.

| Term | What it really means | Example |
| --- | --- | --- |
| **AI** | Any system that performs a task we'd normally associate with human intelligence. It doesn't have to learn — a hand-written rules engine counts. | A chess program, a rules-based chatbot |
| **Machine learning (ML)** | AI that learns patterns from data instead of following rules a developer wrote. | A fraud model trained on past transactions |
| **Deep learning (DL)** | ML built on neural networks with many layers. It shines on messy, unstructured data like images, audio and free text. | Image recognition, speech-to-text |
| **Neural network** | Layers of connected nodes, each connection carrying a weight. Training is the process of adjusting those weights. | — |
| **Generative AI** | Deep learning models that create new content — text, images, code, audio — rather than just classifying or predicting. | Claude on Amazon Bedrock drafting an email |
| **Foundation model (FM)** | A very large model pre-trained on huge, broad datasets so it can be adapted to many different tasks. | Claude, Llama, Amazon Nova, Titan |
| **Large language model (LLM)** | A foundation model specialized in language (and usually code). | — |
| **Agentic AI** | A setup where a model plans its own steps, calls tools, and acts toward a goal with little human input along the way. | An agent that reads a ticket, checks logs, and opens a pull request |
| **Computer vision (CV)** | AI that understands images and video. | Spotting defects on a production line |
| **Natural language processing (NLP)** | AI that understands or generates human language. | Sentiment analysis on product reviews |

A few more terms that come up constantly:

- An **algorithm** is the method (XGBoost, linear regression). A **model** is what you get after training that algorithm on your data.
- **Training** is the learning phase. **Inference** is when the finished model makes predictions on new data — that's what happens every time an app calls the model in production.
- **Overfitting** means the model memorized the training data: it scores brilliantly in training and poorly on anything new. **Underfitting** means the model is too simple to capture the pattern, so it does badly everywhere. You want a good fit — solid on both.
- **Bias**, in the model sense, means the model produces systematically unfair or wrong results for certain groups. **Fairness** is the goal of treating groups equitably.

**How the exam tests it.** You'll get a short scenario and be asked which type of AI it describes, or which term fits.

**Trap.** A system that follows rules a developer wrote is AI, but it is *not* machine learning. Not all AI is ML, and not all ML is deep learning — the exam likes to blur these.

## 1.2 Types of learning

The quickest way to identify the learning type is to ask two questions: *what does the data look like*, and *what is the model trying to produce?*

| Type | The data | The goal | Typical scenario |
| --- | --- | --- | --- |
| **Supervised** | Labeled — every input comes with the correct answer | Predict a label or a number | Predicting house prices; flagging spam |
| **Unsupervised** | Unlabeled | Discover structure on its own | Customer segmentation; spotting anomalies |
| **Reinforcement learning (RL)** | An environment that hands out rewards and penalties | Learn the actions that earn the most reward over time | Robot navigation, AWS DeepRacer, games |
| **Self-supervised** | Unlabeled data that generates its own labels (e.g., hide the next word and predict it) | Pre-train foundation models | How LLMs learn language in the first place |
| **RLHF** | Humans ranking pairs of model responses | Teach a model which answers people prefer | Making a chatbot more helpful and safer |

Supervised learning splits into two jobs:

- **Classification** predicts a category — either two options (fraud or not) or several (cat, dog, bird).
- **Regression** predicts a number — a price, a temperature, next week's demand.

Unsupervised learning usually shows up as:

- **Clustering** — grouping similar items, such as customer segments (k-means is the classic algorithm).
- **Anomaly detection** — finding the odd ones out, like a login pattern that doesn't match anything normal.
- **Dimensionality reduction** — compressing many features into fewer (PCA).

**How the exam tests it.** The scenario describes the data and the desired output, and you choose the learning type. "Historical data with known outcomes" points to supervised. "No labels, find natural groups" points to clustering. "Trial and error with rewards" points to reinforcement learning.

**Trap.** Watch the verb. "Predict *whether* a customer will churn" is a yes/no question, so it's classification. "Predict *how much* a customer will spend" is a number, so it's regression.

## 1.3 Types of data

| Data | Example | Why it matters |
| --- | --- | --- |
| **Labeled vs unlabeled** | Images tagged "cat" vs a folder of raw photos | Labels are expensive to create. **SageMaker Ground Truth** helps by combining human labelers with active learning. |
| **Structured / tabular** | Database tables, CSV files | Classic ML algorithms like XGBoost handle this well |
| **Unstructured** | Text, images, audio, video | This is where deep learning and foundation models earn their keep |
| **Time-series** | Daily sales, CPU usage per minute | Used for forecasting. Order matters, so you can't shuffle it randomly when splitting data. |
| **Image** | Photos, scans | Computer vision, Rekognition |
| **Text** | Documents, reviews | NLP, Comprehend, LLMs |

## 1.4 Ways to run inference

Once a model is trained, you have to decide how it will serve predictions. SageMaker AI offers four options, and the exam expects you to match each to its scenario.

| Option | Best for | SageMaker AI name |
| --- | --- | --- |
| **Real-time** | Steady traffic where each request needs an answer in milliseconds | Real-time endpoint |
| **Serverless** | Spiky or infrequent traffic, where an occasional cold start is acceptable | Serverless inference |
| **Asynchronous** | Large inputs (up to 1 GB) or slow processing (up to an hour); requests wait in a queue | Asynchronous inference |
| **Batch** | Scoring an entire dataset at once, with no need for an immediate answer | Batch transform |

**How the exam tests it.** "Score 10 million records every night" is batch. "Respond within milliseconds during checkout" is real-time. "Traffic is unpredictable with long idle stretches, and the company wants to cut cost" is serverless. "Large video files, and results can take several minutes" is asynchronous.

**Trap.** Batch is the cheapest way to handle big offline jobs. If the question mentions nightly or weekly scoring, don't pick a real-time endpoint — you'd be paying for always-on capacity you don't need.

## 1.5 When ML makes sense — and when it doesn't

ML is a good fit when the rules are too complicated to write by hand (fraud patterns, what's in a photo), when patterns shift over time and the model can be retrained, when you have enough good data, and when you need decisions at large scale.

It's a poor fit when:

- a simple formula or rule gives an exact, deterministic answer (calculating tax from a rate table, applying a fixed discount);
- the law demands complete explainability and a simple rule already does the job;
- you have little or no data;
- the cost of building and running the model outweighs the benefit.

**Traditional ML or a foundation model?** This comparison was added in exam guide v1.2.

| Traditional ML fits better when… | A foundation model fits better when… |
| --- | --- |
| You're predicting from tabular data (churn, price, fraud score) | The task is open-ended language or content work — summarizing, drafting, chatting |
| Regulators need clear explanations for each decision | One model needs to handle many different tasks |
| Low cost per prediction and low latency are the priorities | You have little labeled data, but the FM already knows the domain |
| The output is a number or a category | The output is free text, code, or an image |

**How the exam tests it.** "A bank must explain every loan decision to regulators" — the answer is a simple, explainable model or a rules engine, not a large foundation model.

**Trap.** "Use generative AI" is not automatically right. If a rule or a classic model solves the problem more cheaply and transparently, that's the answer the exam wants.

## 1.6 AWS AI services that need no ML expertise

These are pre-trained, managed services you call through an API. A large share of exam questions boil down to "which service?", so this table is worth memorizing.

| You need to… | Use |
| --- | --- |
| Turn speech into text (call transcripts, subtitles) | **Amazon Transcribe** (Call Analytics for contact centers) |
| Turn text into natural-sounding speech | **Amazon Polly** |
| Translate text between languages | **Amazon Translate** |
| Pull insights from text: sentiment, entities, key phrases, language, PII | **Amazon Comprehend** (Comprehend Medical for clinical text) |
| Extract text, forms and tables from scanned documents | **Amazon Textract** |
| Analyze images and video: objects, faces, labels, unsafe content | **Amazon Rekognition** |
| Build a chatbot (voice or text) driven by intents and slots | **Amazon Lex** |
| Generate personalized recommendations | **Amazon Personalize** |
| Search across company documents intelligently | **Amazon Kendra** |
| Forecast time-series data | Amazon Forecast is closed to new customers — use **SageMaker Canvas** forecasting today |
| Detect fraud | Amazon Fraud Detector is closed to new customers — use SageMaker AI today |
| Route model predictions to human reviewers | **Amazon Augmented AI (A2I)** |
| Build, train and deploy any custom model | **Amazon SageMaker AI** |
| Use foundation models through a single API | **Amazon Bedrock** (covered in depth on Day 2) |
| Give business users an AI assistant over company data, with dashboards, research and automation | **Amazon Quick** (Quick Suite, which now includes what used to be QuickSight and Amazon Q Business) |
| Help developers write code with AI, including spec-driven agentic development | **Kiro**, plus **Amazon Q Developer** in the IDE and CLI |

**How the exam tests it.** A one- or two-sentence business scenario, and you pick the service.

**Traps — the look-alikes:**

- **Textract or Rekognition?** If it's text and tables in a *document*, it's Textract. If it's objects or faces in a *photo*, it's Rekognition. Rekognition can read a street sign in a picture, but not a form.
- **Comprehend or Textract?** Textract *gets* the text out of an image or PDF; Comprehend *understands* text you already have. Real pipelines often chain them: Textract first, then Comprehend.
- **Transcribe or Polly?** Transcribe turns audio into text; Polly turns text into audio. They're mirror images.
- **Lex, Kendra or Bedrock?** Lex is a structured bot with intents and slots ("book a hotel"). Kendra finds the right documents. Bedrock generates answers.
- **Personalize or Comprehend?** Anything about recommendations is Personalize.

## 1.7 The ML development lifecycle

Ordering questions often use this sequence, so know it cold:

1. **Define the business goal** and how you'll measure success
2. **Collect the data** (S3, a data lake, AWS Glue)
3. **Explore and prepare the data** — clean it, fill gaps, remove duplicates (SageMaker **Data Wrangler**, AWS Glue DataBrew)
4. **Engineer features** — create and select the inputs the model will use, and store them in SageMaker **Feature Store**
5. **Train the model** (SageMaker training jobs, built-in algorithms, or pre-trained models from **JumpStart**)
6. **Tune hyperparameters** — learning rate, epochs, batch size (SageMaker **automatic model tuning**)
7. **Evaluate** on held-out test data
8. **Deploy** to an endpoint, registering the version in the SageMaker **Model Registry**
9. **Monitor** for drift and quality issues (SageMaker **Model Monitor**), and **retrain** when needed

Supporting tools you should recognize:

- **SageMaker Pipelines** automates the whole flow — CI/CD for ML.
- **SageMaker Clarify** detects bias and explains predictions (more on this tomorrow).
- **SageMaker Canvas** is no-code ML for business analysts.
- **SageMaker JumpStart** is a hub of pre-trained models you can deploy in your own account.
- **SageMaker Model Cards** document a model's purpose, risks and training data.
- **SageMaker Ground Truth** handles data labeling.

**Splitting your data.** The training set is what the model learns from, the validation set is what you use to tune hyperparameters, and the test set gives the final, unbiased score. Never evaluate on data the model trained on.

**Parameters vs hyperparameters.** Parameters (the weights) are learned by the model during training. Hyperparameters are the knobs you set before training starts — learning rate, number of epochs, tree depth.

**Fixing fit problems.** For overfitting, add more (or more varied) data, use data augmentation, add regularization, stop training early, or simplify the model. For underfitting, use a more complex model, add features, or train longer.

**Where models come from and how they're served.** You can start from an open-source pre-trained model or train your own. In production, you can call a **managed API** (Bedrock — no servers, pay per token, quick to start) or run a **self-hosted endpoint** (SageMaker or EC2/EKS — more control, but you own scaling and patching).

**MLOps** applies DevOps thinking to ML: experiment tracking, repeatable processes, scalable infrastructure, versioning for data, code and models, automated retraining, and continuous monitoring. It also means keeping **technical debt** under control — ML systems can quietly degrade as the world changes around them. A model is **production-ready** when it's tested, monitored, versioned, secured, and has a rollback plan.

**How the exam tests it.** "Store and share features across teams" → Feature Store. "Accuracy is slipping in production" → Model Monitor, then retrain. "Business analysts who don't code" → Canvas. "Automate everything from data prep to deployment" → Pipelines. "Label 100,000 images" → Ground Truth.

**Trap.** Four SageMaker features sound alike but do very different jobs: Model Monitor watches a deployed model, Clarify explains it and checks for bias, Model Registry stores its versions, and Model Cards document it.

## 1.8 Metrics

**Classification metrics** all come from the confusion matrix (true positives, false positives, true negatives, false negatives):

| Metric | Formula | Reach for it when… |
| --- | --- | --- |
| **Accuracy** | (TP + TN) / everything | The classes are roughly balanced |
| **Precision** | TP / (TP + FP) | False alarms are costly — e.g., a spam filter that hides real emails |
| **Recall** (sensitivity) | TP / (TP + FN) | Misses are costly — e.g., an undetected cancer or an unflagged fraud |
| **F1 score** | Harmonic mean of precision and recall | The classes are imbalanced and you need a balance of both |
| **AUC-ROC** | Area under the ROC curve (0.5 is a coin flip, 1.0 is perfect) | Comparing classifiers across all thresholds |

**Regression metrics:** MAE is the average size of the errors; **RMSE** penalizes big errors more heavily; R² tells you how much of the variation the model explains (closer to 1 is better).

**Business metrics:** ROI, cost per user or transaction, development cost, customer feedback, conversion rate, time saved.

**How the exam tests it.** "Fraud is 0.1% of transactions. The model is 99.9% accurate but catches no fraud." The point is that accuracy is misleading on imbalanced data — recall or F1 is what matters.

**Trap.** If the scenario says "we can't afford to miss a positive case," that's **recall**. If it says "when the model flags something, it had better be right," that's **precision**.

---

## Session 1 check — 5 questions

1. A retailer has three years of daily sales and wants to predict next month's daily sales. What kind of problem is this?
   A. Clustering B. Time-series forecasting (regression) C. Binary classification D. Reinforcement learning
2. A hospital model screens scans for a disease, and missing a sick patient is the worst possible outcome. Which metric should the team maximize?
   A. Precision B. Accuracy C. Recall D. RMSE
3. A company has scanned PDF invoices and needs the vendor name, totals and line-item tables loaded into a database. Which service?
   A. Amazon Rekognition B. Amazon Comprehend C. Amazon Textract D. Amazon Kendra
4. A model scores 98% on training data but only 61% on test data. What's wrong, and what's one fix?
   A. Underfitting; add layers B. Overfitting; add more training data or regularization C. Data drift; use Model Monitor D. Bias; use Clarify
5. A team must score 50 million customer records every Sunday night. Latency doesn't matter, but cost does. Which inference option?
   A. Real-time endpoint B. Serverless inference C. Batch transform D. Asynchronous inference

<details><summary>Answers</summary>

1. **B.** You're predicting a number over time, which is regression on time-series data. Clustering has no target variable, and classification predicts categories rather than quantities.
2. **C.** Recall measures how many actual positives the model catches, so maximizing it minimizes missed patients. Precision would matter more if false alarms were the bigger concern.
3. **C.** Textract is built to pull text, forms and tables out of documents. Rekognition works on images and video, and Comprehend analyzes text you already have.
4. **B.** A big gap between training and test performance is the classic sign of overfitting. Drift is something that happens in production over time, not during evaluation.
5. **C.** Batch transform scores a whole dataset offline at the lowest cost. Endpoints are designed for on-demand requests and cost more to keep running.
</details>

## Session 1 cheat sheet

- AI contains ML, ML contains deep learning, deep learning contains generative AI. Hand-written rules are AI but not ML.
- Labeled data means supervised learning (classification for categories, regression for numbers). No labels means unsupervised (clustering, anomaly detection). Rewards mean reinforcement learning.
- Inference: real-time for millisecond responses, serverless for spiky traffic, asynchronous for big payloads or long jobs, batch for offline scoring at the lowest cost.
- Skip ML when a deterministic rule works, when there's no data, or when the cost outweighs the benefit.
- Services: Transcribe (speech to text), Polly (text to speech), Translate, Comprehend (text insights and PII), Textract (documents to text and tables), Rekognition (images and video), Lex (bots), Kendra (search), Personalize (recommendations), A2I (human review), Quick (business AI assistant and BI), Kiro and Q Developer (coding).
- Lifecycle: goal, collect, explore and prepare, engineer features, train, tune, evaluate, deploy, monitor, retrain.
- SageMaker: Data Wrangler (prep), Feature Store (features), Ground Truth (labels), JumpStart (pre-trained models), Canvas (no-code), Pipelines (automation), Model Registry (versions), Model Monitor (drift), Clarify (bias and explainability), Model Cards (documentation).
- Overfitting: great in training, poor on test — add data, regularize, stop early. Underfitting: poor everywhere — use a more complex model.
- Precision: "when it says yes, it's right." Recall: "it finds all the yeses." For imbalanced data, use F1 rather than accuracy.

---

# Session 2 — Domain 2: Fundamentals of Generative AI (24%)

## 2.1 Core concepts

| Concept | What it is | Why the exam cares |
| --- | --- | --- |
| **Token** | A chunk of text, roughly three-quarters of an English word. Models read and write in tokens. | You pay per input and output token, and the context window is measured in tokens. |
| **Context window** | The maximum number of tokens a model can handle at once, counting both the prompt and the response | Long documents may not fit, which is a big reason RAG exists |
| **Chunking** | Splitting documents into smaller pieces before embedding them | Chunks that are too large bring in noise; too small and they lose meaning. Overlapping chunks help. |
| **Embedding** | A vector of numbers that captures the meaning of a piece of text or an image | Things with similar meaning end up close together, which is what makes semantic search work |
| **Vector database** | A store built to find the nearest embeddings quickly | On AWS: OpenSearch Serverless, Aurora or RDS PostgreSQL with pgvector, S3 Vectors, Neptune Analytics, MemoryDB, DocumentDB |
| **Transformer** | The neural network architecture behind modern LLMs. Its **self-attention** mechanism lets every token consider every other token. | It's why LLMs handle context so well |
| **Foundation model** | A large model pre-trained on broad data and adapted through prompting, RAG or fine-tuning | — |
| **Multimodal model** | A model that takes in or produces more than one kind of data — text, images, audio | "Describe this photo" or "answer questions about this chart" |
| **Diffusion model** | A model that generates images by starting from pure noise and removing it step by step | Image generation (Stable Diffusion, Amazon Nova Canvas) |
| **Prompt engineering** | Crafting the input to get better output | Covered on Day 2 |
| **Context engineering** | Managing *everything* that goes into the context window — system prompt, retrieved documents, tool results, memory, chat history — so the model sees what helps and nothing that doesn't | New in v1.2. Cleaner context means fewer hallucinations and lower token costs. |

**Inference parameters** are settings you control on each request:

| Parameter | What it does |
| --- | --- |
| **Temperature** | Low values (0–0.3) make responses focused and repeatable; high values (0.8+) make them more varied and creative |
| **Top P** (nucleus sampling) | The model only samples from the most likely tokens whose combined probability reaches P. A lower value means more focused output. |
| **Top K** | The model only samples from the K most likely tokens |
| **Maximum tokens** | Caps the response length, which also controls cost and latency |
| **Stop sequences** | Strings that tell the model to stop generating |

**How the exam tests it.** "Responses are too unpredictable for a compliance FAQ" → lower the temperature. "Responses are getting cut off" → raise the maximum tokens. "Costs are too high" → shorter prompts, a smaller model, a lower maximum-token limit, batch inference, or prompt caching.

**Trap.** Temperature doesn't make the model more knowledgeable. If it's hallucinating about your company's data, the fix is **RAG**, not a lower temperature.

## 2.2 What generative AI is good for

Generative AI fits well for summarization, chatbots and support assistants, translation, code generation, drafting content like marketing copy or emails, creating images, video and audio, semantic search, answering questions over documents, explaining recommendations, pulling structured data out of free text, and customer service agents that can take actions.

**Trap.** If the task is precise numeric prediction from tabular data — a demand forecast or a credit score — that's a job for traditional ML, not an LLM.

## 2.3 The foundation model lifecycle

1. **Select the data** — large, broad and cleaned
2. **Select a model** (or, very rarely, pre-train your own)
3. **Pre-train** using self-supervised next-token prediction
4. **Fine-tune and align** — instruction tuning, RLHF
5. **Evaluate** — benchmarks, human review, task-specific metrics
6. **Deploy**
7. **Collect feedback** and improve

For nearly every company, the real-world version is: choose an existing foundation model, adapt it, evaluate it, deploy it, and gather feedback. Pre-training from scratch is almost never the right answer.

## 2.4 Agentic AI concepts (a bigger focus in v1.2)

| Concept | What it means |
| --- | --- |
| **Agent** | A foundation model running in a loop: it reasons, picks a tool, acts, looks at the result, and repeats until the goal is reached |
| **Tool use (function calling)** | The model produces a structured request to call an API, run a query or execute code. Your application runs it and hands the result back. |
| **Memory** | **Short-term** memory covers the current session and conversation. **Long-term** memory carries facts across sessions, like user preferences or past outcomes. |
| **Orchestration / workflow** | The logic that sequences the steps — either a fixed workflow (predictable) or model-driven planning (flexible) |
| **Multi-agent system** | Several specialized agents working together, often with a **supervisor** that routes work to the right specialist (say, a billing agent and a technical agent) |
| **Model Context Protocol (MCP)** | An open standard for connecting agents to external tools and data. An MCP server exposes tools, and any agent acting as an MCP client can discover and use them. You build the integration once and every agent can use it. |
| **Agent-to-agent communication** | Agents handing tasks and results to each other (the A2A protocol is one example) |
| **Human in the loop** | A person approves high-risk actions such as refunds, deletions or payments |

**How the exam tests it.** "Connect an agent to many internal systems through one standard interface" → MCP. "One agent routes requests to specialist agents" → a multi-agent system with a supervisor. "Remember a user's preferences across sessions" → long-term memory.

**Trap.** Agents and RAG aren't the same thing. RAG *retrieves information* so the model can answer; an agent *takes actions*, and it may use RAG as one of its tools.

## 2.5 Strengths and limits of generative AI

On the plus side, generative AI is adaptable (one model, many tasks), responsive, simple to interact with through natural language, quick to bring to market, accessible to teams without deep ML skills, and capable of personalization at scale.

The limitations are just as important:

| Limitation | What it means | How to mitigate it |
| --- | --- | --- |
| **Hallucination** | Fluent, confident output that's simply wrong | Ground answers with RAG, use the Guardrails contextual grounding check, add human review, show citations |
| **Nondeterminism** | The same prompt can produce different answers | Lower the temperature; evaluate across many samples |
| **Poor interpretability** | It's hard to explain why the model said what it said | Use simpler models where explanations are required; document with Model Cards |
| **Stale or inaccurate knowledge** | Training data has a cutoff date | Bring in current data with RAG |
| **Bias and toxicity** | Picked up from the training data | Guardrails, evaluation, more diverse data |
| **IP and privacy concerns** | Output can resemble copyrighted or private material | Data governance, filters, models that come with indemnification |
| **Cost and latency** | Large models are slower and more expensive | Smaller models, distillation, caching, batch processing |

## 2.6 Choosing a generative AI model

When selecting a model, weigh its **modality** (text, image, multimodal, embeddings), how well it **performs on your actual task**, its **capabilities** (languages, context window size, tool use), practical **constraints** like latency and cost per token, **compliance** needs such as data residency and licensing, whether it supports **customization**, and whether it supports **prompt caching**, which can significantly cut the cost of long, repeated prompts.

To measure the **business value** of a generative AI product, look at conversion rate, **average revenue per user (ARPU)**, **customer lifetime value (CLV)**, cross-domain performance, efficiency gains like time saved or tickets deflected, accuracy, and customer satisfaction (CSAT).

**How the exam tests it.** "How should the company measure the business value of its shopping assistant?" → conversion rate, ARPU, CLV — not ROUGE or F1.

**Trap.** ROUGE, BLEU and F1 measure the *model*; conversion rate and CLV measure the *business*. Read the question carefully to see which one it's asking about.

## 2.7 AWS infrastructure for generative AI

| Service | What it is | Choose it when… |
| --- | --- | --- |
| **Amazon Bedrock** | Fully managed, serverless access to many foundation models (Anthropic Claude, Meta Llama, Amazon Nova and Titan, Mistral, Cohere, AI21, Stability AI and more) through one API | You want to build generative AI apps quickly without managing infrastructure. Your data isn't used to train the base models. |
| **Amazon SageMaker JumpStart** | A hub of pre-trained and open models that you deploy and fine-tune on SageMaker, in your own account | You need full control over the model, the instance type or the training process |
| **PartyRock** | A free, no-code playground (built on Bedrock) for building small generative AI apps | Learning and quick experiments |
| **Amazon Quick** | An AI assistant for business users, working over company data with BI, research and automation | Employees want answers from company data without anyone building an app |
| **Kiro / Amazon Q Developer** | AI-assisted software development | Developers |
| **Amazon Bedrock AgentCore** | Managed services for deploying and running agents securely at scale (covered on Day 2) | Production-grade agents |

AWS's pitch for managed generative AI comes down to accessibility, a lower barrier to entry, efficiency, cost-effectiveness, speed to market, and built-in security, compliance and privacy (encryption, IAM, VPC endpoints, data staying in your chosen Region).

**Cost trade-offs:**

| Option | When it makes sense |
| --- | --- |
| **On-demand** (per token) | Pay as you go — good for variable or low traffic |
| **Batch inference** | Roughly 50% cheaper than on-demand for large offline jobs |
| **Provisioned Throughput** | You reserve model units for a set term to guarantee throughput for steady, heavy traffic. Many fine-tuned models are served this way. |
| **Prompt caching** | Reuses a long prompt prefix that repeats across requests, cutting both cost and latency |
| **Model choice** | Smaller models are cheaper and faster — only reach for a large one when the task truly needs it |
| **Cross-Region inference** | Spreads requests across Regions for more throughput and availability |

You'll also see trade-offs around responsiveness, availability, redundancy, performance and Regional coverage — not every model is available in every Region.

**How the exam tests it.** "Steady, predictable, high volume, and throughput must be guaranteed" → Provisioned Throughput. "Unpredictable and low volume" → on-demand. "Process a million documents overnight at the lowest cost" → batch inference.

**Trap.** Provisioned Throughput is not the cheap option for light traffic — you pay for it whether you use it or not.

---

## Session 2 check — 5 questions

1. A legal team wants its contract summarizer to produce summaries in the same style every time, with no creative flourishes. Which change helps most?
   A. Increase temperature B. Decrease temperature C. Increase Top K D. Remove stop sequences
2. A support chatbot confidently gives wrong answers about the company's current return policy. What's the best fix?
   A. Increase max tokens B. Pre-train a new model C. Use RAG to ground answers in the current policy documents D. Increase temperature
3. A company wants one agent to use 20 internal tools, and later wants other agents to use the same tools through one standard interface. What should it use?
   A. Model Context Protocol (MCP) servers B. Amazon Lex intents C. A larger context window D. SageMaker Pipelines
4. A startup has a steady, heavy flow of requests and needs guaranteed throughput for its Bedrock model. Which pricing option fits?
   A. On-demand B. Batch inference C. Provisioned Throughput D. PartyRock
5. Which metrics best capture the business value of a generative AI shopping assistant? (Choose TWO.)
   A. Conversion rate B. ROUGE score C. Average revenue per user D. Perplexity E. BLEU score

<details><summary>Answers</summary>

1. **B.** A lower temperature makes the output more consistent and less random. Raising temperature or Top K would do the opposite.
2. **C.** RAG feeds the model the current policy so it answers from real facts. Pre-training is extremely expensive and would still go out of date; changing length or temperature adds no knowledge.
3. **A.** MCP is the open standard for connecting agents to tools and data, so any agent can reuse the same integrations. Lex is for intent-based chatbots.
4. **C.** Provisioned Throughput reserves capacity for steady, heavy load. On-demand makes no throughput guarantee, and batch is meant for offline jobs.
5. **A and C.** Both are business metrics. ROUGE, BLEU and perplexity measure the quality of generated text, not business value.
</details>

## Session 2 cheat sheet

- Tokens are both the billing unit and the unit of the context window. The RAG prep flow is: chunk, embed, store the vectors, search by meaning.
- Transformers with self-attention power LLMs. Diffusion models generate images from noise. Multimodal models handle several data types.
- Low temperature gives consistent output; high temperature gives creative output. Maximum tokens controls length and cost. Top P and Top K control how widely the model samples.
- Hallucinations about company data are fixed with RAG — not with temperature changes and not with pre-training.
- Context engineering means putting the right material (instructions, documents, tool results, memory) in the context window and keeping the noise out.
- An agent loops through reasoning, tool use and observation. MCP is the standard way to connect agents to tools and data. A supervisor plus specialists is a multi-agent system. Short-term memory lasts a session; long-term memory spans sessions.
- Limitations: hallucination, nondeterminism, poor interpretability, stale knowledge, bias, IP and privacy risk, cost.
- Choose a model by modality, task performance, context length, latency, cost, compliance and prompt caching support.
- Business value: conversion rate, ARPU, CLV, efficiency, CSAT. Model quality: ROUGE, BLEU, F1.
- Bedrock is managed foundation models through one serverless API. JumpStart is models on SageMaker in your account, for control. PartyRock is a playground. Quick is the business assistant. Kiro and Q Developer are for coding.
- Pricing: on-demand for variable traffic, batch for offline jobs at about half the price, Provisioned Throughput for steady guaranteed capacity (and many custom models), prompt caching for long repeated prompts.
</content>
</invoke>
