"""
Chapter 7 Exercise 2 Solution: Security Group Port Scanner

This solution demonstrates comprehensive security group analysis with
proper categorization of violations and detailed reporting.
"""

def analyze_security_rule(rule, dangerous_ports, acceptable_web_ports):
    """
    Analyze a single security group rule for compliance violations.
    
    Parameters:
    rule (dict): Security group rule with port, protocol, source, description
    dangerous_ports (list): List of ports that should never be public
    acceptable_web_ports (list): List of ports acceptable for public web access
    
    Returns:
    dict: Analysis results
    """
    port = rule["port"]
    protocol = rule["protocol"]
    source = rule["source"]
    description = rule.get("description", f"Port {port}")
    
    # Create human-readable rule description
    rule_description = f"{description} ({protocol}/{port}) from {source}"
    
    # Check if rule allows access from internet
    if source == "0.0.0.0/0":
        # Open to internet - check if it's dangerous
        if port in dangerous_ports:
            return {
                "rule_description": rule_description,
                "violation_type": "CRITICAL",
                "risk_reason": f"Dangerous port {port} ({description}) open to entire internet",
                "remediation": f"Restrict {description} access to specific IP ranges or VPC only"
            }
        elif port in acceptable_web_ports:
            return {
                "rule_description": rule_description,
                "violation_type": "ACCEPTABLE",
                "risk_reason": "Web traffic port - acceptable for public access",
                "remediation": "No action required - standard web port"
            }
        else:
            return {
                "rule_description": rule_description,
                "violation_type": "WARNING",
                "risk_reason": f"Unknown port {port} open to internet - review required",
                "remediation": f"Review if {description} needs public internet access"
            }
    else:
        # Restricted to specific IP range - compliant
        return {
            "rule_description": rule_description,
            "violation_type": "COMPLIANT",
            "risk_reason": "Access properly restricted to specific IP range",
            "remediation": "No action required - properly configured"
        }

def scan_security_groups(security_groups, policy_config):
    """
    Scan multiple security groups and compile violation results.
    
    Parameters:
    security_groups (list): List of security group dictionaries
    policy_config (dict): Configuration with dangerous ports and policies
    
    Returns:
    dict: Scan results with violations categorized by severity
    """
    # Initialize results structure
    scan_results = {
        "critical_violations": [],
        "warning_violations": [],
        "acceptable_rules": [],
        "compliant_rules": [],
        "total_groups_scanned": 0,
        "total_rules_analyzed": 0
    }
    
    dangerous_ports = policy_config["dangerous_ports"]
    acceptable_web_ports = policy_config["acceptable_web_ports"]
    
    # Scan each security group
    for sg in security_groups:
        scan_results["total_groups_scanned"] += 1
        group_id = sg["group_id"]
        group_name = sg["group_name"]
        
        # Analyze each rule in the security group
        for rule in sg["rules"]:
            scan_results["total_rules_analyzed"] += 1
            
            # Analyze this rule
            analysis = analyze_security_rule(rule, dangerous_ports, acceptable_web_ports)
            
            # Add security group context to the analysis
            analysis["security_group_id"] = group_id
            analysis["security_group_name"] = group_name
            
            # Categorize the violation
            violation_type = analysis["violation_type"]
            if violation_type == "CRITICAL":
                scan_results["critical_violations"].append(analysis)
            elif violation_type == "WARNING":
                scan_results["warning_violations"].append(analysis)
            elif violation_type == "ACCEPTABLE":
                scan_results["acceptable_rules"].append(analysis)
            else:  # COMPLIANT
                scan_results["compliant_rules"].append(analysis)
    
    return scan_results

def generate_executive_summary(scan_results):
    """
    Generate high-level summary for executives and management.
    
    Parameters:
    scan_results (dict): Results from scan_security_groups()
    
    Returns:
    dict: Executive summary statistics
    """
    total_groups = scan_results["total_groups_scanned"]
    total_rules = scan_results["total_rules_analyzed"]
    critical_count = len(scan_results["critical_violations"])
    warning_count = len(scan_results["warning_violations"])
    compliant_count = len(scan_results["compliant_rules"]) + len(scan_results["acceptable_rules"])
    
    # Calculate percentages
    if total_rules > 0:
        critical_percentage = (critical_count / total_rules) * 100
        warning_percentage = (warning_count / total_rules) * 100
        compliant_percentage = (compliant_count / total_rules) * 100
    else:
        critical_percentage = warning_percentage = compliant_percentage = 0
    
    # Determine overall security posture
    if critical_count == 0 and warning_count == 0:
        security_posture = "EXCELLENT"
        posture_description = "All security groups properly configured"
    elif critical_count == 0 and warning_count <= 2:
        security_posture = "GOOD"
        posture_description = "Minor issues requiring review"
    elif critical_count <= 2:
        security_posture = "FAIR"
        posture_description = "Some critical issues requiring immediate attention"
    else:
        security_posture = "POOR"
        posture_description = "Multiple critical security vulnerabilities"
    
    # Generate priority recommendations
    recommendations = []
    if critical_count > 0:
        recommendations.append(f"URGENT: Address {critical_count} critical security violations immediately")
    if warning_count > 0:
        recommendations.append(f"Review {warning_count} potentially risky configurations")
    if critical_count == 0 and warning_count == 0:
        recommendations.append("Maintain current security posture with regular reviews")
    
    return {
        "total_groups": total_groups,
        "total_rules": total_rules,
        "critical_count": critical_count,
        "warning_count": warning_count,
        "compliant_count": compliant_count,
        "critical_percentage": round(critical_percentage, 1),
        "warning_percentage": round(warning_percentage, 1),
        "compliant_percentage": round(compliant_percentage, 1),
        "security_posture": security_posture,
        "posture_description": posture_description,
        "recommendations": recommendations
    }

