"""
Lesson 3: Control Flow for GRC Automation

LEARNING OBJECTIVE:
Learn if/elif/else statements, for loops, and while loops through
GRC compliance scenarios. Understand how to make decisions and
repeat tasks in your Python programs.

GRC CONNECTION:
Control flow is the heart of automation. Every compliance check
involves decisions: "If this resource is unencrypted, then flag it."
Loops let us check thousands of resources efficiently.

MOCK DATA:
We'll use sample Security Hub findings and resource configurations
to demonstrate real compliance logic.
"""

def demonstrate_if_statements():
    """
    if/elif/else statements let us make decisions based on conditions
    Think of them as automated decision trees for compliance checks
    """
    print("=== IF/ELIF/ELSE STATEMENTS ===")
    
    # Sample S3 bucket encryption status
    bucket_name = "prod-customer-data"
    encryption_enabled = False  # This bucket is not encrypted!
    
    # GRC CONTEXT: Every compliance check is a series of if/then decisions
    # "IF the bucket is encrypted, THEN it's compliant, ELSE it's a finding"
    
    if encryption_enabled:
        # This code runs only if encryption_enabled is True
        print(f"✅ {bucket_name}: Compliant - encryption enabled")
        compliance_status = "PASS"
    else:
        # This code runs if encryption_enabled is False
        print(f"❌ {bucket_name}: Non-compliant - encryption missing")
        compliance_status = "FAIL"
    
    print(f"Final status: {compliance_status}")
    print()
    
    # More complex example with multiple conditions
    mfa_enabled = True
    password_age_days = 45
    last_login_days = 120
    
    print("IAM User Compliance Check:")
    
    # elif means "else if" - check multiple conditions in order
    if not mfa_enabled:
        # Most critical issue - no MFA
        risk_level = "CRITICAL"
        print("❌ CRITICAL: MFA not enabled")
    elif password_age_days > 90:
        # Second priority - old password
        risk_level = "HIGH"
        print("⚠️  HIGH: Password older than 90 days")
    elif last_login_days > 90:
        # Third priority - inactive account
        risk_level = "MEDIUM"
        print("⚠️  MEDIUM: Account inactive for 90+ days")
    else:
        # All checks passed
        risk_level = "LOW"
        print("✅ LOW: Account meets security requirements")
    
    print(f"Risk level: {risk_level}")
    print()

def demonstrate_for_loops_with_lists():
    """
    for loops let us repeat actions for each item in a collection
    Perfect for checking multiple resources at once
    """
    print("=== FOR LOOPS WITH LISTS ===")
    
    # List of Security Hub findings (simplified)
    # In real life, this would come from the AWS API
    findings = [
        "S3.4: Bucket 'temp-uploads' not encrypted",
        "IAM.2: User 'john-dev' has direct policy attachment",
        "EC2.2: Security group allows 0.0.0.0/0 on port 22",
        "RDS.3: Database 'prod-db' not encrypted"
    ]
    
    print("Processing Security Hub findings:")
    
    # GRC CONTEXT: We often need to process hundreds or thousands of findings
    # A for loop lets us apply the same logic to each one
    
    finding_count = 0  # Counter to track how many we've processed
    
    for finding in findings:
        # This code runs once for each item in the findings list
        # 'finding' is the variable that holds the current item
        finding_count += 1  # Increment counter (same as: finding_count = finding_count + 1)
        
        print(f"  {finding_count}. {finding}")
        
        # We can make decisions inside loops too
        if "not encrypted" in finding:
            print("     🔒 Encryption remediation required")
        elif "0.0.0.0/0" in finding:
            print("     🌐 Network security issue - restrict access")
        else:
            print("     📋 Review and remediate as needed")
    
    print(f"Total findings processed: {finding_count}")
    print()

