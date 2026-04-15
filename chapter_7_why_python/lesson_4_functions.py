"""
Lesson 4: Functions for GRC Automation

LEARNING OBJECTIVE:
Learn to create reusable functions that encapsulate GRC logic.
Understand parameters, return values, and documentation best practices.

GRC CONNECTION:
Functions are like reusable checklists. Instead of writing the same
compliance check code repeatedly, we create a function once and
call it for every resource we need to check.

MOCK DATA:
We'll create functions that work with our sample AWS resource data.
"""

def check_encryption(bucket_data):
    """
    Check if an S3 bucket has server-side encryption enabled.
    
    This function is like a reusable compliance checklist that we can
    apply to any S3 bucket to determine if it meets encryption requirements.
    
    Parameters:
    bucket_data (dict): Dictionary containing bucket configuration
    
    Returns:
    bool: True if encrypted, False if not encrypted
    """
    # GRC CONTEXT: Encryption at rest is a fundamental security control
    # This function standardizes how we check encryption across all buckets
    
    # Check if the bucket has ServerSideEncryptionConfiguration
    if "ServerSideEncryptionConfiguration" in bucket_data:
        # If the key exists, encryption is enabled
        return True
    else:
        # If the key is missing, encryption is not enabled
        return False

def check_mfa_enabled(user_data):
    """
    Check if an IAM user has Multi-Factor Authentication enabled.
    
    MFA is a critical security control that prevents account compromise
    even if passwords are stolen.
    
    Parameters:
    user_data (dict): Dictionary containing IAM user information
    
    Returns:
    bool: True if MFA enabled, False if not enabled
    """
    # GRC CONTEXT: MFA is required by most compliance frameworks
    # This function provides consistent MFA checking logic
    
    # Check if user has MFA devices configured
    mfa_devices = user_data.get("MFADevices", [])  # get() returns [] if key doesn't exist
    
    # If the user has any MFA devices, MFA is enabled
    if len(mfa_devices) > 0:
        return True
    else:
        return False

def parse_finding(finding_dict):
    """
    Extract key information from a Security Hub finding.
    
    Security Hub findings contain lots of nested data. This function
    extracts the most important fields for compliance reporting.
    
    Parameters:
    finding_dict (dict): Raw Security Hub finding from AWS API
    
    Returns:
    dict: Simplified finding with key fields extracted
    """
    # GRC CONTEXT: Security Hub findings are complex JSON objects
    # This function standardizes how we extract the data we need for reports
    
    # Extract the resource ARN (first resource if multiple)
    resources = finding_dict.get("Resources", [])
    if resources:
        resource_arn = resources[0].get("Id", "Unknown")
        resource_type = resources[0].get("Type", "Unknown")
    else:
        resource_arn = "Unknown"
        resource_type = "Unknown"
    
    # Extract severity information
    severity_info = finding_dict.get("Severity", {})
    severity_label = severity_info.get("Label", "UNKNOWN")
    
    # Extract compliance status
    compliance_info = finding_dict.get("Compliance", {})
    compliance_status = compliance_info.get("Status", "UNKNOWN")
    
    # Create simplified finding dictionary
    simplified_finding = {
        "finding_id": finding_dict.get("Id", "Unknown"),
        "title": finding_dict.get("Title", "Unknown"),
        "severity": severity_label,
        "compliance_status": compliance_status,
        "resource_arn": resource_arn,
        "resource_type": resource_type,
        "created_date": finding_dict.get("CreatedAt", "Unknown")
    }
    
    return simplified_finding

