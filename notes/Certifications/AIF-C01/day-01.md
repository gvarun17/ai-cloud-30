# Day 01 — book exams + AI and ML basics

> [Day 01 plan](../../daily-plan/day-01.md) · [Day 02 →](day-02.md) · [AIF-C01 index](README.md)

### Book the exams

- **AIF-C01:** AWS Certification account → Schedule exam → Pearson VUE → Thu 10 Dec, morning slot.
- **AIP-C01:** same flow → Tue 29 Dec, morning slot.
- **AI-300:** Microsoft Learn → AI-300 exam page → Schedule with Pearson VUE → Thu 17 Dec, morning slot.

### AIF-C01 exam facts

- 65 questions (50 scored, 15 unscored). 90 minutes. Pass mark 700 out of 1,000.
- Domains: Fundamentals of AI and ML (20%), Fundamentals of GenAI (24%), Applications of Foundation Models (28%), Responsible AI (14%), Security, Compliance and Governance (14%).

### What to know — AI and ML basics

**AI, ML, deep learning, GenAI**
- AI is the broad goal: machines that do tasks that need human-like intelligence.
- ML is one way to do AI. The system learns patterns from data instead of hand-written rules.
- Deep learning is ML with neural networks of many layers. It works well on images, audio and text.
- Generative AI is deep learning that makes new content. Large foundation models make it possible.

**Types of learning**
- **Supervised:** labeled data. Classification predicts a category (spam / not spam). Regression predicts a number (house price).
- **Unsupervised:** no labels. Clustering (customer groups), dimensionality reduction, anomaly detection.
- **Reinforcement:** an agent acts, gets a reward or penalty, and learns a policy. Used in robotics, games and RLHF for LLMs.
- **Self-supervised:** the data makes its own labels (predict the next word). This is how LLMs pre-train.

**Data words**
- Structured (tables) vs unstructured (text, images, audio).
- Labeled vs unlabeled.
- Features (inputs) and label (target).
- Train / validation / test split. Train on the first, tune on the second, report on the third.

**Training vs inference**
- Training learns the model weights. It uses a lot of compute and runs as batch jobs.
- Inference uses the trained model. Real-time (low latency, one request), batch (large sets on a schedule), asynchronous (large payloads, queued).

**Fit problems**
- Overfitting: high training score, low test score. Fix: more data, regularization, simpler model, early stopping.
- Underfitting: low on both. Fix: more features, a more complex model, train longer.
- Bias = error from wrong assumptions (underfit). Variance = sensitivity to the training data (overfit).

**When NOT to use ML**
- Simple rules solve it.
- Too little or poor-quality data.
- You must explain every decision exactly, or the result must be deterministic.
- The cost is higher than the benefit.

**AWS AI services (ready to use, no ML skill needed)**

| Need | Service |
| --- | --- |
| Images and video | Rekognition |
| Text insights (sentiment, entities, PII) | Comprehend |
| Speech to text | Transcribe |
| Text to speech | Polly |
| Translation | Translate |
| Text and tables from documents | Textract |
| Chatbots | Lex |
| Enterprise search | Kendra |
| Recommendations | Personalize |
| Forecasting | Forecast |
| Foundation models by API | Bedrock |
| Build, train and deploy your own models | SageMaker |

### Deep dive: how AIF-C01 asks about AI and ML basics

AIF-C01 is not a math exam. It tests whether you can **match a business problem to the right type of AI and the right AWS service**, and whether you know the vocabulary. Most questions are short scenarios.

**Think in three questions for every scenario.**
1. *What kind of output is needed?* A category → classification. A number → regression. Groups with no labels → clustering. New text/images → generative AI. A ranked list of items → recommendation.
2. *Is there labeled data?* Yes → supervised. No → unsupervised (or self-supervised for foundation models). Learning from rewards → reinforcement learning.
3. *How much ML skill and control does the company want?* No ML team, common task → a ready-made AI service (Comprehend, Textract, Rekognition, Transcribe, Translate, Polly, Lex, Personalize, Forecast). Generative tasks → Bedrock. Custom models and full control → SageMaker.

**Worked example.** "A company wants to find unusual patterns in sensor data. There are no labels. Which approach?" → unsupervised learning, anomaly detection. "A bank wants to predict whether a loan will default, using 10 years of labeled loan data." → supervised classification. "A support team wants to extract the customer name and the order number from emails." → Comprehend (entity recognition) or an FM with a prompt — choose the **least effort** option the question asks for.

**Training vs inference shows up often.** Training = learning the weights (expensive, done once or periodically, batch). Inference = using the model to predict (every request, cost per call). Real-time inference needs a low-latency endpoint; batch inference scores large datasets on a schedule; asynchronous inference handles large payloads with a queue. If the question says "results needed overnight for millions of records", the answer is batch.

**When ML is the wrong tool.** If a fixed rule gives the right answer every time (tax rules, a fixed discount), or the result must be exactly explainable and deterministic, the exam expects "do not use ML".

### Self-check

1. A model predicts next month's sales. Which ML task is this?
2. Training accuracy 99%, test accuracy 70%. What is the problem? Two fixes?
3. You want customer groups and have no labels. Which learning type?
4. Which service extracts text and tables from scanned invoices?
5. Give one case where a rules-based system is better than ML.

<details><summary>Answers</summary>

1. Regression. 2. Overfitting; more data, regularization. 3. Unsupervised (clustering). 4. Textract. 5. A fixed tax calculation.
</details>