def demonstrate_for_loops_with_dictionaries():
    """
    Dictionaries store key-value pairs, like a lookup table
    Perfect for resource properties and tags
    """
    print("=== FOR LOOPS WITH DICTIONARIES ===")
    
    # Dictionary of S3 bucket tags (key-value pairs)
    # GRC CONTEXT: AWS tags are critical for compliance and cost tracking
    bucket_tags = {
        "Environment": "Production",
        "Owner": "DataTeam",
        "DataClassification": "Confidential",
        "BackupRequired": "Yes",
        "ComplianceScope": "SOX"
    }
    
    print("Analyzing bucket tags for compliance:")
    
    # Loop through dictionary items (key-value pairs)
    for tag_key, tag_value in bucket_tags.items():
        # tag_key is the name (like "Environment")
        # tag_value is the value (like "Production")
        print(f"  {tag_key}: {tag_value}")
        
        # Check for required compliance tags
        if tag_key == "DataClassification" and tag_value in ["Confidential", "Restricted"]:
            print("     ✅ Data classification properly set")
        elif tag_key == "Owner" and tag_value:
            print("     ✅ Owner identified for accountability")
        elif tag_key == "ComplianceScope":
            print(f"     📋 Subject to {tag_value} compliance requirements")
    
    # Check for missing required tags
    required_tags = ["Environment", "Owner", "DataClassification"]
    missing_tags = []
    
    for required_tag in required_tags:
        if required_tag not in bucket_tags:
            missing_tags.append(required_tag)
    
    if missing_tags:
        print(f"❌ Missing required tags: {missing_tags}")
    else:
        print("✅ All required tags present")
    
    print()

def demonstrate_while_loops():
    """
    while loops repeat as long as a condition is True
    Useful for retry logic and processing until completion
    """
    print("=== WHILE LOOPS ===")
    
    # Simulate API retry logic (common in AWS automation)
    # GRC CONTEXT: AWS APIs sometimes fail due to rate limits or temporary issues
    # We need retry logic to make our scripts robust
    
    api_call_attempts = 0
    max_attempts = 3
    api_success = False
    
    print("Attempting to fetch Security Hub findings...")
    
    while api_call_attempts < max_attempts and not api_success:
        api_call_attempts += 1  # Increment attempt counter
        
        print(f"  Attempt {api_call_attempts}/{max_attempts}")
        
        # Simulate API call (in real life, this would be boto3 code)
        # Let's pretend it succeeds on the 2nd attempt
        if api_call_attempts >= 2:
            api_success = True
            print("  ✅ API call successful!")
        else:
            print("  ❌ API call failed - retrying...")
    
    # Check final result
    if api_success:
        print("Successfully retrieved findings data")
    else:
        print("❌ Failed to retrieve data after all attempts")
    
    print()

def demonstrate_break_and_continue():
    """
    break and continue give us more control inside loops
    break = exit the loop immediately
    continue = skip to the next iteration
    """
    print("=== BREAK AND CONTINUE ===")
    
    # Sample list of IAM users to check
    iam_users = [
        {"username": "admin-sarah", "mfa_enabled": True, "last_login": 5},
        {"username": "dev-john", "mfa_enabled": False, "last_login": 2},
        {"username": "contractor-mike", "mfa_enabled": True, "last_login": 180},
        {"username": "service-account", "mfa_enabled": False, "last_login": 1},
        {"username": "old-intern", "mfa_enabled": False, "last_login": 365}
    ]
    
    print("Checking IAM users for compliance issues:")
    
    critical_issues_found = 0
    
    for user in iam_users:
        username = user["username"]
        mfa_enabled = user["mfa_enabled"]
        last_login = user["last_login"]
        
        # Skip service accounts (they don't need MFA)
        if "service" in username:
            print(f"  {username}: Skipping service account")
            continue  # Skip to next user immediately
        
        # Check for critical compliance issues
        if not mfa_enabled and last_login <= 7:
            # Active user without MFA is critical
            print(f"  {username}: ❌ CRITICAL - Active user without MFA!")
            critical_issues_found += 1
            
            # If we find 2 critical issues, stop checking (emergency response)
            if critical_issues_found >= 2:
                print("  🚨 Multiple critical issues found - stopping scan for immediate response")
                break  # Exit the loop immediately
        
        elif not mfa_enabled:
            print(f"  {username}: ⚠️  WARNING - MFA not enabled")
        elif last_login > 90:
            print(f"  {username}: 📋 INFO - Inactive account ({last_login} days)")
        else:
            print(f"  {username}: ✅ Compliant")
    
    print(f"Critical issues requiring immediate attention: {critical_issues_found}")
    print()

