"""
Lesson 5: CloudTrail Event Analysis for GRC

LEARNING OBJECTIVE:
Learn to retrieve and analyze CloudTrail events for security monitoring,
compliance auditing, and incident investigation.

GRC CONNECTION:
CloudTrail provides the audit trail for all AWS API calls. It's essential
for compliance frameworks like SOC 2, PCI DSS, and regulatory requirements
that mandate logging and monitoring of privileged access.

MOCK DATA:
Uses hardcoded sample events when AWS credentials aren't available.
"""

import boto3  # AWS SDK
import json   # For handling JSON data
from datetime import datetime, timedelta  # For date filtering
from botocore.exceptions import ClientError, NoCredentialsError
from collections import defaultdict, Counter  # For data analysis

def create_aws_session(region_name='us-east-1'):
    """
    Create an AWS session with error handling.
    
    Parameters:
    region_name (str): AWS region to connect to
    
    Returns:
    boto3.Session or None: AWS session if successful, None if no credentials
    """
    try:
        session = boto3.Session(region_name=region_name)
        # Test the session
        sts_client = session.client('sts')
        sts_client.get_caller_identity()
        return session
    except (NoCredentialsError, ClientError):
        return None

def fetch_cloudtrail_events(session, event_name=None, username=None, start_time=None, end_time=None, max_events=100):
    """
    Fetch CloudTrail events for security analysis.
    
    This function retrieves AWS API call logs, which are critical for
    security monitoring and compliance auditing.
    
    Parameters:
    session (boto3.Session): Authenticated AWS session
    event_name (str): Specific AWS API call to search for (optional)
    username (str): Specific user to search for (optional)
    start_time (datetime): Start time for event search (optional)
    end_time (datetime): End time for event search (optional)
    max_events (int): Maximum number of events to retrieve
    
    Returns:
    list: List of CloudTrail events
    """
    # GRC CONTEXT: CloudTrail events are the foundation of AWS audit trails
    # They show WHO did WHAT and WHEN - essential for compliance and incident response
    
    if not session:
        print("❌ No AWS session available - using mock data")
        return load_mock_cloudtrail_events()
    
    try:
        # Create CloudTrail client
        cloudtrail = session.client('cloudtrail')
        
        print("🔍 Fetching CloudTrail events...")
        
        # Set default time range if not specified (last 7 days)
        if not end_time:
            end_time = datetime.now()
        if not start_time:
            start_time = end_time - timedelta(days=7)
        
        # Build lookup attributes for filtering
        lookup_attributes = []
        
        if event_name:
            lookup_attributes.append({
                'AttributeKey': 'EventName',
                'AttributeValue': event_name
            })
        
        if username:
            lookup_attributes.append({
                'AttributeKey': 'Username',
                'AttributeValue': username
            })
        
        print(f"   Searching from {start_time.strftime('%Y-%m-%d %H:%M')} to {end_time.strftime('%Y-%m-%d %H:%M')}")
        
        # Use paginator to handle large result sets
        paginator = cloudtrail.get_paginator('lookup_events')
        
        page_iterator = paginator.paginate(
            LookupAttributes=lookup_attributes,
            StartTime=start_time,
            EndTime=end_time,
            MaxItems=max_events
        )
        
        all_events = []
        
        for page in page_iterator:
            events = page.get('Events', [])
            all_events.extend(events)
            print(f"   Retrieved {len(all_events)} events so far...")
        
        print(f"✅ Retrieved {len(all_events)} CloudTrail events")
        return all_events
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'AccessDeniedException':
            print("❌ Access denied - need cloudtrail:LookupEvents permission")
        elif error_code == 'InvalidTimeRangeException':
            print("❌ Invalid time range - check start and end times")
        else:
            print(f"❌ CloudTrail API error: {error_code}")
        
        print("🔄 Falling back to mock data")
        return load_mock_cloudtrail_events()
        
    except Exception as e:
        print(f"❌ Unexpected error fetching CloudTrail events: {e}")
        print("🔄 Falling back to mock data")
        return load_mock_cloudtrail_events()

