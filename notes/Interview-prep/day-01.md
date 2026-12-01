# Day 01 — IAM and VPC

> [Day 01 plan](../daily-plan/day-01.md) · [Day 02 →](day-02.md) · [Interview prep index](README.md)

### What to know

**IAM building blocks**
- **Users** are long-term identities for people. Avoid them for workloads.
- **Groups** hold users. Attach policies to groups, not to single users.
- **Roles** are identities that are assumed. They give temporary credentials through STS. Use roles for EC2, Lambda, ECS tasks, CI/CD (OIDC) and cross-account access.
- **Policies** are JSON documents with `Effect`, `Action`, `Resource` and optional `Condition`.

**Policy types (know all of these)**
- Identity-based policies attach to users, groups and roles.
- Resource-based policies attach to resources (S3 bucket policy, KMS key policy, SQS queue policy). They have a `Principal` element.
- Permission boundaries set the maximum permissions an identity can get.
- Service Control Policies (SCPs) in AWS Organizations set the maximum for a whole account. They never grant permissions.
- Session policies limit an assumed-role session.

**How AWS evaluates a request**
1. An explicit `Deny` anywhere wins.
2. Then SCPs, permission boundaries and session policies must all allow the action.
3. Then an identity-based or resource-based policy must allow it.
4. If nothing allows it, the default is an implicit deny.

**Least privilege in practice**
- Start with no permissions. Add actions from the real access pattern.
- Use IAM Access Analyzer to generate policies from CloudTrail activity.
- Use conditions: `aws:SourceIp`, `aws:PrincipalOrgID`, `aws:RequestedRegion`, `s3:prefix`.
- Use tags with ABAC (attribute-based access control) when teams grow.

**VPC building blocks**
- A **VPC** is a private network in one region with a CIDR block (for example `10.0.0.0/16`).
- A **subnet** lives in one Availability Zone. "Public" means its route table has a route to an Internet Gateway (IGW).
- A **NAT gateway** sits in a public subnet. It lets private subnets make outbound connections. It costs money every hour and per GB.
- **Route tables** decide where traffic goes. Each subnet has one route table.
- **VPC endpoints:** gateway endpoints (S3 and DynamoDB, free) and interface endpoints (PrivateLink, an ENI with a private IP, paid per hour).
- **Peering** connects two VPCs 1:1. It is not transitive.
- **Transit Gateway** is a hub that connects many VPCs and on-premises networks. Use it when you have more than a few VPCs.

**Security groups vs NACLs**

| | Security group | NACL |
| --- | --- | --- |
| Level | ENI / instance | Subnet |
| State | Stateful (return traffic allowed) | Stateless (allow both directions) |
| Rules | Allow only | Allow and deny |
| Order | All rules evaluated | Lowest rule number first |
| Typical use | Main control | Block a bad IP range at subnet level |

### Deep dive: follow one request through IAM and the VPC

Picture an ECS task in a private subnet that reads an object from S3. Two systems must say yes: the **network** (can the packets get there?) and **IAM** (is this identity allowed?).

**The network path.** The task's ENI has a private IP such as `10.0.11.25`. Its subnet's route table has no route to the internet gateway, so it is private. To reach S3, it has two options. (1) A route `0.0.0.0/0 → NAT gateway` in a public subnet: the NAT gateway changes the source IP to its own Elastic IP and sends the traffic out through the IGW. You pay per hour and per GB. (2) An **S3 gateway endpoint**: a route to the S3 prefix list goes to the endpoint, and traffic stays on the AWS network — free. On the way out, the task's **security group** must allow outbound 443. Security groups are stateful, so the reply is allowed back automatically. A **NACL** is stateless: it must allow outbound 443 **and** inbound ephemeral ports (1024–65535) for the reply. This is a classic interview trap.

**The identity path.** The task has a **task role**. The ECS agent gives the container temporary credentials from STS (they rotate automatically). The SDK signs the request with SigV4. S3 then evaluates: an **SCP** on the account (must not deny), the role's **identity policy** (must allow `s3:GetObject` on `arn:aws:s3:::docs-bucket/team-a/*`), the **bucket policy** (must not deny — and for cross-account access it must allow), the **VPC endpoint policy** (if used), and the **KMS key policy** if the object is encrypted with a customer-managed key. One explicit deny anywhere ends it.

**How to debug "AccessDenied" quickly.** Read the error message (AWS often names the policy type that denied: "explicit deny in a service control policy"). Check CloudTrail for the call: it shows the principal, the action and the error code. Use the IAM policy simulator for identity policies. Remember KMS: `s3:GetObject` succeeds only if the role can also `kms:Decrypt`.

**What a strong answer sounds like.** "First I check the network path: route table, SG, NACL, endpoint. Then the identity path: which principal, which policies apply, and whether there is an explicit deny — SCP, bucket policy, endpoint policy or KMS key policy."

### Questions to answer aloud

1. A Lambda function gets `AccessDenied` on `s3:GetObject`. The role has the permission. What else can block it? (Bucket policy deny, SCP, KMS key policy, VPC endpoint policy, permission boundary.)
2. What is the difference between an SCP and a permission boundary?
3. Why should CI/CD use OIDC and not IAM user access keys?
4. A private EC2 instance cannot reach the internet. List the checks in order.
5. When do you choose Transit Gateway over VPC peering?
6. Why is a NACL stateless a problem for ephemeral ports?

### Mini-lab (30 minutes)

1. In the IAM console, use the **policy simulator** to test a policy that allows `s3:GetObject` on one prefix only.
2. Add an explicit `Deny` for one object and run the simulator again. See that the deny wins.