def grc_scenario_port_scanner():
    """
    Real GRC scenario: Check security groups for dangerous open ports
    """
    print("=== GRC SCENARIO: SECURITY GROUP AUDIT ===")
    
    # Sample security group rules
    # GRC CONTEXT: Open ports to the internet (0.0.0.0/0) are major security risks
    security_group_rules = [
        {"port": 80, "protocol": "TCP", "source": "0.0.0.0/0", "description": "HTTP"},
        {"port": 443, "protocol": "TCP", "source": "0.0.0.0/0", "description": "HTTPS"},
        {"port": 22, "protocol": "TCP", "source": "0.0.0.0/0", "description": "SSH"},
        {"port": 3389, "protocol": "TCP", "source": "10.0.0.0/16", "description": "RDP"},
        {"port": 1433, "protocol": "TCP", "source": "0.0.0.0/0", "description": "SQL Server"}
    ]
    
    # Dangerous ports that should never be open to the internet
    dangerous_ports = [22, 3389, 1433, 3306, 5432]
    
    print("Scanning security group rules for compliance violations:")
    
    violations = []
    
    for rule in security_group_rules:
        port = rule["port"]
        source = rule["source"]
        description = rule["description"]
        
        print(f"  Checking port {port} ({description})")
        
        # Check if port is open to the internet (0.0.0.0/0)
        if source == "0.0.0.0/0":
            if port in dangerous_ports:
                # Critical violation
                violation = f"CRITICAL: Port {port} ({description}) open to internet"
                violations.append(violation)
                print(f"    ❌ {violation}")
            elif port in [80, 443]:
                # Web ports are usually OK
                print(f"    ✅ Web port {port} - acceptable public access")
            else:
                # Unknown port open to internet
                violation = f"WARNING: Port {port} ({description}) open to internet"
                violations.append(violation)
                print(f"    ⚠️  {violation}")
        else:
            print(f"    ✅ Port {port} restricted to {source}")
    
    # Summary
    print(f"\nSecurity Group Audit Summary:")
    print(f"  Total rules checked: {len(security_group_rules)}")
    print(f"  Violations found: {len(violations)}")
    
    if violations:
        print("  Action required:")
        for i, violation in enumerate(violations, 1):
            print(f"    {i}. {violation}")
    else:
        print("  ✅ No violations found - security group is compliant")

def main():
    """
    Main function that runs all our control flow demonstrations
    """
    print("🔄 Learning Control Flow for GRC Automation\n")
    
    # Run each demonstration
    demonstrate_if_statements()
    demonstrate_for_loops_with_lists()
    demonstrate_for_loops_with_dictionaries()
    demonstrate_while_loops()
    demonstrate_break_and_continue()
    grc_scenario_port_scanner()
    
    print("✅ Lesson 3 Complete!")
    print("💡 Key Takeaway: Control flow lets us automate decision-making and")
    print("   process multiple resources efficiently - the foundation of GRC automation.")

"""
CHALLENGE:
1. Create a list of 5 EC2 instances with these properties:
   - instance_id (string)
   - is_encrypted (boolean) 
   - patch_status (string: "current", "outdated", "unknown")
   - public_ip (boolean - True if has public IP)

2. Write a for loop that checks each instance and:
   - Prints the instance ID
   - Counts how many instances fail each check
   - Assigns a risk score: +3 for unencrypted, +2 for outdated patches, +1 for public IP

3. Use if/elif/else to categorize each instance:
   - Score 0-1: "LOW RISK"
   - Score 2-3: "MEDIUM RISK" 
   - Score 4+: "HIGH RISK"

4. Use break to stop processing if you find 2 HIGH RISK instances
   (simulate emergency response)

5. Print a final summary with counts of each risk level
"""

if __name__ == "__main__":
    main()
