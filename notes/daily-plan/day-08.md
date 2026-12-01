# Day 08 — Mon 7 Dec — How LLMs work · AIF-C01 review: official practice exam · P1 Bedrock + cost logging

> Week 2: LLMs + RAG · AIF-C01 exam in 3 days

## Time blocks
| Time | Block |
| --- | --- |
| 07:00–09:30 | Certification: AIF-C01 official practice exam (or Exam B retake) + review |
| 10:00–12:30 | Interview prep: how LLMs work |
| 13:30–16:00 | Project: P1 Bedrock call with token and cost logging |
| 16:30–17:30 | DSA practice + questions aloud |
| 20:00–20:30 | Study weak domains |

---

## Today's topics

| Track | Topic | Notes |
| --- | --- | --- |
| Interview prep | how LLMs work | [open](../Interview-prep/day-08.md) |
| Certification (AIF-C01) | Review: official practice exam (or Exam B retake) | [open](../Certifications/AIF-C01/README.md#after-the-sprint-plan-days-610) |
| System design and architecture | Latency numbers to know · Throughput, latency and Little's law | [open](../system-design-architecture/day-08.md) |
| DSA | Binary search | [open](../DSA/day-08.md) |
| Project | P1 Bedrock call with token and cost logging | [open](../Projects/P1-rag-platform-aws/labs/day-08.md) |

**Interactive 3D views:** [Latency numbers to know](https://gvarun17.github.io/ai-cloud-30/viz/design/d08-1-latency-numbers-to-know.html) · [Throughput, latency and Little's law](https://gvarun17.github.io/ai-cloud-30/viz/design/d08-2-throughput-latency-and-little-s-law.html) · [DSA](https://gvarun17.github.io/ai-cloud-30/viz/dsa/d08-binary-search.html)

## Tasks
- [ ] Design concepts: Latency numbers to know; Throughput, latency and Little's law (explain each aloud in 1 minute)
- [ ] DSA (Binary search): Binary Search, Search in Rotated Sorted Array, Koko Eating Bananas
- [ ] Study tokenization, self-attention, decoding, training stages, KV cache
- [ ] Answer the 6 interview questions aloud (do the cost estimate on paper)
- [ ] Mini-lab: count tokens for text, code and JSON
- [ ] AIF-C01: official Skill Builder practice exam, or retake Exam B; score ≥ 90%
- [ ] AIF-C01: read the AWS docs for your weakest domain
- [ ] P1: enable model access in Bedrock
- [ ] P1: `llm.py` with the Converse API, token usage and cost logging
- [ ] P1: least-privilege Bedrock permission on the task role
- [ ] P1: token and cost metrics on the dashboard

## Resources
- Bedrock Converse API: https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html
- "Attention Is All You Need": https://arxiv.org/abs/1706.03762
- CloudWatch Embedded Metric Format: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Embedded_Metric_Format.html
