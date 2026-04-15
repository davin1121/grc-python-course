"""
Lesson 2: Variables and Data Types for GRC

LEARNING OBJECTIVE:
Learn Python's basic data types through AWS resource examples.
Understand how to store and work with GRC-related information.

GRC CONNECTION:
Every compliance check involves data - bucket names, encryption status,
user accounts, finding counts. Variables let us store and manipulate
this information programmatically.

MOCK DATA:
We'll work with realistic AWS resource identifiers and compliance values.
"""

# Python has several built-in data types that are perfect for GRC work
# Let's explore each one with AWS examples

def demonstrate_string_variables():
    """
    Strings store text data - perfect for AWS resource identifiers
    A string is like a label or name tag in Python
    """
    print("=== STRING VARIABLES ===")
    
    # String variables store text in quotes (single or double)
    bucket_name = "prod-financial-reports"  # S3 bucket name
    account_id = "123456789012"  # AWS account ID (12 digits)
    resource_arn = "arn:aws:s3:::prod-financial-reports"  # Amazon Resource Name
    
    # GRC CONTEXT: ARNs uniquely identify every AWS resource
    # We use them in Security Hub findings, Config rules, and audit reports
    print(f"Bucket Name: {bucket_name}")
    print(f"Account ID: {account_id}")
    print(f"Resource ARN: {resource_arn}")
    
    # You can check the data type of any variable
    print(f"Type of bucket_name: {type(bucket_name)}")
    print()

def demonstrate_integer_variables():
    """
    Integers store whole numbers - perfect for counts and port numbers
    """
    print("=== INTEGER VARIABLES ===")
    
    # Integer variables store whole numbers (no decimal point)
    finding_count = 47  # Number of Security Hub findings
    open_port = 22  # SSH port number
    days_since_rotation = 95  # Days since access key rotation
    
    # GRC CONTEXT: We constantly count things in compliance work
    # - How many findings are HIGH severity?
    # - How many users don't have MFA enabled?
    # - How many days until our certificate expires?
    print(f"Total findings: {finding_count}")
    print(f"SSH port: {open_port}")
    print(f"Days since key rotation: {days_since_rotation}")
    
    # Math operations work with integers
    critical_findings = finding_count // 4  # Integer division
    print(f"Estimated critical findings: {critical_findings}")
    print(f"Type of finding_count: {type(finding_count)}")
    print()

def demonstrate_float_variables():
    """
    Floats store decimal numbers - perfect for percentages and thresholds
    """
    print("=== FLOAT VARIABLES ===")
    
    # Float variables store numbers with decimal points
    compliance_threshold = 0.95  # 95% compliance required
    current_compliance = 0.847  # Current compliance rate (84.7%)
    severity_score = 7.5  # CVSS score out of 10
    
    # GRC CONTEXT: Compliance is often measured as percentages
    # Risk scores use decimal values for precision
    print(f"Required compliance: {compliance_threshold * 100}%")
    print(f"Current compliance: {current_compliance * 100:.1f}%")
    print(f"Severity score: {severity_score}/10")
    
    # Check if we meet the compliance threshold
    meets_threshold = current_compliance >= compliance_threshold
    print(f"Meets compliance threshold: {meets_threshold}")
    print(f"Type of compliance_threshold: {type(compliance_threshold)}")
    print()

def demonstrate_boolean_variables():
    """
    Booleans store True/False values - perfect for compliance status
    """
    print("=== BOOLEAN VARIABLES ===")
    
    # Boolean variables store True or False (note the capitalization!)
    is_encrypted = True  # S3 bucket has encryption enabled
    mfa_enabled = False  # IAM user doesn't have MFA
    public_access = True  # Resource allows public access (bad!)
    
    # GRC CONTEXT: Most compliance checks result in pass/fail (True/False)
    # Booleans make it easy to track compliance status
    print(f"Bucket encrypted: {is_encrypted}")
    print(f"MFA enabled: {mfa_enabled}")
    print(f"Public access allowed: {public_access}")
    
    # You can use 'not' to flip a boolean value
    secure_configuration = is_encrypted and mfa_enabled and not public_access
    print(f"Secure configuration: {secure_configuration}")
    print(f"Type of is_encrypted: {type(is_encrypted)}")
    print()

