"""
Lesson 3: Fetching Security Hub Findings

LEARNING OBJECTIVE:
Learn to retrieve and process Security Hub findings using boto3.
Understand pagination, filtering, and error handling for large datasets.

GRC CONNECTION:
Security Hub is AWS's central security dashboard. It aggregates findings
from 20+ security services and third-party tools. For GRC engineers,
it's the primary source of security compliance data.

MOCK DATA:
Uses sample_findings.json when AWS credentials aren't available.
"""

import boto3  # AWS SDK
import json   # For handling JSON data
import os     # For file operations
from datetime import datetime, timedelta  # For date filtering
from botocore.exceptions import ClientError, NoCredentialsError

def create_aws_session(region_name='us-east-1'):
    """
    Create an AWS session with error handling.
    
    Returns the session from lesson 2, but simplified for this lesson.
    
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

def fetch_securityhub_failures(session, severity_filter=None, max_findings=100):
    """
    Fetch failed compliance findings from Security Hub.
    
    This is the core function for GRC automation - it retrieves all the
    security issues that need attention and remediation.
    
    Parameters:
    session (boto3.Session): Authenticated AWS session
    severity_filter (list): List of severity levels to include (e.g., ['HIGH', 'CRITICAL'])
    max_findings (int): Maximum number of findings to retrieve
    
    Returns:
    list: List of Security Hub findings, or empty list if error
    """
    # GRC CONTEXT: Security Hub findings are the foundation of compliance reporting
    # We filter for FAILED findings because those represent actual violations
    
    if not session:
        print("❌ No AWS session available - using mock data")
        return load_mock_findings()
    
    try:
        # Create Security Hub client
        securityhub = session.client('securityhub')
        
        print("🔍 Fetching Security Hub findings...")
        
        # Build filters for the API call
        filters = {
            'ComplianceStatus': [
                {
                    'Value': 'FAILED',
                    'Comparison': 'EQUALS'
                }
            ]
        }
        
        # Add severity filter if specified
        if severity_filter:
            filters['SeverityLabel'] = [
                {
                    'Value': severity,
                    'Comparison': 'EQUALS'
                } for severity in severity_filter
            ]
        
        # Use paginator to handle large result sets
        # GRC CONTEXT: Large AWS environments can have thousands of findings
        # Pagination ensures we don't miss any and don't hit API limits
        paginator = securityhub.get_paginator('get_findings')
        
        all_findings = []
        findings_processed = 0
        
        # Iterate through all pages of results
        for page in paginator.paginate(Filters=filters, MaxItems=max_findings):
            page_findings = page.get('Findings', [])
            all_findings.extend(page_findings)
            findings_processed += len(page_findings)
            
            print(f"   Retrieved {findings_processed} findings so far...")
            
            # Stop if we've reached our limit
            if findings_processed >= max_findings:
                break
        
        print(f"✅ Retrieved {len(all_findings)} Security Hub findings")
        return all_findings
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'InvalidAccessException':
            print("❌ Security Hub is not enabled in this region")
            print("   Enable Security Hub in the AWS console first")
        elif error_code == 'AccessDeniedException':
            print("❌ Access denied - need securityhub:GetFindings permission")
        else:
            print(f"❌ Security Hub API error: {error_code}")
        
        print("🔄 Falling back to mock data")
        return load_mock_findings()
        
    except Exception as e:
        print(f"❌ Unexpected error fetching findings: {e}")
        print("🔄 Falling back to mock data")
        return load_mock_findings()

def load_mock_findings():
    """
    Load sample Security Hub findings from mock data file.
    
    This function ensures all lessons work even without AWS credentials.
    
    Returns:
    list: List of sample Security Hub findings
    """
    try:
        mock_file_path = "../mock_data/sample_findings.json"
        
        if not os.path.exists(mock_file_path):
            print(f"❌ Mock data file not found: {mock_file_path}")
            return []
        
        with open(mock_file_path, 'r') as file:
            findings = json.load(file)
            print(f"📁 Loaded {len(findings)} sample findings from mock data")
            return findings
            
    except Exception as e:
        print(f"❌ Error loading mock data: {e}")
        return []

def filter_findings_by_date(findings, days_back=30):
    """
    Filter findings to only include recent ones.
    
    GRC teams often focus on recent findings for weekly/monthly reports.
    
    Parameters:
    findings (list): List of Security Hub findings
    days_back (int): Number of days to look back
    
    Returns:
    list: Filtered list of recent findings
    """
    # Calculate cutoff date
    cutoff_date = datetime.now() - timedelta(days=days_back)
    
    recent_findings = []
    
    for finding in findings:
        # Parse the creation date from the finding
        created_at_str = finding.get('CreatedAt', '')
        
        try:
            # Handle different date formats
            if created_at_str.endswith('Z'):
                # Remove 'Z' and parse as UTC
                created_at_str = created_at_str[:-1] + '+00:00'
            
            created_at = datetime.fromisoformat(created_at_str.replace('Z', '+00:00'))
            
            # Remove timezone info for comparison (both should be UTC)
            created_at = created_at.replace(tzinfo=None)
            
            if created_at >= cutoff_date:
                recent_findings.append(finding)
                
        except (ValueError, TypeError):
            # If we can't parse the date, include the finding to be safe
            recent_findings.append(finding)
    
    print(f"📅 Filtered to {len(recent_findings)} findings from last {days_back} days")
    return recent_findings

def categorize_findings_by_severity(findings):
    """
    Group findings by severity level for reporting.
    
    Executives want to know: "How many CRITICAL findings do we have?"
    This function provides those summary statistics.
    
    Parameters:
    findings (list): List of Security Hub findings
    
    Returns:
    dict: Dictionary with severity levels as keys, findings lists as values
    """
    # Initialize categories
    categories = {
        'CRITICAL': [],
        'HIGH': [],
        'MEDIUM': [],
        'LOW': [],
        'INFORMATIONAL': [],
        'UNKNOWN': []
    }
    
    # Categorize each finding
    for finding in findings:
        severity_info = finding.get('Severity', {})
        severity_label = severity_info.get('Label', 'UNKNOWN').upper()
        
        # Add to appropriate category
        if severity_label in categories:
            categories[severity_label].append(finding)
        else:
            categories['UNKNOWN'].append(finding)
    
    # Print summary
    print("\n📊 Findings by Severity:")
    for severity, finding_list in categories.items():
        if finding_list:  # Only show categories with findings
            print(f"   {severity}: {len(finding_list)} findings")
    
    return categories

def extract_finding_details(finding):
    """
    Extract key information from a Security Hub finding.
    
    Security Hub findings contain lots of nested data. This function
    extracts the most important fields for GRC reporting.
    
    Parameters:
    finding (dict): Raw Security Hub finding
    
    Returns:
    dict: Simplified finding with key details
    """
    # Extract basic information
    finding_id = finding.get('Id', 'Unknown')
    title = finding.get('Title', 'Unknown')
    description = finding.get('Description', 'No description')
    
    # Extract severity
    severity_info = finding.get('Severity', {})
    severity_label = severity_info.get('Label', 'UNKNOWN')
    severity_score = severity_info.get('Normalized', 0)
    
    # Extract compliance status
    compliance_info = finding.get('Compliance', {})
    compliance_status = compliance_info.get('Status', 'UNKNOWN')
    
    # Extract resource information
    resources = finding.get('Resources', [])
    resource_info = []
    
    for resource in resources:
        resource_info.append({
            'id': resource.get('Id', 'Unknown'),
            'type': resource.get('Type', 'Unknown'),
            'region': resource.get('Region', 'Unknown')
        })
    
    # Extract dates
    created_at = finding.get('CreatedAt', 'Unknown')
    updated_at = finding.get('UpdatedAt', 'Unknown')
    
    # Extract workflow status
    workflow_info = finding.get('Workflow', {})
    workflow_status = workflow_info.get('Status', 'NEW')
    
    return {
        'finding_id': finding_id,
        'title': title,
        'description': description,
        'severity_label': severity_label,
        'severity_score': severity_score,
        'compliance_status': compliance_status,
        'resources': resource_info,
        'created_at': created_at,
        'updated_at': updated_at,
        'workflow_status': workflow_status
    }

def print_findings_summary(findings):
    """
    Print a formatted summary of Security Hub findings.
    
    This creates a readable report that GRC teams can review and act upon.
    
    Parameters:
    findings (list): List of Security Hub findings
    """
    if not findings:
        print("✅ No findings to display")
        return
    
    print(f"\n📋 Security Hub Findings Summary ({len(findings)} total)")
    print("=" * 60)
    
    # Show first 5 findings in detail
    for i, finding in enumerate(findings[:5], 1):
        details = extract_finding_details(finding)
        
        print(f"\n{i}. {details['title']}")
        print(f"   Severity: {details['severity_label']} (Score: {details['severity_score']})")
        print(f"   Status: {details['compliance_status']}")
        print(f"   Workflow: {details['workflow_status']}")
        
        # Show affected resources
        if details['resources']:
            resource = details['resources'][0]  # Show first resource
            resource_name = resource['id'].split(':')[-1] if ':' in resource['id'] else resource['id']
            print(f"   Resource: {resource_name} ({resource['type']})")
        
        print(f"   Created: {details['created_at']}")
    
    # If there are more findings, show count
    if len(findings) > 5:
        print(f"\n... and {len(findings) - 5} more findings")
        print("   Use categorize_findings_by_severity() for full breakdown")

def demonstrate_security_hub_workflow():
    """
    Demonstrate a complete Security Hub data retrieval workflow.
    """
    print("🔍 Security Hub Findings Retrieval Workflow")
    print("=" * 50)
    
    # Step 1: Create AWS session
    print("\n1. Creating AWS session...")
    session = create_aws_session()
    
    # Step 2: Fetch findings
    print("\n2. Fetching Security Hub findings...")
    # Focus on HIGH and CRITICAL findings for this demo
    findings = fetch_securityhub_failures(
        session, 
        severity_filter=['HIGH', 'CRITICAL'], 
        max_findings=50
    )
    
    if not findings:
        print("❌ No findings retrieved")
        return
    
    # Step 3: Filter recent findings
    print("\n3. Filtering recent findings...")
    recent_findings = filter_findings_by_date(findings, days_back=30)
    
    # Step 4: Categorize by severity
    print("\n4. Categorizing findings...")
    categorized = categorize_findings_by_severity(recent_findings)
    
    # Step 5: Display summary
    print("\n5. Displaying findings summary...")
    print_findings_summary(recent_findings)
    
    # Step 6: Generate action items
    print("\n6. Generating action items...")
    critical_count = len(categorized.get('CRITICAL', []))
    high_count = len(categorized.get('HIGH', []))
    
    print(f"\n🎯 ACTION ITEMS:")
    if critical_count > 0:
        print(f"   🚨 URGENT: {critical_count} CRITICAL findings require immediate attention")
    if high_count > 0:
        print(f"   ⚠️  HIGH: {high_count} HIGH severity findings need remediation")
    if critical_count == 0 and high_count == 0:
        print(f"   ✅ No high-priority findings - maintain current security posture")

def main():
    """
    Main function demonstrating Security Hub integration.
    """
    print("🛡️  Security Hub Findings Retrieval")
    print("=" * 40)
    
    # Run the complete workflow
    demonstrate_security_hub_workflow()
    
    print("\n✅ Lesson 3 Complete!")
    print("💡 Key Takeaway: Security Hub is your central source for compliance findings.")
    print("   Use filters and pagination to efficiently process large datasets.")

"""
CHALLENGE:
1. Create a function called fetch_findings_by_standard() that:
   - Takes a compliance standard name (e.g., "aws-foundational-security-best-practices")
   - Filters findings to only that standard
   - Returns findings grouped by control ID (e.g., S3.4, IAM.2)

2. Add a function called calculate_finding_age() that:
   - Takes a finding and calculates how many days it's been open
   - Adds an "age_days" field to each finding
   - Identifies findings that violate SLA (e.g., CRITICAL > 1 day, HIGH > 7 days)

3. Create a function called generate_executive_dashboard() that:
   - Takes a list of findings
   - Calculates key metrics (total findings, avg severity, trend over time)
   - Returns a dictionary suitable for creating charts/graphs

4. BONUS: Add support for fetching findings from multiple AWS regions
   and combining them into a single report.
"""

if __name__ == "__main__":
    main()
