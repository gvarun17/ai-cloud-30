# Day 02 — AIF-C01 Domain 1: Fundamentals of AI and ML (20%)

> [← Day 01](day-01.md) · [Day 02 plan](../../daily-plan/day-02.md) · [Day 03 →](day-03.md) · [AIF-C01 index](README.md)

### What to know

**The ML lifecycle**
1. Define the business problem and the success metric.
2. Collect data.
3. Prepare data: clean, label, split, feature engineering.
4. Train the model.
5. Evaluate it on the test set.
6. Deploy it (endpoint or batch).
7. Monitor it: data drift, model quality, bias. Retrain when quality drops.

**AWS services along the lifecycle**
- Data labeling: SageMaker Ground Truth.
- Data preparation: SageMaker Data Wrangler, AWS Glue.
- Feature store: SageMaker Feature Store.
- Training: SageMaker training jobs; SageMaker Canvas (no-code); SageMaker JumpStart (pre-trained models).
- Deployment: SageMaker endpoints (real-time, serverless, asynchronous, batch transform).
- Monitoring: SageMaker Model Monitor. Bias and explainability: SageMaker Clarify.
- Pipelines: SageMaker Pipelines. Registry: SageMaker Model Registry.

**Classification metrics**
- Confusion matrix: TP, FP, TN, FN.
- Accuracy = (TP + TN) / all. It is misleading when classes are imbalanced.
- Precision = TP / (TP + FP). "Of the positives I predicted, how many were right?" It matters when false positives are costly (spam filter that hides real email).
- Recall = TP / (TP + FN). "Of the real positives, how many did I find?" It matters when false negatives are costly (fraud, disease).
- F1 = the harmonic mean of precision and recall.
- AUC-ROC measures how well the model separates the classes at all thresholds.

**Regression metrics**
- MAE (mean absolute error), RMSE (root mean squared error, which punishes large errors), R² (variance explained).

**Business metrics**
- Cost per prediction, ROI, customer satisfaction, time saved.

### Deep dive: the ML lifecycle on AWS, step by step

Domain 1 questions often describe **one stage** of an ML project and ask which service or concept fits. Learn the lifecycle as a story.

**1. Business problem and success metric.** "Reduce churn by 10%" becomes "predict which customers will cancel in the next 30 days" — a binary classification. Decide the metric now: if missing a churner is costly, **recall** matters most.

**2. Data collection and preparation.** Data comes from S3, databases and logs. **AWS Glue** or **SageMaker Data Wrangler** clean and transform it. If labels are missing, **SageMaker Ground Truth** lets humans (your team or a workforce) label data, and can use active learning to label the easy items automatically. Features that several models reuse go into **SageMaker Feature Store** (online for low-latency inference, offline for training).

**3. Training and tuning.** A **training job** runs your algorithm on managed instances; **automatic model tuning** (hyperparameter optimization) tries many settings. **SageMaker Canvas** gives business users no-code models; **JumpStart** gives pre-trained models to start from.

**4. Evaluation.** Use the held-out test set. For classification: the confusion matrix, precision, recall, F1, AUC. For regression: MAE, RMSE, R². **SageMaker Clarify** checks bias before and after training and explains which features drove predictions.

**5. Deployment.** Real-time endpoints (low latency), serverless inference (spiky, can tolerate cold starts), asynchronous inference (large payloads, minutes), batch transform (whole datasets). **Model Registry** stores versions and approval status; **SageMaker Pipelines** automates the steps (MLOps).

**6. Monitoring.** **Model Monitor** detects data drift and quality drops in production; when drift appears, retrain with new data.

**Worked metric example.** 1,000 customers; 100 really churn. The model flags 120; 80 of them really churn. Precision = 80/120 = 67%. Recall = 80/100 = 80%. Accuracy can look high (e.g. 94%) even for a weak model when classes are imbalanced — the exam likes this trap.

### Self-check

1. A fraud model must catch as many frauds as possible. Which metric matters most?
2. 99% of transactions are not fraud. A model always predicts "not fraud." What is its accuracy, and why is it useless?
3. Which SageMaker feature detects bias in data and models?
4. Which service gives humans a way to label training data?
5. Which deployment option fits large inputs that take minutes to process?

<details><summary>Answers</summary>

1. Recall. 2. 99%; it never finds fraud (recall = 0). 3. SageMaker Clarify. 4. SageMaker Ground Truth. 5. Asynchronous inference.
</details>
