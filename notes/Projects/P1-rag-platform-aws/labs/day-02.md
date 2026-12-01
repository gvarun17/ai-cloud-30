# Day 02 — P1: ECR and RDS Postgres with pgvector

> [Day 02 plan](../../../daily-plan/day-02.md) · [Project](../README.md)

### Lab steps

1. Create `infra/modules/ecr` with an `aws_ecr_repository`:
   - `image_scanning_configuration { scan_on_push = true }`
   - `image_tag_mutability = "IMMUTABLE"`
   - A lifecycle policy that keeps the last 10 images.
2. Create `infra/modules/rds`:
   - `aws_db_subnet_group` on the private subnets.
   - `aws_security_group` that allows port 5432 only from the app security group (add it on Day 4; for now, from the VPC CIDR).
   - `aws_db_instance`: engine `postgres` (16 or later), class `db.t4g.micro`, 20 GB gp3, `storage_encrypted = true`, `publicly_accessible = false`, `manage_master_user_password = true` (the password goes to Secrets Manager).
3. Call both modules from `infra/envs/dev/main.tf`. Apply.
4. Enable pgvector. Connect from a short-lived bastion or a CloudShell VPC environment, then run:
   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   SELECT extversion FROM pg_extension WHERE extname = 'vector';
   ```
5. Cost note: `db.t4g.micro` is small. Stop the instance on days you do not use it (it starts again by itself after 7 days).