def calculate_risk_score(severity, days_open, confidence=1.0):
    """
    Calculate a numerical risk score for prioritizing findings.
    
    This function converts qualitative risk factors into a quantitative
    score that helps prioritize remediation efforts.
    
    Parameters:
    severity (str): Severity level ("CRITICAL", "HIGH", "MEDIUM", "LOW")
    days_open (int): Number of days the finding has been open
    confidence (float): Confidence in the finding (0.0 to 1.0)
    
    Returns:
    float: Risk score (higher = more urgent)
    """
    # GRC CONTEXT: We need to prioritize hundreds of findings
    # This function provides consistent risk scoring logic
    
    # Convert severity to base points
    severity_points = {
        "CRITICAL": 10,
        "HIGH": 7,
        "MEDIUM": 4,
        "LOW": 2
    }
    
    # Get base points for this severity (default to 1 if unknown)
    base_points = severity_points.get(severity.upper(), 1)
    
    # Add urgency based on how long it's been open
    # Each day adds a small amount to the score
    urgency_points = days_open * 0.1
    
    # Calculate final score and apply confidence factor
    raw_score = base_points + urgency_points
    final_score = raw_score * confidence
    
    return round(final_score, 2)  # Round to 2 decimal places

def generate_compliance_summary(findings_list):
    """
    Generate a summary report from a list of findings.
    
    This function takes raw findings data and produces executive-level
    summary statistics for compliance reporting.
    
    Parameters:
    findings_list (list): List of finding dictionaries
    
    Returns:
    dict: Summary statistics for executive reporting
    """
    # GRC CONTEXT: Executives need high-level summaries, not detailed findings
    # This function transforms technical data into business metrics
    
    # Initialize counters
    total_findings = len(findings_list)
    severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    compliance_counts = {"FAILED": 0, "PASSED": 0, "WARNING": 0}
    
    # Process each finding
    for finding in findings_list:
        # Count by severity
        severity = finding.get("severity", "UNKNOWN")
        if severity in severity_counts:
            severity_counts[severity] += 1
        
        # Count by compliance status
        compliance = finding.get("compliance_status", "UNKNOWN")
        if compliance in compliance_counts:
            compliance_counts[compliance] += 1
    
    # Calculate percentages
    if total_findings > 0:
        critical_percentage = (severity_counts["CRITICAL"] / total_findings) * 100
        failed_percentage = (compliance_counts["FAILED"] / total_findings) * 100
    else:
        critical_percentage = 0
        failed_percentage = 0
    
    # Create summary dictionary
    summary = {
        "total_findings": total_findings,
        "severity_breakdown": severity_counts,
        "compliance_breakdown": compliance_counts,
        "critical_percentage": round(critical_percentage, 1),
        "failed_percentage": round(failed_percentage, 1),
        "requires_immediate_attention": severity_counts["CRITICAL"] + severity_counts["HIGH"]
    }
    
    return summary

def demonstrate_function_usage():
    """
    Demonstrate how to use our GRC functions with sample data.
    """
    print("=== DEMONSTRATING GRC FUNCTIONS ===")
    
    # Sample S3 bucket data
    encrypted_bucket = {
        "Name": "prod-financial-reports",
        "ServerSideEncryptionConfiguration": {
            "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]
        }
    }
    
    unencrypted_bucket = {
        "Name": "temp-uploads-unencrypted"
        # Note: No ServerSideEncryptionConfiguration key
    }
    
    # Test encryption checking function
    print("Testing check_encryption() function:")
    print(f"  {encrypted_bucket['Name']}: {check_encryption(encrypted_bucket)}")
    print(f"  {unencrypted_bucket['Name']}: {check_encryption(unencrypted_bucket)}")
    print()
    
    # Sample IAM user data
    mfa_user = {
        "UserName": "admin-sarah",
        "MFADevices": [
            {"SerialNumber": "arn:aws:iam::123456789012:mfa/admin-sarah"}
        ]
    }
    
    no_mfa_user = {
        "UserName": "dev-john",
        "MFADevices": []  # Empty list means no MFA devices
    }
    
    # Test MFA checking function
    print("Testing check_mfa_enabled() function:")
    print(f"  {mfa_user['UserName']}: {check_mfa_enabled(mfa_user)}")
    print(f"  {no_mfa_user['UserName']}: {check_mfa_enabled(no_mfa_user)}")
    print()
    
    # Sample Security Hub finding
    sample_finding = {
        "Id": "arn:aws:securityhub:us-east-1:123456789012:subscription/aws-foundational-security-best-practices/v/1.0.0/S3.4/finding/12345",
        "Title": "S3.4 S3 bucket should have server-side encryption enabled",
        "Severity": {"Label": "HIGH"},
        "Compliance": {"Status": "FAILED"},
        "Resources": [{"Id": "arn:aws:s3:::temp-uploads", "Type": "AwsS3Bucket"}],
        "CreatedAt": "2024-03-25T10:30:00.000Z"
    }
    
    # Test finding parsing function
    print("Testing parse_finding() function:")
    parsed = parse_finding(sample_finding)
    for key, value in parsed.items():
        print(f"  {key}: {value}")
    print()
    
    # Test risk scoring function
    print("Testing calculate_risk_score() function:")
    score1 = calculate_risk_score("CRITICAL", 30, 0.9)
    score2 = calculate_risk_score("HIGH", 5, 1.0)
    score3 = calculate_risk_score("MEDIUM", 60, 0.8)
    
    print(f"  CRITICAL finding, 30 days old, 90% confidence: {score1}")
    print(f"  HIGH finding, 5 days old, 100% confidence: {score2}")
    print(f"  MEDIUM finding, 60 days old, 80% confidence: {score3}")
    print()

