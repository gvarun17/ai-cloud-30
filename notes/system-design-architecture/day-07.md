# Day 07 — Telemetry pipeline · Backpressure

> [← Day 06](day-06.md) · [Day 07 plan](../daily-plan/day-07.md) · [Day 08 →](day-08.md) · [System design index](README.md)

Study these in the 20:00 block (about 20 minutes). Explain each one aloud in 1 minute.

## 1. Telemetry pipeline

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d07-1-telemetry-pipeline.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d07-1-telemetry-pipeline.html)

**The problem.** Every service sends metrics, logs and traces straight to a vendor with its own agent. Changing vendors means changing every service, costs grow without control, and debug logs flood the bill.

**How it works**
1. **Instrument once** with OpenTelemetry (OTel) SDKs: the app emits metrics, logs and traces in a standard format (OTLP).
2. Send to an **OTel Collector**: as an agent (a DaemonSet or sidecar) near the app and/or as a central gateway.
3. The collector runs a **pipeline**: receivers → processors → exporters.
   - Processors: **batch**, add resource attributes (service, env, cluster), **filter** (drop health-check logs), redact PII, and **sample** traces (keep 100% of errors and slow traces, 5–10% of normal ones = tail sampling).
4. **Exporters** send each signal to its backend: metrics to Prometheus/CloudWatch, logs to OpenSearch/Loki/CloudWatch Logs, traces to X-Ray/Tempo/Jaeger/Datadog.

**Worked example.** 200 services, 50,000 requests/s, each producing one trace with 20 spans.
- 100% of traces = 1M spans/s — very expensive to store.
- Tail sampling: keep all error traces (1%) and all traces over 1 s (2%), plus 5% of the rest ≈ 8% of traces → about 12× cheaper, and you still have every trace that matters for debugging.

**On AWS / Azure**
- AWS Distro for OpenTelemetry (ADOT) collector on EKS/ECS; CloudWatch, X-Ray, Amazon Managed Prometheus/Grafana.
- Azure Monitor OpenTelemetry Distro → Application Insights / Log Analytics.

**Trade-offs and common mistakes**
- A central collector is a critical component: run it highly available and watch its queue.
- Head sampling (decide at the start) is cheap but drops errors; tail sampling needs the whole trace in one collector (route by trace ID).
- Mistake: high-cardinality metric labels (user ID, request ID) → a metrics cost explosion. Put those in logs/traces, not metric labels.

**Interview Q&A**
- *Q: Our observability bill doubled. What do you do?* A: Find the biggest sources by service and signal; drop or downsample debug logs; reduce metric cardinality; use tail sampling for traces; set retention per tier.
- *Q: Why OpenTelemetry?* A: One vendor-neutral standard for all three signals; you can change or mix backends in the collector without touching app code.

## 2. Backpressure

**Interactive:** [open the interactive 3D view](https://gvarun17.github.io/aws-aif-study/viz/design/d07-2-backpressure.html) · [mirror](https://raw.githack.com/gvarun17/aws-aif-study/main/viz/design/d07-2-backpressure.html)

**The problem.** A producer sends 1,000 messages/s, and the consumer can handle only 600/s because a dependency is slow. Without control, the queue or memory grows until something crashes, latency climbs for everyone, and recovery takes hours.

**How it works**
1. **Bound everything:** queues, thread pools and buffers have a maximum size.
2. When a bound is reached, **push back** instead of accepting more:
   - Return **429 / 503 with Retry-After** to callers.
   - **Block** the producer (bounded channels), so it slows down.
   - **Shed load:** drop low-priority work (Day 19).
3. Callers react: slow down, retry later with backoff, or degrade.
4. TCP does this at the network level (flow control windows); reactive streams and gRPC flow control do it in apps.

**Worked example.** A worker pool has 50 slots and a queue of 500.
- The DB slows: each job now takes 1 s, so throughput is 50/s while 200/s arrive.
- Unbounded: after 10 minutes, 90,000 jobs are waiting; a new job waits 30 minutes; memory runs out and the worker crashes.
- Bounded: the queue fills in about 3 s; new submissions get 429; the API tells clients to retry in 30 s; latency for accepted jobs stays about 10 s; nothing crashes; when the DB recovers, the system drains.

**On AWS / Azure**
- SQS absorbs spikes (the queue is the buffer); scale consumers on queue depth (`ApproximateNumberOfMessagesVisible` / age of oldest message).
- API Gateway throttling, ALB + app 429s, Lambda reserved concurrency (a hard cap).
- Kinesis/Kafka: consumers read at their own pace; monitor consumer lag.

**Trade-offs and common mistakes**
- Rejecting work feels bad but protects everyone else; unbounded queues just delay the failure.
- Mistake: retries without backoff turn back-pressure into a retry storm (Day 9).
- Mistake: a large queue hides problems — alert on queue age, not only on queue length.

**Interview Q&A**
- *Q: What happens when a consumer is slower than the producer?* A: The queue grows. I bound it, alert on lag/age, autoscale consumers if the dependency can take more, and otherwise push back with 429s so that the system stays stable.
- *Q: Where do you see backpressure in Kubernetes?* A: Readiness probes removing overloaded pods, resource limits, and the kube-apiserver's API priority and fairness, which rejects or queues requests by priority level.
