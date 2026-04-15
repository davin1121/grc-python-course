"""
Lesson 2: AWS Credentials and Safe Connection Management

LEARNING OBJECTIVE:
Learn how to safely manage AWS credentials and create robust connection
functions that work in both mock and live AWS environments.

GRC CONNECTION:
Credential management is critical for GRC automation. You need secure,
auditable access to AWS resources without exposing sensitive credentials
in your code or logs.

MOCK DATA:
This lesson works in mock mode by default, gracefully falling back to
sample data when AWS credentials are not available.
"""

import boto3  # AWS SDK for Python
import os     # For environment variables
from botocore.exceptions import ClientError, NoCredentialsError, ProfileNotFound

def create_aws_session(profile_name=None, region_name='us-east-1'):
    """
    Create a boto3 session with proper error handling.
    
    This function is like a safe connection manager - it tries to connect
    to AWS but gracefully handles cases where credentials aren't available.
    
    Parameters:
    profile_name (str): AWS profile name from ~/.aws/credentials (optional)
    region_name (str): AWS region to connect to (default: us-east-1)
    
    Returns:
    boto3.Session or None: AWS session if successful, None if no credentials
    """
    # GRC CONTEXT: We need robust credential handling because:
    # 1. Scripts run in different environments (local, CI/CD, Lambda)
    # 2. Different engineers have different AWS access levels
    # 3. We must never crash due to missing credentials
    
    try:
        # Try to create a session with specified profile
        if profile_name:
            print(f"🔐 Attempting to use AWS profile: {profile_name}")
            session = boto3.Session(profile_name=profile_name, region_name=region_name)
        else:
            print("🔐 Using default AWS credential chain")
            session = boto3.Session(region_name=region_name)
        
        # Test the session by calling a simple API
        sts_client = session.client('sts')
        identity = sts_client.get_caller_identity()
        
        # If we get here, credentials are working
        account_id = identity.get('Account', 'Unknown')
        user_arn = identity.get('Arn', 'Unknown')
        
        print(f"✅ AWS connection successful!")
        print(f"   Account ID: {account_id}")
        print(f"   Identity: {user_arn}")
        print(f"   Region: {region_name}")
        
        return session
        
    except ProfileNotFound:
        print(f"❌ AWS profile '{profile_name}' not found in ~/.aws/credentials")
        print("   Available profiles can be listed with: aws configure list-profiles")
        return None
        
    except NoCredentialsError:
        print("❌ No AWS credentials found")
        print("   Credentials can be configured with: aws configure")
        print("   Or set environment variables: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY")
        return None
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'InvalidUserID.NotFound':
            print("❌ AWS credentials are invalid or expired")
        elif error_code == 'AccessDenied':
            print("❌ AWS credentials don't have permission to call sts:GetCallerIdentity")
        else:
            print(f"❌ AWS API error: {error_code} - {e.response['Error']['Message']}")
        return None
        
    except Exception as e:
        print(f"❌ Unexpected error connecting to AWS: {e}")
        return None

