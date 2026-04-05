# ECR Image Monitor

A serverless solution that monitors Amazon ECR image pushes and creates a helpdesk ticket when an image exceeds a configured size threshold. Supports both single-arch and multi-arch (manifest list) images.

## How it works

1. An EventBridge rule fires on every successful ECR `PUSH` event.
2. The Lambda function parses the image manifest, resolves each platform digest, and checks its size against `IMAGE_SIZE_LIMIT_IN_MB`.
3. If any platform image exceeds the limit (or returns an error), an HTML report is generated and posted as a ticket to your helpdesk via its REST API.

## Prerequisites

- AWS account with ECR repositories
- Python 3.12 Lambda layer or runtime with `jinja2` and `requests` installed in the deployment package
- A helpdesk that exposes a Zammad-compatible ticket creation API

## Deployment

### 1. Install dependencies into the package

```bash
pip install jinja2 requests -t ./package
cp lambda_function.py ./package/
```

### 2. Configure variables

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
# Edit terraform.tfvars with your values
```

### 3. Apply Terraform

```bash
cd terraform
terraform init
terraform apply
```

## Environment variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `IMAGE_SIZE_LIMIT_IN_MB` | No | `500` | Alert threshold in MB |
| `HELPDESK_DOMAIN` | Yes | — | Base URL of your helpdesk |
| `HELPDESK_API_KEY` | Yes | — | API token for ticket creation |
| `TICKET_EMAIL` | Yes | — | Customer email on the ticket |
| `TICKET_SUBJECT` | No | `ECR Docker Image Size Alert` | Ticket subject |
| `TICKET_DEPARTMENT` | No | `DevOps` | Ticket group/department |
| `TICKET_TYPE` | No | `Incident` | Ticket type |
| `TICKET_SUPPORT_TYPE` | No | `Operation Requests` | Support type field |
| `TICKET_IMPACT` | No | `High` | Impact level |
| `TICKET_URGENCY` | No | `High` | Urgency level |
| `TICKET_PRIORITY` | No | `2` | Priority ID |
| `TICKET_STATUS` | No | `1` | Status ID |

## Project structure

```
ecr-image-monitor/
├── lambda_function.py      # Lambda handler
├── README.md
└── terraform/
    ├── main.tf             # Lambda, IAM, EventBridge
    ├── variables.tf
    ├── outputs.tf
    └── terraform.tfvars.example
```

## IAM permissions

The Lambda role is granted:
- `ecr:DescribeImages` — fetch image size by digest
- `logs:CreateLogStream`, `logs:PutLogEvents` — write to its CloudWatch log group
