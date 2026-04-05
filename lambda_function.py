import boto3
import json
import logging
import os
from jinja2 import Template
import requests

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ecr = boto3.client("ecr")

IMAGE_SIZE_LIMIT = int(os.environ.get("IMAGE_SIZE_LIMIT_IN_MB", 500)) * 1024 * 1024

HELPDESK_DOMAIN = os.environ.get("HELPDESK_DOMAIN")
API_KEY = os.environ.get("HELPDESK_API_KEY")

SUBJECT = os.environ.get("TICKET_SUBJECT", "ECR Docker Image Size Alert")
EMAIL = os.environ.get("TICKET_EMAIL")
IMPACT = os.environ.get("TICKET_IMPACT", "High")
URGENCY = os.environ.get("TICKET_URGENCY", "High")
PRIORITY = os.environ.get("TICKET_PRIORITY", "2")
STATUS = os.environ.get("TICKET_STATUS", "1")
SUPPORT_TYPE = os.environ.get("TICKET_SUPPORT_TYPE", "Operation Requests")
TICKET_TYPE = os.environ.get("TICKET_TYPE", "Incident")
DEPARTMENT = os.environ.get("TICKET_DEPARTMENT", "DevOps")

template_str = """
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ECR Image Size Monitoring Report</title>
</head>
<body style="font-family: Arial, sans-serif; font-size: 16px; background-color: #f8f9fa; padding: 20px; color: #333;">

    <table role="presentation" width="100%" cellspacing="0" cellpadding="10" style="max-width: 850px; margin: auto; background: #ffffff; border: 1px solid #007bff;">

        <tr>
            <td align="center" style="background-color: #007bff; color: #ffffff; padding: 15px; font-size: 20px; font-weight: bold;">
                ECR Image Size Monitoring
            </td>
        </tr>

        <tr>
            <td style="padding: 15px;">
                <p><b>Hi Team,</b></p>
                <p>The following Docker image has been flagged for review. Please check the details below:</p>
            </td>
        </tr>

        <tr>
            <td style="padding: 10px; background-color: #e9f5ff; color: #004085; font-weight: bold;">
                Image Details
            </td>
        </tr>
        <tr>
            <td style="padding: 10px;">
                <table role="presentation" width="100%" cellspacing="0" cellpadding="10" style="border-collapse: collapse; border: 1px solid #dee2e6;">
                    <tr style="background-color: #f1f1f1; font-weight: bold;">
                        <th style="padding: 10px; border: 1px solid #dee2e6;">Repository</th>
                        <th style="padding: 10px; border: 1px solid #dee2e6;">Tag</th>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border: 1px solid #dee2e6;">{{ repo }}</td>
                        <td style="padding: 10px; border: 1px solid #dee2e6;">{{ tag }}</td>
                    </tr>
                </table>
            </td>
        </tr>

        <tr>
            <td align="left" style="padding: 10px; background-color: #fff3cd; color: #856404; font-weight: bold;">
                Platforms
            </td>
        </tr>
        <tr>
            <td style="padding: 10px;">
                <table role="presentation" width="100%" cellspacing="0" cellpadding="10" style="border-collapse: collapse; border: 1px solid #dee2e6;">
                    <tr style="background-color: #ffc107; font-weight: bold;">
                        <th style="padding: 10px; border: 1px solid #dee2e6;">OS</th>
                        <th style="padding: 10px; border: 1px solid #dee2e6;">Arch</th>
                        <th style="padding: 10px; border: 1px solid #dee2e6;">Digest</th>
                        <th style="padding: 10px; border: 1px solid #dee2e6;">Size</th>
                        <th style="padding: 10px; border: 1px solid #dee2e6;">Error</th>
                    </tr>
                    {% for p in platforms %}
                    <tr style="background-color: #fffaf0;">
                        <td style="padding: 10px; border: 1px solid #dee2e6;">{{ p.os }}</td>
                        <td style="padding: 10px; border: 1px solid #dee2e6;">{{ p.arch }}</td>
                        <td style="padding: 10px; border: 1px solid #dee2e6;">{{ p.digest }}</td>
                        <td style="padding: 10px; border: 1px solid #dee2e6;">{{ p.readable_size }}</td>
                        <td style="padding: 10px; border: 1px solid #dee2e6; color: red;">{{ p.error }}</td>
                    </tr>
                    {% endfor %}
                </table>
            </td>
        </tr>

        {% if errors %}
        <tr>
            <td align="left" style="padding: 10px; background-color: #f8d7da; color: #721c24; font-weight: bold;">
                Errors
            </td>
        </tr>
        <tr>
            <td style="padding: 10px; color: #721c24;">
                {{ errors }}
            </td>
        </tr>
        {% endif %}

        <tr>
            <td align="center" style="padding: 10px; font-size: 12px; color: #9b9b9b;">
                ECR Image Monitor
            </td>
        </tr>

    </table>

</body>
</html>
"""


