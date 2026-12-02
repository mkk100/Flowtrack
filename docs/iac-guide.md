# IaC fast track with FlowTrack

Goal: spend about 30–45 focused minutes on Terraform's core workflow.
Jenkins can stay at its current milestone while you do this.

Preparation verified by the agent: Terraform 1.17.3 and Docker provider 4.7.0,
successful init and validate, and a plan with 1 to add, 0 to change, 0 to destroy.
The preview has not been applied. Learner understanding is not yet assessed.

## Problem and concept

Imagine configuring a container by hand and forgetting its port and image.
Repeating that setup on another machine depends on memory or shell history.
Infrastructure as Code stores the desired setup in reviewable files.
You have already done this for local services with Compose.

Terraform describes the resources you want, reads what currently exists,
uses state to identify the objects it manages, and proposes changes in a plan.
Applying the plan asks provider plugins to create, update, or delete resources.
It does not continuously repair infrastructure while the CLI is stopped.

Imperative instructions specify actions: run this container, then change its port.
Declarative configuration describes the result: this image, this name, this port.
Terraform computes the actions required to reach that result.

## Essential vocabulary

| Term | In this exercise |
| --- | --- |
| Provider | The Docker plugin calls your local Docker API. |
| Resource | docker_container.preview is the new container Terraform owns. |
| Data source | docker_image.api reads an existing locally built image. |
| Variable | preview_port supplies configuration, defaulting to 4002. |
| Output | preview_url prints the address after creation. |
| State | Records the mapping from a resource address to its actual container ID. |
| Drift | A real object changes outside Terraform and differs from the configuration. |
| Plan | A preview of proposed changes, based on configuration, state, and refreshed reality. |

Configuration is desired intent. State is the recorded mapping.
The infrastructure is what actually exists. Terraform needs all three.
The same shape of workflow applies to a cloud VM or network through a cloud provider.

## Read the small example

Open infra/terraform/main.tf. It creates one disposable API preview called
flowtrack-iac-preview on localhost:4002, using the existing API image.
There is no database in this example. GET / verifies HTTP reachability only.
The existing Compose services have separate ownership and are outside this state.

The terraform block declares CLI and provider constraints. init selects a
compatible provider and writes the exact version and checksums to
.terraform.lock.hcl. Commit that lockfile with the .tf configuration.

The provider's host comes from TF_VAR_docker_host. The Docker CLI's selected
context does not automatically configure this provider.

## Prepare and inspect

Docker Desktop must be running. Homebrew installation was blocked on this Mac
by outdated Apple command-line tools. For this exercise, the agent installs the
official Darwin AMD64 binary into .tools and verifies its archive checksum
against HashiCorp's release checksums.

From the project root, make that local binary available in this terminal:

```bash
export PATH="$PWD/.tools:$PATH"
terraform version
```

Then prepare and inspect the configuration:

```bash
docker compose build api
export TF_VAR_docker_host="unix://$HOME/.docker/run/docker.sock"
terraform -chdir=infra/terraform init
terraform -chdir=infra/terraform fmt -check
terraform -chdir=infra/terraform validate
terraform -chdir=infra/terraform plan
```

init downloads provider plugins. fmt checks formatting. validate checks
configuration structure, types, and provider arguments. plan contacts the
local Docker engine and proposes changes. None of these commands creates
the preview container.

Expect one container to be added. Review its name, image, and host port.
If the local image is missing, build it with the first command above.
If connection fails, verify Docker Desktop and the Unix socket path.

## Apply and verify

After reviewing the plan:

```bash
terraform -chdir=infra/terraform apply
```

Read the plan again and type yes if it describes the preview you expect.
apply changes real infrastructure. Only this local preview is configured here.

```bash
terraform -chdir=infra/terraform output
terraform -chdir=infra/terraform state list
python3 scripts/health-check.py http://localhost:4002/
terraform -chdir=infra/terraform plan
```

The health check should pass. A second plan should report no changes.
That shows the managed object matches the configuration at that moment.

## Change and drift exercises

First change default = 4002 to default = 4003 in main.tf.
Run plan and inspect whether the provider proposes replacing the container.
Apply after review, then probe localhost:4003. Configuration changes drive
infrastructure changes. A previous Terraform plan is not a backup or rollback.

Then stop only the disposable preview outside Terraform:

```bash
docker stop flowtrack-iac-preview
terraform -chdir=infra/terraform plan
```

Inspect how the provider proposes restoring the desired running container.
Apply that correction and verify the URL again. This is drift detection and
repair. Terraform discovers supported drift when it refreshes during a run.

## State and cleanup

Local state lives under infra/terraform. Keep .terraform directories, state,
saved plan files, and secret variable files out of Git. State and plans can
contain credentials even if output is marked sensitive.

Teams commonly use a remote state backend with access control and state locking
to prevent concurrent runs corrupting shared state. Do not edit state by hand
or let Compose and Terraform both manage the same container.

Cleanup is optional. To remove Terraform-managed resources, the command is:

```bash
terraform -chdir=infra/terraform destroy
```

This is destructive. Review the destroy plan before confirming. It should name
only the disposable preview container. The existing image is a data source, so
Terraform does not own or delete it. No database volume belongs to this example.

## Map the lesson to cloud infrastructure

| AWS service | Purpose | FlowTrack connection |
| --- | --- | --- |
| EC2 | Virtual machines | A host where application containers could run. |
| RDS | Managed relational database | A managed home for MySQL. |
| S3 | Object storage | Files or backup objects, with permissions and retention configured. |
| VPC | Private networking | Network boundaries, subnets, and routing. |
| IAM | Identity and access control | Permissions governing who can provision and operate resources. |

An AWS provider would manage cloud resources through AWS APIs. plan can require
cloud credentials and API access. apply can create billable resources.
This local exercise uses only the Docker provider.

Vercel and Railway manage much of the host, networking, and deployment work.
Self-managed infrastructure gives you more responsibility for updates, security,
availability, and recovery. Managed cloud databases reduce database operations
work. Managed Kubernetes manages parts of the cluster, while application
configuration and data protection still need owners.

## Interview checkpoint

30-second explanation: "Infrastructure as Code lets a team version and review
the desired infrastructure. With Terraform, a provider talks to a service API,
state maps configuration to real resources, plan previews the difference, and
apply makes the changes. I practiced this with an isolated Docker container."
Use the last sentence after you have actually applied and verified the example.

Three concept questions:
1. How do configuration, state, and the real container differ?
2. Why does plan matter before apply?
3. What is the difference between a provider, a resource, and a data source?

Two troubleshooting questions:
1. The container is stopped manually. How would you investigate and repair drift?
2. A teammate gets an unexpected create plan. What state/backend and working
   directory would you check before applying?

Hands-on challenge: apply, change the port, inspect and apply the change,
detect a manual stop, and restore service. Explain each plan before confirming.
Knowing this workflow is the priority. Provider-specific options can be looked up.

References:
- https://developer.hashicorp.com/terraform/tutorials/docker-get-started/docker-build
- https://developer.hashicorp.com/terraform/language/state
- https://github.com/kreuzwerker/terraform-provider-docker/tree/master/docs
