"""
Chapter 7 Exercise 2: Security Group Port Scanner

OBJECTIVE:
Build a security group analyzer that identifies dangerous open ports
and generates remediation recommendations. Practice loops, dictionaries,
and conditional logic.

INSTRUCTIONS:
1. Complete the missing functions below
2. Test with the provided security group data
3. Your scanner should identify ports that violate security policies
4. Generate both technical and executive reports

SCENARIO:
You're conducting a security assessment of EC2 security groups.
Some ports should never be open to the internet (0.0.0.0/0),
while others are acceptable for specific use cases.
"""

def analyze_security_rule(rule, dangerous_ports, acceptable_web_ports):
    """
    Analyze a single security group rule for compliance violations.
    
    TODO: Implement this function to return a dictionary with:
    - rule_description: Human-readable description of the rule
    - violation_type: "CRITICAL", "WARNING", "ACCEPTABLE", or "COMPLIANT"
    - risk_reason: Explanation of why this rule is risky (if applicable)
    - remediation: Suggested fix for the rule (if applicable)
    
    Logic:
    - CRITICAL: Dangerous port open to internet (0.0.0.0/0)
    - WARNING: Unknown port open to internet
    - ACCEPTABLE: Web port (80/443) open to internet
    - COMPLIANT: Any port restricted to specific IP ranges
    
    Parameters:
    rule (dict): Security group rule with port, protocol, source, description
    dangerous_ports (list): List of ports that should never be public
    acceptable_web_ports (list): List of ports acceptable for public web access
    
    Returns:
    dict: Analysis results
    """
    # TODO: Extract rule details
    # TODO: Check if source is open to internet (0.0.0.0/0)
    # TODO: Categorize the risk level based on port and source
    # TODO: Generate appropriate remediation advice
    
    pass  # Remove this line when you implement the function

def scan_security_groups(security_groups, policy_config):
    """
    Scan multiple security groups and compile violation results.
    
    TODO: Implement this function to:
    1. Loop through each security group
    2. Loop through each rule in the security group
    3. Analyze each rule using analyze_security_rule()
    4. Collect and categorize all violations
    5. Return comprehensive scan results
    
    Parameters:
    security_groups (list): List of security group dictionaries
    policy_config (dict): Configuration with dangerous ports and policies
    
    Returns:
    dict: Scan results with violations categorized by severity
    """
    # TODO: Initialize results structure
    # TODO: Loop through security groups and rules
    # TODO: Analyze each rule and categorize violations
    # TODO: Return organized results
    
    pass  # Remove this line when you implement the function

def generate_executive_summary(scan_results):
    """
    Generate high-level summary for executives and management.
    
    TODO: Implement this function to calculate:
    - Total security groups scanned
    - Total rules analyzed
    - Count of each violation type
    - Overall security posture assessment
    - Priority recommendations
    
    Parameters:
    scan_results (dict): Results from scan_security_groups()
    
    Returns:
    dict: Executive summary statistics
    """
    # TODO: Count totals and violations
    # TODO: Calculate percentages and risk scores
    # TODO: Generate priority recommendations
    
    pass  # Remove this line when you implement the function

def print_technical_report(scan_results):
    """
    Print detailed technical report for security teams.
    
    TODO: Implement this function to print:
    1. Critical violations requiring immediate action
    2. Warning-level issues for review
    3. Specific remediation steps for each violation
    4. Compliant rules (for completeness)
    
    Parameters:
    scan_results (dict): Results from scan_security_groups()
    """
    # TODO: Print critical violations section
    # TODO: Print warning violations section  
    # TODO: Print compliant rules section
    # TODO: Include specific remediation guidance
    
    pass  # Remove this line when you implement the function

def print_executive_report(executive_summary):
    """
    Print executive summary report for management.
    
    TODO: Implement this function to print:
    1. Overall security posture assessment
    2. Key metrics and percentages
    3. Business impact of violations
    4. High-level recommendations
    
    Parameters:
    executive_summary (dict): Summary from generate_executive_summary()
    """
    # TODO: Print overall assessment
    # TODO: Print key metrics
    # TODO: Print business impact
    # TODO: Print recommendations
    
    pass  # Remove this line when you implement the function

def main():
    """
    Main function to test your security group scanner.
    """
    print("🔒 Security Group Port Scanner Exercise")
    print("=" * 45)
    
    # Security policy configuration
    policy_config = {
        "dangerous_ports": [22, 3389, 1433, 3306, 5432, 6379, 27017],
        "acceptable_web_ports": [80, 443],
        "description": "Ports that should never be open to the internet"
    }
    
    # Sample security group data
    sample_security_groups = [
        {
            "group_id": "sg-web-servers",
            "group_name": "Web Server Security Group",
            "rules": [
                {"port": 80, "protocol": "TCP", "source": "0.0.0.0/0", "description": "HTTP"},
                {"port": 443, "protocol": "TCP", "source": "0.0.0.0/0", "description": "HTTPS"},
                {"port": 22, "protocol": "TCP", "source": "10.0.0.0/16", "description": "SSH from VPC"}
            ]
        },
        {
            "group_id": "sg-database",
            "group_name": "Database Security Group", 
            "rules": [
                {"port": 3306, "protocol": "TCP", "source": "0.0.0.0/0", "description": "MySQL"},
                {"port": 22, "protocol": "TCP", "source": "0.0.0.0/0", "description": "SSH"}
            ]
        },
        {
            "group_id": "sg-legacy-app",
            "group_name": "Legacy Application",
            "rules": [
                {"port": 8080, "protocol": "TCP", "source": "0.0.0.0/0", "description": "App Server"},
                {"port": 3389, "protocol": "TCP", "source": "203.0.113.0/24", "description": "RDP from office"}
            ]
        }
    ]
    
    print(f"\n📊 Scanning {len(sample_security_groups)} security groups...")
    
    # Perform the security scan
    scan_results = scan_security_groups(sample_security_groups, policy_config)
    
    # Generate executive summary
    executive_summary = generate_executive_summary(scan_results)
    
    # Print reports
    print("\n" + "="*60)
    print("EXECUTIVE SUMMARY REPORT")
    print("="*60)
    print_executive_report(executive_summary)
    
    print("\n" + "="*60)
    print("TECHNICAL SECURITY REPORT")
    print("="*60)
    print_technical_report(scan_results)
    
    print("\n✅ Exercise 2 Complete!")
    print("💡 Expected findings:")
    print("   - CRITICAL: Database MySQL and SSH open to internet")
    print("   - WARNING: Legacy app port 8080 open to internet")
    print("   - ACCEPTABLE: Web server HTTP/HTTPS")
    print("   - COMPLIANT: SSH restricted to VPC, RDP restricted to office")

if __name__ == "__main__":
    main()
