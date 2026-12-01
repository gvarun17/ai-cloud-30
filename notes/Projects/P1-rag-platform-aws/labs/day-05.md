# Day 05 — P1 GitHub Actions pipeline with OIDC

> [Day 05 plan](../../../daily-plan/day-05.md) · [Project](../README.md)

### Lab steps

1. In Terraform (`infra/modules/github-oidc`):
   - `aws_iam_openid_connect_provider` for `token.actions.githubusercontent.com`.
   - An IAM role whose trust policy allows `sts:AssumeRoleWithWebIdentity` only when `token.actions.githubusercontent.com:sub` = `repo:<you>/rag-platform-aws:ref:refs/heads/main` and `aud` = `sts.amazonaws.com`.
   - Permissions: push to the ECR repo, `ecs:UpdateService`, `ecs:DescribeServices`, `ecs:RegisterTaskDefinition`, `iam:PassRole` on the two task roles.
2. Create `.github/workflows/ci.yml`:
   ```yaml
   name: ci
   on:
     pull_request:
     push:
       branches: [main]
   permissions:
     id-token: write
     contents: read
   jobs:
     test:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: actions/setup-python@v5
           with: { python-version: "3.12" }
         - run: pip install -r app/requirements.txt pytest httpx
         - run: pytest -q app/tests
     build-deploy:
       needs: test
       if: github.ref == 'refs/heads/main'
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: aws-actions/configure-aws-credentials@v4
           with:
             role-to-assume: ${{ secrets.AWS_DEPLOY_ROLE_ARN }}
             aws-region: ap-south-1
         - uses: aws-actions/amazon-ecr-login@v2
           id: ecr
         - run: docker build -t ${{ steps.ecr.outputs.registry }}/rag-platform:${{ github.sha }} .
         - uses: aquasecurity/trivy-action@master
           with:
             image-ref: ${{ steps.ecr.outputs.registry }}/rag-platform:${{ github.sha }}
             severity: CRITICAL,HIGH
             exit-code: "1"
             ignore-unfixed: true
         - run: docker push ${{ steps.ecr.outputs.registry }}/rag-platform:${{ github.sha }}
         # Then: render a new task definition with the new image and update the service
         # (aws-actions/amazon-ecs-render-task-definition + amazon-ecs-deploy-task-definition)
   ```
3. Add the role ARN as the repo secret `AWS_DEPLOY_ROLE_ARN`. Push to `main`. Check that the service rolls out the new image.
4. Write down: why no AWS access keys are stored anywhere.
