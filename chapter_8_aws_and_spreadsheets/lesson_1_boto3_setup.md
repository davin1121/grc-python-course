# Lesson 1: Introduction to boto3 and AWS SDK

## Learning Objectives

By the end of this lesson, you will:
- Understand what boto3 is and why it's essential for GRC automation
- Know how to install and configure boto3 safely
- Understand the difference between mock mode and live AWS connections
- Be ready to start automating AWS compliance checks

## What is boto3?

**boto3** is the official AWS SDK (Software Development Kit) for Python. Think of it as a translator that lets your Python scripts talk to AWS services.

### Why GRC Engineers Need boto3

As a GRC engineer, you need to:
- **Audit thousands of resources** across multiple AWS accounts
- **Generate compliance reports** from Security Hub, Config, and CloudTrail
- **Automate evidence collection** for SOC 2, PCI DSS, and other frameworks
- **Monitor security posture** continuously, not just during annual audits

Doing this manually through the AWS console would take weeks. With boto3, you can audit your entire AWS environment in minutes.

## boto3 Core Concepts

### 1. Services
AWS has 200+ services. boto3 gives you programmatic access to all of them:
- **Security Hub** - Centralized security findings
- **Config** - Resource compliance monitoring  
- **CloudTrail** - API audit logs
- **IAM** - Identity and access management
- **S3** - Object storage
- **EC2** - Virtual machines

### 2. Clients vs Resources
boto3 offers two ways to interact with AWS:

**Clients** (Low-level):
```python
import boto3
client = boto3.client('s3')
response = client.list_buckets()
```

**Resources** (High-level):
```python
import boto3
s3 = boto3.resource('s3')
for bucket in s3.buckets.all():
    print(bucket.name)
```

For GRC work, we typically use **clients** because they give us more control and detailed responses.

### 3. Sessions
A session manages your AWS credentials and configuration:
```python
import boto3
session = boto3.Session(profile_name='audit-role', region_name='us-east-1')
client = session.client('securityhub')
```

## Installation and Setup

### 1. Install boto3
boto3 is already included in your requirements.txt:
```bash
pip install boto3==1.34.0
```

### 2. Verify Installation
Create a test file to verify boto3 is working:

```python
# test_boto3.py
import boto3
print(f"✅ boto3 version: {boto3.__version__}")
print("✅ boto3 successfully imported!")

# Test creating a session (no AWS credentials needed)
session = boto3.Session()
print(f"✅ Default region: {session.region_name}")
```

### 3. Understanding AWS Credentials

boto3 looks for credentials in this order:
1. **Environment variables** (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY)
2. **AWS credentials file** (~/.aws/credentials)
3. **IAM roles** (when running on EC2)
4. **AWS CLI configuration** (aws configure)

## Mock Mode vs Live AWS

This course is designed to work in **two modes**:

### Mock Mode (Default)
- Uses sample data from mock_data/ folder
- No AWS credentials required
- Safe for learning and testing
- All lessons work offline

### Live AWS Mode (Optional)
- Connects to real AWS accounts
- Requires proper credentials and permissions
- Use after mastering the concepts
- Always test in non-production accounts first

## AWS Permissions for GRC

When you're ready to connect to real AWS, you'll need these permissions:

### Read-Only GRC Role
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "securityhub:GetFindings",
                "securityhub:DescribeHub",
                "config:GetComplianceDetailsByConfigRule",
                "config:DescribeConfigRules",
                "cloudtrail:LookupEvents",
                "iam:ListUsers",
                "iam:ListMFADevices",
                "s3:ListAllMyBuckets",
                "s3:GetBucketEncryption",
                "sts:GetCallerIdentity"
            ],
            "Resource": "*"
        }
    ]
}
```

### Why Read-Only?
- **Safety first** - Can't accidentally modify production resources
- **Compliance requirement** - Auditors should have read-only access
- **Principle of least privilege** - Only the permissions you need

## Common boto3 Patterns for GRC

### 1. Error Handling
AWS APIs can fail for many reasons. Always handle errors:

```python
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

try:
    client = boto3.client('securityhub')
    response = client.describe_hub()
    print("✅ Security Hub is enabled")
except NoCredentialsError:
    print("❌ No AWS credentials found")
except ClientError as e:
    error_code = e.response['Error']['Code']
    if error_code == 'InvalidAccessException':
        print("❌ Security Hub not enabled in this region")
    else:
        print(f"❌ AWS API error: {e}")
```

### 2. Pagination
Many AWS APIs return paginated results. Use paginators:

```python
client = boto3.client('securityhub')
paginator = client.get_paginator('get_findings')

all_findings = []
for page in paginator.paginate():
    all_findings.extend(page['Findings'])

print(f"Found {len(all_findings)} total findings")
```

### 3. Multiple Regions
Security data exists in every region. Loop through all regions:

```python
import boto3

# Get list of all regions
ec2 = boto3.client('ec2', region_name='us-east-1')
regions = [r['RegionName'] for r in ec2.describe_regions()['Regions']]

for region in regions:
    print(f"Checking {region}...")
    client = boto3.client('securityhub', region_name=region)
    # Check for findings in this region
```

## Security Best Practices

### 1. Never Hardcode Credentials
```python
# ❌ NEVER DO THIS
client = boto3.client('s3', 
    aws_access_key_id='AKIAIOSFODNN7EXAMPLE',
    aws_secret_access_key='wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY'
)

# ✅ DO THIS INSTEAD
client = boto3.client('s3')  # Uses environment variables or IAM roles
```

### 2. Use Specific Regions
```python
# ✅ Always specify the region
client = boto3.client('securityhub', region_name='us-east-1')
```

### 3. Handle Rate Limits
```python
import time
from botocore.exceptions import ClientError

def make_aws_call_with_retry(client_method, **kwargs):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            return client_method(**kwargs)
        except ClientError as e:
            if e.response['Error']['Code'] == 'Throttling':
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"Rate limited, waiting {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                raise
    raise Exception("Max retries exceeded")
```

## Next Steps

In the next lesson, we'll learn how to:
- Set up AWS credentials safely
- Test your connection to AWS
- Handle the transition from mock mode to live AWS
- Create a credentials testing function

## GRC Impact

After mastering boto3, you'll be able to:
- **Automate compliance reporting** - Generate SOC 2 evidence automatically
- **Scale security assessments** - Audit 1000+ resources in minutes
- **Integrate security tools** - Pull data from multiple AWS security services
- **Build custom dashboards** - Create executive reports with real-time data
- **Reduce manual work** - Eliminate hours of clicking through AWS consoles

Ready to start automating your GRC work with AWS? Let's move on to credential management in Lesson 2!
