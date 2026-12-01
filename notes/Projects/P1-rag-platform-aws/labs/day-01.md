# Day 01 — P1 setup

> [Day 01 plan](../../../daily-plan/day-01.md) · [Project](../README.md)

Code is in [`notes/Projects/P1-rag-platform-aws`](..).

### Lab steps

1. Install Terraform 1.10 or later and the AWS CLI. Run `aws sts get-caller-identity` to check your credentials.
2. Create the public GitHub repo `rag-platform-aws`. Copy the `notes/Projects/P1-rag-platform-aws` folder into it.
3. Bootstrap (local state, one time):
   ```bash
   cd infra/bootstrap
   terraform init
   terraform apply -var="state_bucket_name=<unique>-tf-state" -var="alert_email=<you@example.com>"
   ```
4. Confirm the budget alert email from AWS.
5. Put the bucket name in `infra/envs/dev/main.tf`.
6. Create the VPC:
   ```bash
   cd ../envs/dev
   terraform fmt -recursive && terraform validate
   terraform init && terraform plan && terraform apply
   ```
7. In the console, check: 2 public subnets, 2 private subnets, 1 IGW, the S3 gateway endpoint, and no NAT gateway.