def create_helpdesk_ticket(api_key, domain, subject, description, email, impact, urgency, department, ticket_type, support_type, status, priority):
    try:
        endpoint = domain + "/api/v1/tickets"
        headers = {
            "Authorization": "Token token={}".format(api_key),
            "Content-Type": "application/json",
        }
        payload = {
            "title": subject,
            "group": department,
            "customer": email,
            "article": {
                "subject": subject,
                "body": description,
                "type": "note",
                "content_type": "text/html",
                "internal": False,
            },
            "impact": impact,
            "urgency": urgency,
            "department": department,
            "type": ticket_type,
            "support_type1": support_type,
            "state_id": status,
            "priority_id": priority,
        }
        response = requests.post(endpoint, headers=headers, json=payload, timeout=20)
        if response.status_code == 201:
            return {"helpdesk_ticket_id": response.json().get("id")}
        return {"error": "Failed to create ticket", "response": response.text, "status_code": response.status_code}
    except Exception as e:
        return {"helpdesk_status": "error", "helpdesk_error": str(e)}


def human_readable_size(size_bytes: int) -> str:
    if size_bytes is None or size_bytes == 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    i = 0
    size = float(size_bytes)
    while size >= 1024 and i < len(units) - 1:
        size /= 1024.0
        i += 1
    return f"{size:.2f} {units[i]}"


def get_digest_size(registry_id, repo_name, digest):
    try:
        resp = ecr.describe_images(
            registryId=registry_id,
            repositoryName=repo_name,
            imageIds=[{"imageDigest": digest}],
        )
        details = resp.get("imageDetails", [])
        if details:
            return {
                "size": details[0].get("imageSizeInBytes", 0),
                "readable_size": human_readable_size(details[0].get("imageSizeInBytes", 0)),
            }
    except Exception as e:
        return {"error": str(e)}
    return 0


def render_report(template_str, data):
    try:
        template = Template(template_str)
        return template.render(**data)
    except Exception as e:
        logger.error({"status": "render error", "error": str(e)})
        return None


def lambda_handler(event, context):
    detail = event.get("detail", {})
    req_params = detail.get("requestParameters", {})

    repo_name = req_params.get("repositoryName")
    image_tag = req_params.get("imageTag")
    image_digest = req_params.get("imageDigest")
    manifest_str = req_params.get("imageManifest")
    registry_id = req_params.get("registryId")

    result = {
        "repo": repo_name,
        "tag": image_tag,
        "platforms": [],
        "errors": [],
    }

    if not manifest_str:
        result["errors"].append("No imageManifest found in event")
        logger.info(json.dumps(result))
        return

    try:
        image_manifest = json.loads(manifest_str)
    except json.JSONDecodeError:
        result["errors"].append("Invalid image manifest JSON")
        logger.info(json.dumps(result))
        return

    if image_manifest.get("manifests"):
        for m in image_manifest["manifests"]:
            platform = m.get("platform", {})
            arch = platform.get("architecture")
            os_name = platform.get("os")
            digest = m.get("digest")
            size = get_digest_size(registry_id, repo_name, digest)
            if "error" in size or size["size"] >= IMAGE_SIZE_LIMIT and arch != "unknown":
                image_detail = {"os": os_name, "arch": arch, "digest": digest}
                image_detail.update(size)
                result["platforms"].append(image_detail)

    elif image_manifest.get("config"):
        resp_elements = detail.get("responseElements", {})
        image = resp_elements.get("image", {}) if resp_elements else {}
        digest = image.get("imageId", {}).get("imageDigest", image_digest)
        size = get_digest_size(registry_id, repo_name, digest)
        if "error" in size or size["size"] >= IMAGE_SIZE_LIMIT:
            image_detail = {"os": "unknown", "arch": "unknown", "digest": digest}
            image_detail.update(size)
            result["platforms"].append(image_detail)

    else:
        result["errors"].append("Manifest type not recognized")

    if result["platforms"]:
        description = render_report(template_str, result)
        result.update(
            create_helpdesk_ticket(
                API_KEY, HELPDESK_DOMAIN, SUBJECT, description,
                EMAIL, IMPACT, URGENCY, DEPARTMENT,
                TICKET_TYPE, SUPPORT_TYPE, STATUS, PRIORITY,
            )
        )

    logger.info(json.dumps(result))