def load_mock_cloudtrail_events():
    """
    Generate sample CloudTrail events for demonstration.
    
    Returns:
    list: List of sample CloudTrail events
    """
    # Sample events representing common security-relevant activities
    mock_events = [
        {
            'EventTime': datetime.now() - timedelta(hours=2),
            'EventName': 'ConsoleLogin',
            'Username': 'admin-sarah',
            'SourceIPAddress': '203.0.113.10',
            'UserAgent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'CloudTrailEvent': json.dumps({
                'eventVersion': '1.05',
                'userIdentity': {
                    'type': 'IAMUser',
                    'principalId': 'AIDACKCEVSQ6C2EXAMPLE',
                    'arn': 'arn:aws:iam::123456789012:user/admin-sarah',
                    'accountId': '123456789012',
                    'userName': 'admin-sarah'
                },
                'eventTime': '2024-03-30T14:30:00Z',
                'eventSource': 'signin.amazonaws.com',
                'eventName': 'ConsoleLogin',
                'awsRegion': 'us-east-1',
                'sourceIPAddress': '203.0.113.10',
                'userAgent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'responseElements': {'ConsoleLogin': 'Success'},
                'additionalEventData': {
                    'LoginTo': 'https://console.aws.amazon.com/console/home',
                    'MobileVersion': 'No',
                    'MFAUsed': 'Yes'
                }
            })
        },
        {
            'EventTime': datetime.now() - timedelta(hours=1),
            'EventName': 'CreateUser',
            'Username': 'admin-sarah',
            'SourceIPAddress': '203.0.113.10',
            'UserAgent': 'aws-cli/2.0.0 Python/3.8.0',
            'CloudTrailEvent': json.dumps({
                'eventVersion': '1.05',
                'userIdentity': {
                    'type': 'IAMUser',
                    'principalId': 'AIDACKCEVSQ6C2EXAMPLE',
                    'arn': 'arn:aws:iam::123456789012:user/admin-sarah',
                    'accountId': '123456789012',
                    'userName': 'admin-sarah'
                },
                'eventTime': '2024-03-30T15:30:00Z',
                'eventSource': 'iam.amazonaws.com',
                'eventName': 'CreateUser',
                'awsRegion': 'us-east-1',
                'sourceIPAddress': '203.0.113.10',
                'userAgent': 'aws-cli/2.0.0 Python/3.8.0',
                'requestParameters': {
                    'userName': 'new-developer'
                },
                'responseElements': {
                    'user': {
                        'path': '/',
                        'userName': 'new-developer',
                        'userId': 'AIDACKCEVSQ6C2EXAMPLE2',
                        'arn': 'arn:aws:iam::123456789012:user/new-developer'
                    }
                }
            })
        },
        {
            'EventTime': datetime.now() - timedelta(minutes=30),
            'EventName': 'PutBucketPolicy',
            'Username': 'dev-john',
            'SourceIPAddress': '198.51.100.5',
            'UserAgent': 'aws-cli/2.0.0 Python/3.8.0',
            'CloudTrailEvent': json.dumps({
                'eventVersion': '1.05',
                'userIdentity': {
                    'type': 'IAMUser',
                    'principalId': 'AIDACKCEVSQ6C2EXAMPLE3',
                    'arn': 'arn:aws:iam::123456789012:user/dev-john',
                    'accountId': '123456789012',
                    'userName': 'dev-john'
                },
                'eventTime': '2024-03-30T16:00:00Z',
                'eventSource': 's3.amazonaws.com',
                'eventName': 'PutBucketPolicy',
                'awsRegion': 'us-east-1',
                'sourceIPAddress': '198.51.100.5',
                'userAgent': 'aws-cli/2.0.0 Python/3.8.0',
                'requestParameters': {
                    'bucketName': 'my-test-bucket',
                    'policy': '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":"*","Action":"s3:GetObject","Resource":"arn:aws:s3:::my-test-bucket/*"}]}'
                }
            })
        },
        {
            'EventTime': datetime.now() - timedelta(minutes=15),
            'EventName': 'ConsoleLogin',
            'Username': 'contractor-mike',
            'SourceIPAddress': '192.0.2.100',
            'UserAgent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'CloudTrailEvent': json.dumps({
                'eventVersion': '1.05',
                'userIdentity': {
                    'type': 'IAMUser',
                    'principalId': 'AIDACKCEVSQ6C2EXAMPLE4',
                    'arn': 'arn:aws:iam::123456789012:user/contractor-mike',
                    'accountId': '123456789012',
                    'userName': 'contractor-mike'
                },
                'eventTime': '2024-03-30T16:15:00Z',
                'eventSource': 'signin.amazonaws.com',
                'eventName': 'ConsoleLogin',
                'awsRegion': 'us-east-1',
                'sourceIPAddress': '192.0.2.100',
                'userAgent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                'responseElements': {'ConsoleLogin': 'Failure'},
                'errorCode': 'SigninFailure',
                'errorMessage': 'Failed authentication',
                'additionalEventData': {
                    'MFAUsed': 'No'
                }
            })
        },
        {
            'EventTime': datetime.now() - timedelta(minutes=5),
            'EventName': 'DeleteUser',
            'Username': 'admin-sarah',
            'SourceIPAddress': '203.0.113.10',
            'UserAgent': 'aws-cli/2.0.0 Python/3.8.0',
            'CloudTrailEvent': json.dumps({
                'eventVersion': '1.05',
                'userIdentity': {
                    'type': 'IAMUser',
                    'principalId': 'AIDACKCEVSQ6C2EXAMPLE',
                    'arn': 'arn:aws:iam::123456789012:user/admin-sarah',
                    'accountId': '123456789012',
                    'userName': 'admin-sarah'
                },
                'eventTime': '2024-03-30T16:25:00Z',
                'eventSource': 'iam.amazonaws.com',
                'eventName': 'DeleteUser',
                'awsRegion': 'us-east-1',
                'sourceIPAddress': '203.0.113.10',
                'userAgent': 'aws-cli/2.0.0 Python/3.8.0',
                'requestParameters': {
                    'userName': 'old-intern'
                }
            })
        }
    ]
    
    print(f"📁 Generated {len(mock_events)} sample CloudTrail events")
    return mock_events

