# Day 08 — P1 Bedrock call with token and cost logging

> [Day 08 plan](../../../daily-plan/day-08.md) · [Project](../README.md)

### Lab steps

1. In the Bedrock console, open **Model access** and enable one text model and one embedding model (for example an Amazon Titan / Nova model and Titan Text Embeddings V2) in your region.
2. Add `boto3` to `requirements.txt`. Create `app/llm.py`:
   ```python
   import boto3, json, time, logging, os

   log = logging.getLogger("llm")
   brt = boto3.client("bedrock-runtime", region_name=os.getenv("AWS_REGION", "ap-south-1"))
   MODEL_ID = os.getenv("MODEL_ID")
   PRICE_IN = float(os.getenv("PRICE_IN_PER_1M", "0"))   # USD per 1M input tokens
   PRICE_OUT = float(os.getenv("PRICE_OUT_PER_1M", "0"))

   def chat(system: str, user: str, max_tokens: int = 512, temperature: float = 0.2) -> dict:
       t0 = time.perf_counter()
       resp = brt.converse(
           modelId=MODEL_ID,
           system=[{"text": system}],
           messages=[{"role": "user", "content": [{"text": user}]}],
           inferenceConfig={"maxTokens": max_tokens, "temperature": temperature},
       )
       usage = resp["usage"]
       cost = usage["inputTokens"] / 1e6 * PRICE_IN + usage["outputTokens"] / 1e6 * PRICE_OUT
       out = {
           "text": resp["output"]["message"]["content"][0]["text"],
           "input_tokens": usage["inputTokens"],
           "output_tokens": usage["outputTokens"],
           "latency_ms": round((time.perf_counter() - t0) * 1000),
           "cost_usd": round(cost, 6),
       }
       log.info(json.dumps({k: v for k, v in out.items() if k != "text"}))
       return out
   ```
3. Add a `POST /chat` route that calls `chat()` and returns the text plus the usage fields.
4. Give the ECS **task role** `bedrock:InvokeModel` and `bedrock:Converse` on that model ARN only.
5. Publish the token counts as CloudWatch metrics. Use the Embedded Metric Format (EMF) in the log line, or `put_metric_data`. Add a "tokens and cost per hour" widget to the dashboard.
6. Deploy through the pipeline and test with `curl`.
