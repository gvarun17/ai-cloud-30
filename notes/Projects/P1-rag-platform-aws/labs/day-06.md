# Day 06 — P1 CloudWatch dashboard and alarms

> [Day 06 plan](../../../daily-plan/day-06.md) · [Project](../README.md)

### Lab steps

1. In Terraform (`infra/modules/observability`):
   - `aws_sns_topic` + an email subscription for alerts.
   - `aws_cloudwatch_metric_alarm` on the ALB:
     - `HTTPCode_Target_5XX_Count` > 5 in 5 minutes.
     - `TargetResponseTime` p95 > 1 second for 3 periods.
     - `UnHealthyHostCount` > 0 for 2 periods.
   - An alarm on the ECS service: `CPUUtilization` > 80% for 10 minutes.
   - `aws_cloudwatch_dashboard` with: request count, p50/p95/p99 latency, 5XX count, ECS CPU and memory, RDS CPU and connections.
2. Apply. Make a 5XX on purpose (add a `/boom` route that raises an error), call it 10 times, and check that the alarm fires and the email arrives.
3. Remove `/boom` after the test.