def enrich_cloudtrail_events(events):
    """
    Enrich CloudTrail events with additional analysis fields.
    
    This function adds useful fields for GRC analysis like risk scores,
    event categories, and geographic information.
    
    Parameters:
    events (list): List of raw CloudTrail events
    
    Returns:
    list: List of enriched events with additional analysis fields
    """
    enriched_events = []
    
    for event in events:
        # Parse the CloudTrail event JSON if it exists
        event_details = {}
        if 'CloudTrailEvent' in event:
            try:
                event_details = json.loads(event['CloudTrailEvent'])
            except (json.JSONDecodeError, TypeError):
                event_details = {}
        
        # Extract key fields
        event_name = event.get('EventName', 'Unknown')
        username = event.get('Username', 'Unknown')
        source_ip = event.get('SourceIPAddress', 'Unknown')
        user_agent = event.get('UserAgent', 'Unknown')
        event_time = event.get('EventTime', datetime.now())
        
        # Categorize event type
        event_category = categorize_event(event_name)
        
        # Calculate risk score
        risk_score = calculate_event_risk_score(event_name, event_details)
        
        # Determine if IP is internal or external
        ip_classification = classify_ip_address(source_ip)
        
        # Check for suspicious patterns
        suspicious_indicators = detect_suspicious_patterns(event_details, source_ip, user_agent)
        
        # Create enriched event
        enriched_event = {
            'event_time': event_time,
            'event_name': event_name,
            'username': username,
            'source_ip': source_ip,
            'user_agent': user_agent,
            'event_category': event_category,
            'risk_score': risk_score,
            'ip_classification': ip_classification,
            'suspicious_indicators': suspicious_indicators,
            'raw_event': event_details
        }
        
        enriched_events.append(enriched_event)
    
    return enriched_events

