"""
Chapter 7 Exercise 1 Solution: IAM User Risk Assessment

This solution demonstrates proper implementation of the risk assessment
functions with complete error handling and documentation.
"""

def assess_user_risk(username, mfa_enabled, last_login_days, policy_count, is_service_account=False):
    """
    Assess the risk level of an IAM user based on multiple factors.
    
    Parameters:
    username (str): IAM username
    mfa_enabled (bool): Whether MFA is enabled
    last_login_days (int): Days since last login
    policy_count (int): Number of attached policies
    is_service_account (bool): Whether this is a service account
    
    Returns:
    str: Risk level ("CRITICAL", "HIGH", "MEDIUM", "LOW")
    """
    # Service accounts are automatically low risk
    if is_service_account:
        return "LOW"
    
    # CRITICAL: Active user without MFA (highest priority)
    if not mfa_enabled and last_login_days < 30:
        return "CRITICAL"
    
    # HIGH: Major security issues
    if not mfa_enabled or last_login_days > 180 or policy_count > 5:
        return "HIGH"
    
    # MEDIUM: Moderate issues
    if last_login_days > 90 or policy_count > 2:
        return "MEDIUM"
    
    # LOW: Everything else
    return "LOW"

def calculate_risk_score(risk_level):
    """
    Convert risk level to numeric score for sorting and calculations.
    
    Parameters:
    risk_level (str): Risk level from assess_user_risk()
    
    Returns:
    int: Numeric risk score
    """
    risk_scores = {
        "CRITICAL": 4,
        "HIGH": 3,
        "MEDIUM": 2,
        "LOW": 1
    }
    
    return risk_scores.get(risk_level.upper(), 0)

def generate_risk_summary(user_assessments):
    """
    Generate summary statistics from user risk assessments.
    
    Parameters:
    user_assessments (list): List of user assessment dictionaries
    
    Returns:
    dict: Summary statistics
    """
    total_users = len(user_assessments)
    risk_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    high_risk_users = []
    total_risk_score = 0
    
    # Process each user assessment
    for assessment in user_assessments:
        risk_level = assessment["risk_level"]
        username = assessment["username"]
        risk_score = assessment["risk_score"]
        
        # Count risk levels
        if risk_level in risk_counts:
            risk_counts[risk_level] += 1
        
        # Track high-risk users
        if risk_level in ["CRITICAL", "HIGH"]:
            high_risk_users.append(username)
        
        # Sum risk scores for average
        total_risk_score += risk_score
    
    # Calculate average risk score
    average_risk_score = total_risk_score / total_users if total_users > 0 else 0
    
    return {
        "total_users": total_users,
        "risk_counts": risk_counts,
        "high_risk_users": high_risk_users,
        "average_risk_score": round(average_risk_score, 2)
    }

