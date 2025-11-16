import json
import os
import boto3

route53 = boto3.client("route53")

HOSTED_ZONE_ID = os.environ["HOSTED_ZONE_ID"]
RECORD_NAME = os.environ["RECORD_NAME"]
TTL = int(os.environ.get("TTL", "300"))
SHARED_SECRET = os.environ.get("SHARED_SECRET", "")


def get_client_ip(event):
    # HTTP API (v2) format
    try:
        return event["requestContext"]["http"]["sourceIp"]
    except KeyError:
        pass

    # Fallback: X-Forwarded-For header
    headers = event.get("headers") or {}
    xff = headers.get("x-forwarded-for") or headers.get("X-Forwarded-For")
    if xff:
        return xff.split(",")[0].strip()

    return None


def handler(event, context):
    # Auth check
    qs = event.get("queryStringParameters") or {}
    token = qs.get("token")
    if SHARED_SECRET and token != SHARED_SECRET:
        return {
            "statusCode": 403,
            "body": json.dumps({"error": "Forbidden"}),
        }

    client_ip = get_client_ip(event)
    if not client_ip:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Could not determine client IP"}),
        }

    # Update Route53
    resp = route53.change_resource_record_sets(
        HostedZoneId=HOSTED_ZONE_ID,
        ChangeBatch={
            "Comment": "Updated by IP updater Lambda",
            "Changes": [
                {
                    "Action": "UPSERT",
                    "ResourceRecordSet": {
                        "Name": RECORD_NAME,
                        "Type": "A",
                        "TTL": TTL,
                        "ResourceRecords": [{"Value": client_ip}],
                    }
                }
            ]
        },
    )

    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "message": "Record updated",
                "record": RECORD_NAME,
                "ip": client_ip,
                "change_id": resp["ChangeInfo"]["Id"],
            }
        ),
    }