def demonstrate_none_type():
    """
    None represents missing or unknown values - common in incomplete data
    """
    print("=== NONE TYPE ===")
    
    # None means "no value" or "unknown" - very common in real data
    last_login_date = None  # User has never logged in
    encryption_key_id = None  # Bucket uses default encryption
    remediation_owner = None  # No one assigned to fix this finding
    
    # GRC CONTEXT: Real compliance data is messy and incomplete
    # None helps us handle missing information gracefully
    print(f"Last login: {last_login_date}")
    print(f"Encryption key: {encryption_key_id}")
    print(f"Remediation owner: {remediation_owner}")
    
    # You can check if a value is None
    if last_login_date is None:
        print("⚠️  User has never logged in - potential security risk!")
    
    print(f"Type of last_login_date: {type(last_login_date)}")
    print()

def mini_exercise():
    """
    Mini Exercise: Define variables that describe an AWS EC2 instance
    """
    print("=== MINI EXERCISE: DESCRIBE AN EC2 INSTANCE ===")
    
    # TODO: Define 5 variables that describe an EC2 instance for compliance
    instance_id = "i-0123456789abcdef0"  # String: EC2 instance ID
    is_encrypted = True  # Boolean: EBS volume encrypted
    cpu_count = 4  # Integer: Number of vCPUs
    monthly_cost = 156.78  # Float: Monthly cost in dollars
    patch_status = None  # None: Patch status unknown
    
    # Print a compliance summary
    print("EC2 Instance Compliance Summary:")
    print(f"  Instance ID: {instance_id}")
    print(f"  Storage encrypted: {is_encrypted}")
    print(f"  CPU cores: {cpu_count}")
    print(f"  Monthly cost: ${monthly_cost}")
    print(f"  Patch status: {patch_status if patch_status else 'Unknown'}")
    
    # Calculate compliance score (simple example)
    compliance_points = 0
    if is_encrypted:
        compliance_points += 1
    if cpu_count <= 8:  # Right-sized instance
        compliance_points += 1
    if monthly_cost < 200:  # Cost-effective
        compliance_points += 1
    
    compliance_percentage = (compliance_points / 3) * 100
    print(f"  Compliance score: {compliance_percentage:.0f}%")

def main():
    """
    Main function that runs all our variable demonstrations
    """
    print("🔍 Learning Python Variables for GRC Engineering\n")
    
    # Run each demonstration
    demonstrate_string_variables()
    demonstrate_integer_variables()
    demonstrate_float_variables()
    demonstrate_boolean_variables()
    demonstrate_none_type()
    mini_exercise()
    
    print("✅ Lesson 2 Complete!")
    print("💡 Key Takeaway: Variables are containers that store different types of data.")
    print("   In GRC work, we use them to track resource properties and compliance status.")

"""
CHALLENGE:
1. Create variables for a Security Hub finding:
   - finding_id (string)
   - severity_level (string: "HIGH", "MEDIUM", "LOW")
   - is_resolved (boolean)
   - days_open (integer)
   - confidence_score (float between 0.0 and 1.0)

2. Print a formatted report showing all the finding details.

3. Calculate a "priority_score" by combining severity and days_open:
   - HIGH severity = 3 points
   - MEDIUM severity = 2 points  
   - LOW severity = 1 point
   - Add 0.1 points for each day the finding has been open
   - Multiply by confidence_score

4. Use an if statement to determine if this finding needs "URGENT", 
   "NORMAL", or "LOW" priority attention based on your priority_score.
"""

# This special line means "only run main() if this file is executed directly"
# Don't worry about understanding it yet - we'll cover it in lesson 5
if __name__ == "__main__":
    main()