def categorize_event(event_name):
    """
    Categorize CloudTrail events by type for analysis.
    
    Parameters:
    event_name (str): AWS API event name
    
    Returns:
    str: Event category
    """
    # GRC CONTEXT: Different event types have different security implications
    # Authentication events are critical for access monitoring
    # IAM events affect permissions and should be closely monitored
    
    authentication_events = ['ConsoleLogin', 'AssumeRole', 'GetSessionToken']
    iam_events = ['CreateUser', 'DeleteUser', 'AttachUserPolicy', 'CreateRole', 'PutRolePolicy']
    s3_events = ['CreateBucket', 'DeleteBucket', 'PutBucketPolicy', 'PutBucketAcl']
    network_events = ['CreateVpc', 'AuthorizeSecurityGroupIngress', 'CreateInternetGateway']
    
    if event_name in authentication_events:
        return 'Authentication'
    elif event_name in iam_events:
        return 'Identity Management'
    elif event_name in s3_events:
        return 'Data Access'
    elif event_name in network_events:
        return 'Network Security'
    else:
        return 'Other'

def calculate_event_risk_score(event_name, event_details):
    """
    Calculate a risk score for CloudTrail events.
    
    Parameters:
    event_name (str): AWS API event name
    event_details (dict): Parsed CloudTrail event details
    
    Returns:
    int: Risk score from 1-10 (higher = more risky)
    """
    # Base risk scores by event type
    high_risk_events = ['DeleteUser', 'CreateUser', 'PutBucketPolicy', 'AttachUserPolicy']
    medium_risk_events = ['ConsoleLogin', 'AssumeRole', 'CreateBucket']
    
    if event_name in high_risk_events:
        base_score = 7
    elif event_name in medium_risk_events:
        base_score = 4
    else:
        base_score = 2
    
    # Increase score for failed events
    if event_details.get('errorCode'):
        base_score += 2
    
    # Increase score for root user activities
    user_identity = event_details.get('userIdentity', {})
    if user_identity.get('type') == 'Root':
        base_score += 3
    
    # Increase score for unusual times (outside business hours)
    event_time_str = event_details.get('eventTime', '')
    if event_time_str:
        try:
            event_time = datetime.fromisoformat(event_time_str.replace('Z', '+00:00'))
            hour = event_time.hour
            # Consider 6 AM to 6 PM as business hours (UTC)
            if hour < 6 or hour > 18:
                base_score += 1
        except:
            pass
    
    # Cap at 10
    return min(base_score, 10)

def classify_ip_address(ip_address):
    """
    Classify IP addresses as internal, external, or cloud.
    
    Parameters:
    ip_address (str): Source IP address
    
    Returns:
    str: IP classification
    """
    if not ip_address or ip_address == 'Unknown':
        return 'Unknown'
    
    # Check for private IP ranges
    if (ip_address.startswith('10.') or 
        ip_address.startswith('192.168.') or 
        ip_address.startswith('172.')):
        return 'Internal'
    
    # Check for AWS service IPs (simplified)
    if ip_address.startswith('52.') or ip_address.startswith('54.'):
        return 'AWS Service'
    
    return 'External'

def detect_suspicious_patterns(event_details, source_ip, user_agent):
    """
    Detect suspicious patterns in CloudTrail events.
    
    Parameters:
    event_details (dict): Parsed CloudTrail event details
    source_ip (str): Source IP address
    user_agent (str): User agent string
    
    Returns:
    list: List of suspicious indicators found
    """
    indicators = []
    
    # Check for failed authentication
    if event_details.get('errorCode') == 'SigninFailure':
        indicators.append('Failed Authentication')
    
    # Check for root user activity
    user_identity = event_details.get('userIdentity', {})
    if user_identity.get('type') == 'Root':
        indicators.append('Root User Activity')
    
    # Check for unusual user agent
    if user_agent and ('bot' in user_agent.lower() or 'script' in user_agent.lower()):
        indicators.append('Automated Tool Usage')
    
    # Check for public S3 bucket policy
    request_params = event_details.get('requestParameters', {})
    if 'policy' in request_params:
        policy_str = request_params.get('policy', '')
        if '"Principal":"*"' in policy_str:
            indicators.append('Public S3 Policy')
    
    # Check for external IP with privileged actions
    if source_ip and not source_ip.startswith(('10.', '192.168.', '172.')):
        event_name = event_details.get('eventName', '')
        privileged_actions = ['CreateUser', 'DeleteUser', 'AttachUserPolicy', 'PutBucketPolicy']
        if event_name in privileged_actions:
            indicators.append('External IP Privileged Action')
    
    return indicators