def demonstrate_compliance_reporting():
    """
    Show how functions work together to create compliance reports.
    """
    print("=== COMPLIANCE REPORTING WORKFLOW ===")
    
    # Sample findings data (simplified)
    raw_findings = [
        {"severity": "CRITICAL", "compliance_status": "FAILED", "title": "Root account without MFA"},
        {"severity": "HIGH", "compliance_status": "FAILED", "title": "S3 bucket not encrypted"},
        {"severity": "HIGH", "compliance_status": "FAILED", "title": "Security group allows SSH from internet"},
        {"severity": "MEDIUM", "compliance_status": "FAILED", "title": "IAM user with old access keys"},
        {"severity": "MEDIUM", "compliance_status": "WARNING", "title": "CloudTrail not in all regions"},
        {"severity": "LOW", "compliance_status": "PASSED", "title": "VPC Flow Logs enabled"}
    ]
    
    # Generate summary using our function
    summary = generate_compliance_summary(raw_findings)
    
    # Print executive summary
    print("Executive Compliance Summary:")
    print(f"  Total findings: {summary['total_findings']}")
    print(f"  Critical/High priority: {summary['requires_immediate_attention']}")
    print(f"  Percentage critical: {summary['critical_percentage']}%")
    print(f"  Percentage failed: {summary['failed_percentage']}%")
    print()
    
    print("Severity Breakdown:")
    for severity, count in summary['severity_breakdown'].items():
        print(f"  {severity}: {count}")
    print()
    
    print("Compliance Status Breakdown:")
    for status, count in summary['compliance_breakdown'].items():
        print(f"  {status}: {count}")

def main():
    """
    Main function that demonstrates all our GRC functions.
    """
    print("🔧 Learning Functions for GRC Automation\n")
    
    # Demonstrate individual functions
    demonstrate_function_usage()
    
    # Show how functions work together
    demonstrate_compliance_reporting()
    
    print("✅ Lesson 4 Complete!")
    print("💡 Key Takeaway: Functions make your code reusable and maintainable.")
    print("   Write once, use everywhere - the key to scaling GRC automation.")

"""
CHALLENGE:
1. Create a function called assess_iam_user_risk() that takes a user dictionary
   with these fields: username, mfa_enabled, last_login_days, policy_count
   
2. The function should:
   - Return a risk level: "LOW", "MEDIUM", "HIGH", or "CRITICAL"
   - Use this logic:
     * CRITICAL: No MFA AND last login < 30 days
     * HIGH: No MFA OR last login > 180 days OR policy_count > 5
     * MEDIUM: last login > 90 days OR policy_count > 2
     * LOW: Everything else

3. Create a function called generate_iam_report() that:
   - Takes a list of user dictionaries
   - Uses assess_iam_user_risk() for each user
   - Returns a summary with counts of each risk level
   - Identifies users needing immediate attention (HIGH/CRITICAL)

4. Test your functions with at least 5 sample users with different risk profiles.

5. BONUS: Add a function that calculates the percentage of users in each risk category.
"""

if __name__ == "__main__":
    main()