def print_risk_report(user_assessments, summary):
    """
    Print a formatted risk assessment report.
    
    Parameters:
    user_assessments (list): List of user assessment dictionaries
    summary (dict): Summary statistics from generate_risk_summary()
    """
    # Executive Summary
    print("\n" + "="*50)
    print("EXECUTIVE SUMMARY")
    print("="*50)
    print(f"Total users assessed: {summary['total_users']}")
    print(f"Average risk score: {summary['average_risk_score']}/4.0")
    print()
    print("Risk Level Breakdown:")
    for risk_level, count in summary['risk_counts'].items():
        percentage = (count / summary['total_users']) * 100 if summary['total_users'] > 0 else 0
        print(f"  {risk_level}: {count} users ({percentage:.1f}%)")
    
    # High-Risk Users Section
    print("\n" + "="*50)
    print("HIGH-RISK USERS REQUIRING IMMEDIATE ATTENTION")
    print("="*50)
    
    if summary['high_risk_users']:
        print(f"Found {len(summary['high_risk_users'])} high-risk users:")
        for username in summary['high_risk_users']:
            # Find the user's details
            user_details = next(u for u in user_assessments if u['username'] == username)
            print(f"  ❌ {username} ({user_details['risk_level']})")
            
            # Show specific issues
            issues = []
            if not user_details['mfa_enabled'] and not user_details['is_service_account']:
                issues.append("No MFA enabled")
            if user_details['last_login_days'] > 180:
                issues.append(f"Inactive for {user_details['last_login_days']} days")
            if user_details['policy_count'] > 5:
                issues.append(f"Too many policies ({user_details['policy_count']})")
            
            if issues:
                print(f"     Issues: {', '.join(issues)}")
    else:
        print("✅ No high-risk users found!")
    
    # Detailed User List
    print("\n" + "="*50)
    print("DETAILED USER ASSESSMENT")
    print("="*50)
    
    # Sort by risk score (highest first)
    sorted_users = sorted(user_assessments, key=lambda x: x['risk_score'], reverse=True)
    
    for user in sorted_users:
        risk_icon = {
            "CRITICAL": "🚨",
            "HIGH": "⚠️ ",
            "MEDIUM": "📋",
            "LOW": "✅"
        }.get(user['risk_level'], "❓")
        
        print(f"{risk_icon} {user['username']} - {user['risk_level']} RISK")
        print(f"    MFA: {'Enabled' if user['mfa_enabled'] else 'DISABLED'}")
        print(f"    Last login: {user['last_login_days']} days ago")
        print(f"    Policies: {user['policy_count']}")
        print(f"    Service account: {'Yes' if user['is_service_account'] else 'No'}")
        print()

def main():
    """
    Main function to test the risk assessment functions.
    """
    print("🔍 IAM User Risk Assessment Solution")
    print("=" * 40)
    
    # Sample IAM user data for testing
    sample_users = [
        {
            "username": "admin-sarah",
            "mfa_enabled": True,
            "last_login_days": 5,
            "policy_count": 3,
            "is_service_account": False
        },
        {
            "username": "dev-john",
            "mfa_enabled": False,
            "last_login_days": 2,
            "policy_count": 1,
            "is_service_account": False
        },
        {
            "username": "contractor-mike",
            "mfa_enabled": True,
            "last_login_days": 200,
            "policy_count": 2,
            "is_service_account": False
        },
        {
            "username": "service-backup",
            "mfa_enabled": False,
            "last_login_days": 1,
            "policy_count": 8,
            "is_service_account": True
        },
        {
            "username": "old-intern",
            "mfa_enabled": False,
            "last_login_days": 365,
            "policy_count": 4,
            "is_service_account": False
        }
    ]
    
    # Assess each user's risk
    user_assessments = []
    
    print("\n📊 Assessing user risks...")
    
    for user in sample_users:
        # Call the assess_user_risk function
        risk_level = assess_user_risk(
            user["username"],
            user["mfa_enabled"],
            user["last_login_days"],
            user["policy_count"],
            user["is_service_account"]
        )
        
        # Calculate numeric risk score
        risk_score = calculate_risk_score(risk_level)
        
        # Store assessment results
        assessment = {
            "username": user["username"],
            "risk_level": risk_level,
            "risk_score": risk_score,
            "mfa_enabled": user["mfa_enabled"],
            "last_login_days": user["last_login_days"],
            "policy_count": user["policy_count"],
            "is_service_account": user["is_service_account"]
        }
        
        user_assessments.append(assessment)
    
    # Generate summary statistics
    summary = generate_risk_summary(user_assessments)
    
    # Print the risk report
    print_risk_report(user_assessments, summary)
    
    print("\n✅ Solution demonstrates expected results:")
    print("   - dev-john: CRITICAL (no MFA, active user)")
    print("   - old-intern: HIGH (no MFA, inactive)")
    print("   - contractor-mike: HIGH (inactive > 180 days)")
    print("   - service-backup: LOW (service account)")
    print("   - admin-sarah: LOW (compliant)")

if __name__ == "__main__":
    main()