def analyze_user_activity(events, username=None):
    """
    Analyze user activity patterns from CloudTrail events.
    
    Parameters:
    events (list): List of enriched CloudTrail events
    username (str): Specific user to analyze (optional)
    
    Returns:
    dict: User activity analysis
    """
    if username:
        user_events = [e for e in events if e['username'] == username]
        print(f"\n👤 Analyzing activity for user: {username}")
    else:
        user_events = events
        print(f"\n👥 Analyzing activity for all users")
    
    if not user_events:
        return {'message': 'No events found for analysis'}
    
    # Count events by user
    user_counts = Counter([e['username'] for e in user_events])
    
    # Count events by category
    category_counts = Counter([e['event_category'] for e in user_events])
    
    # Count events by risk score
    risk_distribution = Counter([e['risk_score'] for e in user_events])
    
    # Find high-risk events
    high_risk_events = [e for e in user_events if e['risk_score'] >= 7]
    
    # Find suspicious events
    suspicious_events = [e for e in user_events if e['suspicious_indicators']]
    
    # Calculate time span
    event_times = [e['event_time'] for e in user_events]
    if event_times:
        earliest = min(event_times)
        latest = max(event_times)
        time_span = latest - earliest
    else:
        time_span = timedelta(0)
    
    analysis = {
        'total_events': len(user_events),
        'unique_users': len(user_counts),
        'most_active_user': user_counts.most_common(1)[0] if user_counts else None,
        'event_categories': dict(category_counts),
        'risk_distribution': dict(risk_distribution),
        'high_risk_events': len(high_risk_events),
        'suspicious_events': len(suspicious_events),
        'time_span_hours': time_span.total_seconds() / 3600,
        'high_risk_details': high_risk_events[:5],  # First 5 high-risk events
        'suspicious_details': suspicious_events[:5]  # First 5 suspicious events
    }
    
    return analysis

