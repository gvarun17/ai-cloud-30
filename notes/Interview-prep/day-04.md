# Day 04 — Terraform and Docker

> [← Day 03](day-03.md) · [Day 04 plan](../daily-plan/day-04.md) · [Day 05 →](day-05.md) · [Interview prep index](README.md)

### What to know

**Terraform core**
- `init` downloads providers and modules and sets up the backend. `plan` shows the diff. `apply` makes the change. `destroy` removes everything.
- **State** maps the resources in code to real resource IDs. It can hold secrets, so encrypt it and limit access.
- **Remote backend:** S3 with versioning and encryption. Locking stops two applies from running at the same time (S3 native lockfile in Terraform 1.10+, or DynamoDB in older setups).
- **Modules:** reusable folders with inputs (`variables.tf`) and outputs (`outputs.tf`). Pin module and provider versions.
- **Drift:** real infrastructure changed outside Terraform. `terraform plan -refresh-only` shows it. Fix by importing, reverting or updating the code.
- **Import:** `import` blocks (Terraform 1.5+) bring existing resources into state.
- **`moved` blocks:** rename resources without destroy/create.
- **Lifecycle:** `prevent_destroy`, `create_before_destroy`, `ignore_changes`.
- **`count` vs `for_each`:** `for_each` with a map keeps stable keys. `count` shifts indexes when you remove an item in the middle, which can destroy the wrong resource.
- **Workspaces vs folders per environment:** separate folders (or separate state keys) are clearer for prod/dev with different settings.
- **Secrets:** do not put them in `.tf` or `.tfvars` in git. Use Secrets Manager / SSM, and `sensitive = true` on outputs.

**Terraform in CI/CD**
- On a pull request: `fmt -check`, `validate`, `tflint`, `checkov`/`tfsec`, `plan`, and post the plan as a comment.
- On merge: `apply` the saved plan, with OIDC credentials and a manual approval for prod.

**Docker core**
- An **image** is read-only layers. A **container** is a running image with a writable layer.
- Each `RUN`, `COPY` and `ADD` makes a layer. Order the Dockerfile from least to most often changed, so that the cache works (dependencies before source code).
- **Multi-stage builds:** build tools stay in the build stage; the final image has only runtime files.
- **Small, safe images:** slim or distroless base, non-root user, no secrets in layers, pinned versions, `.dockerignore`, image scanning (Trivy, ECR scan).
- `CMD` vs `ENTRYPOINT`: `ENTRYPOINT` is the fixed command, `CMD` gives default arguments.
- Networking: bridge (default), host, none. Volumes keep data after the container stops.

### Deep dive: what really happens in `terraform plan` and `docker build`

**Terraform.** `terraform plan` does three things. (1) **Refresh:** it asks the cloud APIs for the current state of every resource in the state file. (2) **Diff:** it compares three things — your code (desired), the state file (what Terraform thinks exists), and the refreshed real state. (3) **Plan:** it shows creates (+), updates in place (~), and **replacements (-/+)**. Replacements happen when you change an attribute the API cannot update (for example an RDS `identifier`, a subnet's CIDR) — always read them carefully; `prevent_destroy` and `create_before_destroy` protect critical resources.

State is the reason for **remote backends and locking**: if two people apply with different local state files, Terraform can create duplicates or delete things it thinks are gone. With an S3 backend, the state is shared, versioned (you can recover an older state) and locked during apply. Split state by **environment and layer** (network, data, apps): a small state is faster to plan and limits the blast radius of mistakes.

**Drift workflow.** Someone changed a security group in the console. `terraform plan` shows Terraform wants to change it back. Decide: is the console change right? Then put it in code (and `import` new resources). Is it wrong? Then apply to revert it. Prevent repeats with read-only console access in prod and SCPs.

**Docker.** `docker build` reads the Dockerfile step by step. Each instruction creates a **layer**; if the instruction and its inputs did not change, Docker reuses the cached layer. That is why you `COPY requirements.txt` and `pip install` **before** `COPY . .`: changing app code does not reinstall dependencies. **Multi-stage builds** compile or install in a big "build" image, then copy only the results into a small "runtime" image — a Python image can drop from ~1 GB to ~150 MB.

**Worked example.** A team's image is 1.4 GB and builds take 12 minutes on every commit. Fixes: a `.dockerignore` (exclude `.git`, tests, data); dependency files copied first (cache hits → 1-minute builds); a slim or distroless base; multi-stage to drop compilers; a non-root `USER`. Result: 180 MB, 90-second builds, fewer CVEs in the scan.

### Questions to answer aloud

1. Two engineers run `terraform apply` at the same time. What protects you?
2. Someone changed a security group in the console. How do you find and fix the drift?
3. `count` vs `for_each`: give a case where `count` deletes the wrong resource.
4. How do you rename a resource in Terraform without destroying it?
5. How do you make a 1.2 GB Python image smaller?
6. Why should a container not run as root?

### Mini-lab (30 minutes)

1. Change a tag on your VPC in the console.
2. Run `terraform plan -refresh-only` and read the drift.
3. Run `terraform apply` to put the tag back.
