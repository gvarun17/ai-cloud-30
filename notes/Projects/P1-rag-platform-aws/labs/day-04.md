# Day 04 — P1 on ECS Fargate behind an ALB

> [Day 04 plan](../../../daily-plan/day-04.md) · [Project](../README.md)

### Lab steps

1. Set `enable_nat_gateway = true` in `envs/dev` (tasks in private subnets need it to pull from ECR). Alternative with no NAT: interface endpoints for ECR API, ECR DKR and CloudWatch Logs, plus the S3 gateway endpoint.
2. Create `infra/modules/ecs-service`:
   - `aws_ecs_cluster` with Container Insights on.
   - `aws_cloudwatch_log_group` with 14-day retention.
   - Task execution role (pull from ECR, write logs) and task role (app permissions; empty for now).
   - `aws_ecs_task_definition`: Fargate, 0.25 vCPU, 0.5 GB, port 8000, `awslogs` driver.
   - `aws_lb` (ALB) in the public subnets, a target group (type `ip`, health check `/healthz`), and an HTTP listener.
   - Security groups: ALB allows 80 from the internet. Tasks allow 8000 only from the ALB security group.
   - `aws_ecs_service`: desired count 1, private subnets, no public IP.
3. Push the image:
   ```bash
   aws ecr get-login-password | docker login --username AWS --password-stdin <acct>.dkr.ecr.<region>.amazonaws.com
   docker tag rag-platform:dev <repo-url>:v0.1.0 && docker push <repo-url>:v0.1.0
   ```
4. Apply. Then `curl http://<alb-dns>/healthz`.
5. Update the RDS security group so that it allows 5432 only from the task security group.
