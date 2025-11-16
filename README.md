# IP Capture - Dynamic DNS with AWS

A serverless dynamic DNS solution built with AWS and Terraform that automatically updates a Route53 DNS record with your current public IP address.

## Overview

This project deploys a simple but secure infrastructure that allows you to:
- Access your home network via a consistent domain name
- Automatically update your DNS when your ISP changes your public IP
- Run the system securely using AWS Lambda, API Gateway and Route53

## How It Works

1. A device on your network (like a Raspberry Pi) makes a request to the API endpoint
2. The request includes a secure token for authentication
3. The Lambda function extracts the client's public IP address
4. The Lambda updates your specified DNS record with the current IP
5. Your domain (e.g., `home.example.com`) now points to your home network

## Setup and Deployment

### Prerequisites

- AWS Account
- Terraform installed (v1.5.0+)
- Route53 hosted zone for your domain

### Configuration

1. Clone this repository
2. Create a `terraform.tfvars` file with:
```
aws_region     = "us-west-2"  # Or your preferred region
zone_id        = "Z1234567890ABC"  # Your Route53 hosted zone ID
record_name    = "home.example.com."  # Don't forget the trailing dot
shared_secret  = "your-secure-random-token"  # Create a strong random token
```

### Deployment

```
terraform init
terraform apply
```

After deployment, Terraform will output the API URL. Make note of this URL as you'll need it to update your IP.

## Usage

To update your IP address, make a GET request to:

```
https://<api-url>/update-ip?token=your-secure-random-token
```

You can automate this with:
- A cron job on a Raspberry Pi
- A scheduled task on your router
- Any device that can make HTTP requests

### Example Crontab Configuration

For a Raspberry Pi or Linux system, edit your crontab with:

```bash
crontab -e
```

Then add one of these lines:

```bash
# Update IP every 15 minutes
*/15 * * * * curl -s 'https://<api-url>/update-ip?token=your-secure-random-token' > /dev/null 2>&1

# Update IP every hour
0 * * * * curl -s 'https://<api-url>/update-ip?token=your-secure-random-token' > /dev/null 2>&1

# Update IP twice a day (noon and midnight)
0 0,12 * * * curl -s 'https://<api-url>/update-ip?token=your-secure-random-token' > /dev/null 2>&1
```

For more reliability, you could create a small script:

```bash
#!/bin/bash
# File: update-ip.sh

URL="https://<api-url>/update-ip?token=your-secure-random-token"
LOG_FILE="/var/log/ip-updater.log"

echo "$(date): Updating IP..." >> $LOG_FILE
RESPONSE=$(curl -s "$URL")
echo "$(date): $RESPONSE" >> $LOG_FILE
```

Make it executable with `chmod +x update-ip.sh` and add to crontab:

```bash
0 */6 * * * /path/to/update-ip.sh
```

## Architecture

- **AWS Lambda**: Python function that updates your DNS records
- **API Gateway**: HTTP API that securely exposes the Lambda function
- **Route53**: Manages your DNS records
- **IAM**: Provides secure access control between services

## Security

- The API is secured with a shared secret token
- The Lambda has limited IAM permissions (only Route53 updates)
- The shared secret is stored as an environment variable

## License

MIT