def print_cloudtrail_analysis(events):
    """
    Print a comprehensive CloudTrail analysis report.
    
    Parameters:
    events (list): List of enriched CloudTrail events
    """
    if not events:
        print("✅ No CloudTrail events to analyze")
        return
    
    print(f"\n📊 CloudTrail Analysis Report")
    print("=" * 50)
    
    # Overall analysis
    analysis = analyze_user_activity(events)
    
    print(f"\n📈 OVERVIEW:")
    print(f"   Total events analyzed: {analysis['total_events']}")
    print(f"   Unique users: {analysis['unique_users']}")
    print(f"   Time span: {analysis['time_span_hours']:.1f} hours")
    print(f"   High-risk events: {analysis['high_risk_events']}")
    print(f"   Suspicious events: {analysis['suspicious_events']}")
    
    if analysis['most_active_user']:
        user, count = analysis['most_active_user']
        print(f"   Most active user: {user} ({count} events)")
    
    print(f"\n📊 EVENT CATEGORIES:")
    for category, count in analysis['event_categories'].items():
        print(f"   {category}: {count} events")
    
    print(f"\n⚠️  RISK DISTRIBUTION:")
    for risk_score in sorted(analysis['risk_distribution'].keys(), reverse=True):
        count = analysis['risk_distribution'][risk_score]
        risk_label = "HIGH" if risk_score >= 7 else "MEDIUM" if risk_score >= 4 else "LOW"
        print(f"   Risk {risk_score} ({risk_label}): {count} events")
    
    # Show high-risk events
    if analysis['high_risk_details']:
        print(f"\n🚨 HIGH-RISK EVENTS (showing first 5):")
        for i, event in enumerate(analysis['high_risk_details'], 1):
            print(f"   {i}. {event['event_name']} by {event['username']}")
            print(f"      Time: {event['event_time'].strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"      Source: {event['source_ip']} ({event['ip_classification']})")
            print(f"      Risk Score: {event['risk_score']}/10")
    
    # Show suspicious events
    if analysis['suspicious_details']:
        print(f"\n🔍 SUSPICIOUS EVENTS (showing first 5):")
        for i, event in enumerate(analysis['suspicious_details'], 1):
            print(f"   {i}. {event['event_name']} by {event['username']}")
            print(f"      Indicators: {', '.join(event['suspicious_indicators'])}")
            print(f"      Time: {event['event_time'].strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"      Source: {event['source_ip']}")

def demonstrate_cloudtrail_workflow():
    """
    Demonstrate a complete CloudTrail analysis workflow.
    """
    print("📋 CloudTrail Security Analysis Workflow")
    print("=" * 50)
    
    # Step 1: Create AWS session
    print("\n1. Creating AWS session...")
    session = create_aws_session()
    
    # Step 2: Fetch recent events
    print("\n2. Fetching recent CloudTrail events...")
    start_time = datetime.now() - timedelta(days=1)  # Last 24 hours
    events = fetch_cloudtrail_events(session, start_time=start_time, max_events=50)
    
    if not events:
        print("❌ No CloudTrail events retrieved")
        return
    
    # Step 3: Enrich events with analysis
    print("\n3. Enriching events with security analysis...")
    enriched_events = enrich_cloudtrail_events(events)
    
    # Step 4: Analyze patterns
    print("\n4. Analyzing security patterns...")
    print_cloudtrail_analysis(enriched_events)
    
    # Step 5: Generate recommendations
    print("\n5. Generating security recommendations...")
    analysis = analyze_user_activity(enriched_events)
    
    print(f"\n🎯 SECURITY RECOMMENDATIONS:")
    if analysis['high_risk_events'] > 0:
        print(f"   🚨 URGENT: Investigate {analysis['high_risk_events']} high-risk events")
    if analysis['suspicious_events'] > 0:
        print(f"   🔍 REVIEW: Analyze {analysis['suspicious_events']} suspicious activities")
    if analysis['high_risk_events'] == 0 and analysis['suspicious_events'] == 0:
        print("   ✅ No immediate security concerns identified")
    
    # Additional recommendations based on patterns
    categories = analysis['event_categories']
    if categories.get('Identity Management', 0) > 5:
        print("   📋 Consider reviewing recent IAM changes for compliance")
    if categories.get('Authentication', 0) > 10:
        print("   🔐 High authentication activity - monitor for brute force attempts")

def main():
    """
    Main function demonstrating CloudTrail analysis.
    """
    print("📋 CloudTrail Event Analysis for GRC")
    print("=" * 40)
    
    # Run the complete workflow
    demonstrate_cloudtrail_workflow()
    
    print("\n✅ Lesson 5 Complete!")
    print("💡 Key Takeaway: CloudTrail provides the audit trail for all AWS activity.")
    print("   Use it for security monitoring, compliance auditing, and incident investigation.")

"""
CHALLENGE:
1. Create a function called detect_privilege_escalation() that:
   - Analyzes CloudTrail events for privilege escalation patterns
   - Identifies users who gained new permissions recently
   - Flags unusual permission changes or role assumptions
   - Generates alerts for potential security incidents

2. Add a function called generate_compliance_audit_trail() that:
   - Extracts events relevant to specific compliance frameworks
   - Maps events to compliance controls (SOC 2, PCI DSS, etc.)
   - Generates evidence packages for auditors
   - Identifies gaps in audit logging coverage

3. Create a function called analyze_geographic_patterns() that:
   - Maps source IP addresses to geographic locations
   - Identifies unusual login locations for users
   - Flags impossible travel scenarios (user in two distant locations)
   - Generates geographic risk assessments

4. BONUS: Add machine learning-based anomaly detection to identify
   unusual user behavior patterns based on historical CloudTrail data.
"""

if __name__ == "__main__":
    main()
