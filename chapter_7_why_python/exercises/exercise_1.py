"""
Chapter 7 Exercise 1: IAM User Risk Assessment

OBJECTIVE:
Practice variables, control flow, and functions by building an IAM user
risk assessment tool. This exercise combines all Chapter 7 concepts.

INSTRUCTIONS:
1. Complete the missing functions below
2. Test your functions with the provided sample data
3. Run the script to see if your risk assessment logic works correctly
4. Compare your results with the solution file when ready

SCENARIO:
You're auditing IAM users for compliance violations. Each user has
properties that affect their risk level. Your job is to assess each
user and generate a risk report.
"""

def assess_user_risk(username, mfa_enabled, last_login_days, policy_count, is_service_account=False):
    """
    Assess the risk level of an IAM user based on multiple factors.
    
    TODO: Implement this function using the following logic:
    - CRITICAL: Not a service account AND no MFA AND last login < 30 days
    - HIGH: No MFA OR last login > 180 days OR policy_count > 5
    - MEDIUM: Last login > 90 days OR policy_count > 2
    - LOW: Everything else
    - Service accounts are automatically LOW risk
    
    Parameters:
    username (str): IAM username
    mfa_enabled (bool): Whether MFA is enabled
    last_login_days (int): Days since last login
    policy_count (int): Number of attached policies
    is_service_account (bool): Whether this is a service account
    
    Returns:
    str: Risk level ("CRITICAL", "HIGH", "MEDIUM", "LOW")
    """
    # TODO: Write your risk assessment logic here
    # Remember to handle service accounts first
    # Then check conditions in order of severity (CRITICAL -> HIGH -> MEDIUM -> LOW)
    
    pass  # Remove this line when you implement the function

def calculate_risk_score(risk_level):
    """
    Convert risk level to numeric score for sorting and calculations.
    
    TODO: Implement this function to return:
    - CRITICAL: 4 points
    - HIGH: 3 points  
    - MEDIUM: 2 points
    - LOW: 1 point
    - Unknown: 0 points
    
    Parameters:
    risk_level (str): Risk level from assess_user_risk()
    
    Returns:
    int: Numeric risk score
    """
    # TODO: Create a dictionary mapping risk levels to scores
    # Use .get() method to handle unknown risk levels
    
    pass  # Remove this line when you implement the function

def generate_risk_summary(user_assessments):
    """
    Generate summary statistics from user risk assessments.
    
    TODO: Implement this function to return a dictionary with:
    - total_users: Total number of users assessed
    - risk_counts: Dictionary with count of each risk level
    - high_risk_users: List of usernames with CRITICAL or HIGH risk
    - average_risk_score: Average numeric risk score
    
    Parameters:
    user_assessments (list): List of user assessment dictionaries
    
    Returns:
    dict: Summary statistics
    """
    # TODO: Initialize counters and lists
    # TODO: Loop through assessments and count risk levels
    # TODO: Calculate average risk score
    # TODO: Return summary dictionary
    
    pass  # Remove this line when you implement the function

def print_risk_report(user_assessments, summary):
    """
    Print a formatted risk assessment report.
    
    TODO: Implement this function to print:
    1. Executive summary with total users and risk breakdown
    2. List of high-risk users requiring immediate attention
    3. Detailed list of all users with their risk levels
    
    Parameters:
    user_assessments (list): List of user assessment dictionaries
    summary (dict): Summary statistics from generate_risk_summary()
    """
    # TODO: Print executive summary section
    # TODO: Print high-risk users section
    # TODO: Print detailed user list
    
    pass  # Remove this line when you implement the function

def main():
    """
    Main function to test your risk assessment functions.
    """
    print("🔍 IAM User Risk Assessment Exercise")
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
        # Call your assess_user_risk function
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
    
    print("\n✅ Exercise 1 Complete!")
    print("💡 Check your results against the expected outcomes:")
    print("   - dev-john should be CRITICAL (no MFA, active user)")
    print("   - old-intern should be HIGH (no MFA, inactive)")
    print("   - contractor-mike should be HIGH (inactive > 180 days)")
    print("   - service-backup should be LOW (service account)")
    print("   - admin-sarah should be LOW (compliant)")

if __name__ == "__main__":
    main()