def print_technical_report(scan_results):
    """
    Print detailed technical report for security teams.
    
    Parameters:
    scan_results (dict): Results from scan_security_groups()
    """
    # Critical Violations Section
    critical_violations = scan_results["critical_violations"]
    if critical_violations:
        print("🚨 CRITICAL VIOLATIONS (Immediate Action Required)")
        print("-" * 60)
        for i, violation in enumerate(critical_violations, 1):
            print(f"{i}. Security Group: {violation['security_group_name']} ({violation['security_group_id']})")
            print(f"   Rule: {violation['rule_description']}")
            print(f"   Risk: {violation['risk_reason']}")
            print(f"   Fix: {violation['remediation']}")
            print()
    else:
        print("✅ No critical violations found!")
        print()
    
    # Warning Violations Section
    warning_violations = scan_results["warning_violations"]
    if warning_violations:
        print("⚠️  WARNING VIOLATIONS (Review Required)")
        print("-" * 60)
        for i, violation in enumerate(warning_violations, 1):
            print(f"{i}. Security Group: {violation['security_group_name']} ({violation['security_group_id']})")
            print(f"   Rule: {violation['rule_description']}")
            print(f"   Risk: {violation['risk_reason']}")
            print(f"   Action: {violation['remediation']}")
            print()
    else:
        print("✅ No warning-level violations found!")
        print()
    
    # Compliant Rules Section (abbreviated)
    compliant_count = len(scan_results["compliant_rules"])
    acceptable_count = len(scan_results["acceptable_rules"])
    
    if compliant_count > 0 or acceptable_count > 0:
        print(f"✅ COMPLIANT CONFIGURATIONS ({compliant_count + acceptable_count} rules)")
        print("-" * 60)
        print(f"   {compliant_count} rules properly restrict access to specific IP ranges")
        print(f"   {acceptable_count} rules allow standard web traffic (HTTP/HTTPS)")
        print("   These configurations meet security best practices")
        print()

def print_executive_report(executive_summary):
    """
    Print executive summary report for management.
    
    Parameters:
    executive_summary (dict): Summary from generate_executive_summary()
    """
    print(f"Overall Security Posture: {executive_summary['security_posture']}")
    print(f"Assessment: {executive_summary['posture_description']}")
    print()
    
    print("Key Metrics:")
    print(f"  Security Groups Scanned: {executive_summary['total_groups']}")
    print(f"  Security Rules Analyzed: {executive_summary['total_rules']}")
    print()
    
    print("Risk Breakdown:")
    print(f"  Critical Issues: {executive_summary['critical_count']} ({executive_summary['critical_percentage']}%)")
    print(f"  Warning Issues: {executive_summary['warning_count']} ({executive_summary['warning_percentage']}%)")
    print(f"  Compliant Rules: {executive_summary['compliant_count']} ({executive_summary['compliant_percentage']}%)")
    print()
    
    print("Business Impact:")
    if executive_summary['critical_count'] > 0:
        print("  🔴 HIGH RISK: Critical vulnerabilities expose systems to internet attacks")
        print("  💰 Potential for data breach, regulatory fines, and business disruption")
    elif executive_summary['warning_count'] > 0:
        print("  🟡 MEDIUM RISK: Some configurations may expose unnecessary attack surface")
        print("  📋 Recommend review to ensure compliance with security policies")
    else:
        print("  🟢 LOW RISK: Security configurations meet best practices")
        print("  ✅ Continue current security posture with regular monitoring")
    print()
    
    print("Priority Recommendations:")
    for i, recommendation in enumerate(executive_summary['recommendations'], 1):
        print(f"  {i}. {recommendation}")

def main():
    """
    Main function to test the security group scanner.
    """
    print("🔒 Security Group Port Scanner Solution")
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
    
    print("\n✅ Solution demonstrates expected findings:")
    print("   - CRITICAL: Database MySQL (3306) and SSH (22) open to internet")
    print("   - WARNING: Legacy app port 8080 open to internet")
    print("   - ACCEPTABLE: Web server HTTP (80) and HTTPS (443)")
    print("   - COMPLIANT: SSH restricted to VPC, RDP restricted to office")

if __name__ == "__main__":
    main()
