# Day 28 — tear down unused AWS resources

> [Day 28 plan](../../../daily-plan/day-28.md) · [Project](../../README.md)

### Steps

1. Destroy anything you do not need for demos: EKS cluster, NAT gateway (switch P1 back to `enable_nat_gateway = false` if you can), test Knowledge Bases and vector stores, old ECR images, extra log groups.
2. Keep P1 live at a low cost, or keep the IaC ready to recreate it in 15 minutes for interviews.
3. Azure: delete the online endpoint and stop the compute instance; keep the workspace (low cost) or delete the resource group.
4. Check Cost Explorer and the Azure cost view. Write the final monthly cost in each README.