def test_credentials():
    """
    Test AWS credentials and display connection information.
    
    This function provides a comprehensive test of your AWS setup,
    showing exactly what permissions and access you have.
    """
    print("🧪 Testing AWS Credentials")
    print("=" * 40)
    
    # Check for environment variables first
    print("\n📋 Checking environment variables:")
    aws_access_key = os.environ.get('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.environ.get('AWS_SECRET_ACCESS_KEY')
    aws_session_token = os.environ.get('AWS_SESSION_TOKEN')
    aws_profile = os.environ.get('AWS_PROFILE', 'default')
    aws_region = os.environ.get('AWS_REGION', 'us-east-1')
    
    print(f"   AWS_ACCESS_KEY_ID: {'Set' if aws_access_key else 'Not set'}")
    print(f"   AWS_SECRET_ACCESS_KEY: {'Set' if aws_secret_key else 'Not set'}")
    print(f"   AWS_SESSION_TOKEN: {'Set' if aws_session_token else 'Not set'}")
    print(f"   AWS_PROFILE: {aws_profile}")
    print(f"   AWS_REGION: {aws_region}")
    
    # Try to create a session
    print(f"\n🔐 Testing AWS connection:")
    session = create_aws_session(region_name=aws_region)
    
    if session:
        # Test specific services needed for GRC
        test_grc_services(session)
    else:
        print("\n🔄 Falling back to mock mode")
        print("   All lessons will use sample data from mock_data/ folder")
        print("   This is perfectly fine for learning!")

def test_grc_services(session):
    """
    Test access to AWS services commonly used in GRC automation.
    
    This function checks if your credentials have the right permissions
    for typical GRC tasks like reading Security Hub findings.
    
    Parameters:
    session (boto3.Session): Authenticated AWS session
    """
    print("\n🔍 Testing GRC service permissions:")
    
    # Test Security Hub access
    try:
        securityhub = session.client('securityhub')
        hub_info = securityhub.describe_hub()
        print("   ✅ Security Hub: Access granted")
        print(f"      Hub ARN: {hub_info.get('HubArn', 'Unknown')}")
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'InvalidAccessException':
            print("   ❌ Security Hub: Not enabled in this region")
        elif error_code == 'AccessDeniedException':
            print("   ❌ Security Hub: Access denied - need securityhub:DescribeHub permission")
        else:
            print(f"   ❌ Security Hub: {error_code}")
    except Exception as e:
        print(f"   ❌ Security Hub: Unexpected error - {e}")
    
    # Test Config access
    try:
        config = session.client('config')
        rules = config.describe_config_rules(MaxResults=1)
        rule_count = len(rules.get('ConfigRules', []))
        print(f"   ✅ Config: Access granted ({rule_count} rules visible)")
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'NoSuchConfigurationRecorderException':
            print("   ❌ Config: Not enabled in this region")
        elif error_code == 'AccessDenied':
            print("   ❌ Config: Access denied - need config:DescribeConfigRules permission")
        else:
            print(f"   ❌ Config: {error_code}")
    except Exception as e:
        print(f"   ❌ Config: Unexpected error - {e}")
    
    # Test CloudTrail access
    try:
        cloudtrail = session.client('cloudtrail')
        # Just test the API, don't actually fetch events (can be expensive)
        trails = cloudtrail.describe_trails(MaxResults=1)
        trail_count = len(trails.get('trailList', []))
        print(f"   ✅ CloudTrail: Access granted ({trail_count} trails visible)")
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'AccessDenied':
            print("   ❌ CloudTrail: Access denied - need cloudtrail:DescribeTrails permission")
        else:
            print(f"   ❌ CloudTrail: {error_code}")
    except Exception as e:
        print(f"   ❌ CloudTrail: Unexpected error - {e}")
    
    # Test S3 access
    try:
        s3 = session.client('s3')
        buckets = s3.list_buckets()
        bucket_count = len(buckets.get('Buckets', []))
        print(f"   ✅ S3: Access granted ({bucket_count} buckets visible)")
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'AccessDenied':
            print("   ❌ S3: Access denied - need s3:ListAllMyBuckets permission")
        else:
            print(f"   ❌ S3: {error_code}")
    except Exception as e:
        print(f"   ❌ S3: Unexpected error - {e}")

def get_mock_session_info():
    """
    Return mock session information when AWS credentials aren't available.
    
    This allows all our lessons to work consistently whether you have
    AWS access or not.
    
    Returns:
    dict: Mock session information
    """
    return {
        "account_id": "123456789012",
        "region": "us-east-1",
        "identity": "arn:aws:iam::123456789012:user/grc-student",
        "mode": "mock"
    }

def demonstrate_credential_patterns():
    """
    Show different ways to handle AWS credentials in GRC scripts.
    """
    print("🔧 AWS Credential Management Patterns")
    print("=" * 45)
    
    print("\n1. Environment Variable Pattern:")
    print("   export AWS_ACCESS_KEY_ID=your_access_key")
    print("   export AWS_SECRET_ACCESS_KEY=your_secret_key")
    print("   export AWS_REGION=us-east-1")
    print("   python your_script.py")
    
    print("\n2. AWS Profile Pattern:")
    print("   aws configure --profile grc-audit")
    print("   export AWS_PROFILE=grc-audit")
    print("   python your_script.py")
    
    print("\n3. IAM Role Pattern (for EC2/Lambda):")
    print("   # No credentials needed - uses instance/function role")
    print("   # Automatically inherits permissions from attached IAM role")
    
    print("\n4. Cross-Account Role Pattern:")
    print("   # Assume a role in another AWS account")
    print("   # Useful for multi-account GRC auditing")
    
    # Demonstrate programmatic role assumption
    print("\n📋 Example: Assuming a cross-account audit role")
    
    try:
        # This is just an example - won't work without proper setup
        session = boto3.Session()
        sts = session.client('sts')
        
        # This would assume a role in another account
        # assumed_role = sts.assume_role(
        #     RoleArn='arn:aws:iam::999999999999:role/GRCAuditRole',
        #     RoleSessionName='GRCAutomation'
        # )
        
        print("   # Code example (won't execute without proper role setup):")
        print("   assumed_role = sts.assume_role(")
        print("       RoleArn='arn:aws:iam::999999999999:role/GRCAuditRole',")
        print("       RoleSessionName='GRCAutomation'")
        print("   )")
        
    except Exception:
        # Expected to fail in mock mode
        pass

def main():
    """
    Main function demonstrating AWS credential management for GRC.
    """
    print("🔐 AWS Credentials and Connection Management")
    print("=" * 50)
    
    # Test current credential setup
    test_credentials()
    
    # Show credential management patterns
    demonstrate_credential_patterns()
    
    print("\n" + "="*50)
    print("NEXT STEPS")
    print("="*50)
    print("✅ If AWS connection successful:")
    print("   - You're ready for live AWS lessons")
    print("   - Be careful to use read-only permissions")
    print("   - Always test in non-production accounts first")
    print()
    print("✅ If using mock mode:")
    print("   - All lessons will work with sample data")
    print("   - Perfect for learning Python and GRC concepts")
    print("   - Connect to AWS later when you're ready")
    print()
    print("🔧 To set up AWS credentials:")
    print("   1. Install AWS CLI: pip install awscli")
    print("   2. Configure credentials: aws configure")
    print("   3. Test connection: aws sts get-caller-identity")
    print("   4. Re-run this lesson to test Python access")
    
    print("\n✅ Lesson 2 Complete!")
    print("💡 Key Takeaway: Always handle credentials gracefully.")
    print("   Your GRC scripts should work whether AWS is available or not.")

"""
CHALLENGE:
1. Create a function called create_multi_account_session() that:
   - Takes a list of AWS account IDs
   - Assumes a GRC audit role in each account
   - Returns a dictionary mapping account IDs to boto3 sessions
   - Handles errors gracefully if role assumption fails

2. Add a function called validate_grc_permissions() that:
   - Tests all the permissions needed for GRC automation
   - Returns a detailed report of what works and what doesn't
   - Suggests specific IAM policy changes for missing permissions

3. Create a configuration file (aws_config.json) that stores:
   - Default region preferences
   - Account-specific role ARNs for cross-account access
   - Service-specific permission requirements

4. BONUS: Add MFA support for assuming roles with temporary credentials
"""

if __name__ == "__main__":
    main()
