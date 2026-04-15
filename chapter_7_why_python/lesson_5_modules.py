"""
Lesson 5: Modules and Code Organization

LEARNING OBJECTIVE:
Learn how to organize GRC code into reusable modules and import
functionality from Python's standard library and custom files.

GRC CONNECTION:
As your GRC automation grows, you'll have hundreds of functions.
Modules help organize code into logical groups (S3 functions, IAM functions,
reporting functions) making your codebase maintainable.

MOCK DATA:
We'll create a utilities module and demonstrate importing patterns
commonly used in GRC automation projects.
"""

# Import statements always go at the top of the file
import json  # Built-in module for working with JSON data
import os    # Built-in module for file system operations
import datetime  # Built-in module for date/time operations

def demonstrate_json_module():
    """
    The json module is essential for GRC work - AWS APIs return JSON data
    """
    print("=== WORKING WITH JSON MODULE ===")
    
    # GRC CONTEXT: All AWS API responses are JSON format
    # We constantly need to read JSON files and parse API responses
    
    # Sample Security Hub finding as a Python dictionary
    finding_data = {
        "Id": "arn:aws:securityhub:us-east-1:123456789012:finding/12345",
        "Title": "S3 bucket not encrypted",
        "Severity": {"Label": "HIGH", "Normalized": 70},
        "Resources": [
            {"Id": "arn:aws:s3:::my-bucket", "Type": "AwsS3Bucket"}
        ],
        "Compliance": {"Status": "FAILED"}
    }
    
    # Convert Python dictionary to JSON string
    json_string = json.dumps(finding_data, indent=2)  # indent=2 makes it readable
    print("Python dict converted to JSON:")
    print(json_string)
    print()
    
    # Convert JSON string back to Python dictionary
    parsed_data = json.loads(json_string)
    print("JSON parsed back to Python dict:")
    print(f"Finding ID: {parsed_data['Id']}")
    print(f"Severity: {parsed_data['Severity']['Label']}")
    print()
    
    # Read JSON from file (common in GRC automation)
    try:
        # Try to read our sample findings file
        with open("../mock_data/sample_findings.json", "r") as file:
            findings_list = json.load(file)  # load() reads from file
            print(f"Loaded {len(findings_list)} findings from file")
            print(f"First finding title: {findings_list[0]['Title']}")
    except FileNotFoundError:
        print("Sample findings file not found - make sure you're in the right directory")
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
    
    print()

def demonstrate_os_module():
    """
    The os module helps with file paths and environment variables
    """
    print("=== WORKING WITH OS MODULE ===")
    
    # GRC CONTEXT: We often need to read files, create directories,
    # and work with environment variables for AWS credentials
    
    # Get current working directory
    current_dir = os.getcwd()
    print(f"Current directory: {current_dir}")
    
    # Check if a file exists before trying to read it
    findings_file = "../mock_data/sample_findings.json"
    if os.path.exists(findings_file):
        print(f"✅ Found file: {findings_file}")
    else:
        print(f"❌ File not found: {findings_file}")
    
    # List files in a directory
    try:
        mock_data_files = os.listdir("../mock_data")
        print("Mock data files available:")
        for filename in mock_data_files:
            print(f"  - {filename}")
    except FileNotFoundError:
        print("Mock data directory not found")
    
    # Work with environment variables (common for AWS credentials)
    # These would typically be set outside Python
    aws_region = os.environ.get("AWS_REGION", "us-east-1")  # Default to us-east-1
    aws_profile = os.environ.get("AWS_PROFILE", "default")  # Default to default
    
    print(f"AWS Region: {aws_region}")
    print(f"AWS Profile: {aws_profile}")
    print()

def demonstrate_datetime_module():
    """
    The datetime module is crucial for compliance reporting and SLA tracking
    """
    print("=== WORKING WITH DATETIME MODULE ===")
    
    # GRC CONTEXT: Compliance is time-sensitive. We track when findings
    # were created, when certificates expire, when access keys were rotated
    
    # Get current date and time
    now = datetime.datetime.now()
    print(f"Current date/time: {now}")
    
    # Format dates for reports (ISO format is standard)
    iso_format = now.isoformat()
    print(f"ISO format: {iso_format}")
    
    # Human-readable format for executive reports
    readable_format = now.strftime("%B %d, %Y at %I:%M %p")
    print(f"Readable format: {readable_format}")
    
    # Calculate days between dates (common for SLA tracking)
    finding_created = datetime.datetime(2024, 3, 15, 10, 30, 0)  # March 15, 2024
    days_open = (now - finding_created).days
    print(f"Finding created: {finding_created.strftime('%Y-%m-%d')}")
    print(f"Days open: {days_open}")
    
    # Check if finding violates SLA (example: 30 days for HIGH severity)
    sla_days = 30
    if days_open > sla_days:
        print(f"⚠️  SLA VIOLATION: Finding open for {days_open} days (limit: {sla_days})")
    else:
        print(f"✅ Within SLA: {sla_days - days_open} days remaining")
    
    print()

def create_utils_module():
    """
    Create a separate utils.py file with reusable GRC functions
    This demonstrates how to organize code into modules
    """
    print("=== CREATING UTILS MODULE ===")
    
    # GRC CONTEXT: As your automation grows, you'll have dozens of utility
    # functions. Organizing them into modules makes code maintainable
    
    utils_code = '''"""
GRC Utilities Module

This module contains reusable functions for GRC automation.
Organize related functions together to keep your main scripts clean.
"""

def severity_to_numeric(severity_label):
    """
    Convert severity labels to numeric values for sorting and calculations.
    
    Parameters:
    severity_label (str): Severity level ("CRITICAL", "HIGH", etc.)
    
    Returns:
    int: Numeric value (higher = more severe)
    """
    severity_map = {
        "CRITICAL": 4,
        "HIGH": 3,
        "MEDIUM": 2,
        "LOW": 1,
        "INFORMATIONAL": 0
    }
    return severity_map.get(severity_label.upper(), 0)

def calculate_sla_status(created_date, severity, current_date=None):
    """
    Calculate if a finding violates SLA based on severity and age.
    
    Parameters:
    created_date (str): ISO format date string
    severity (str): Severity level
    current_date (datetime): Current date (defaults to now)
    
    Returns:
    dict: SLA status information
    """
    import datetime
    
    if current_date is None:
        current_date = datetime.datetime.now()
    
    # Parse the created date
    if isinstance(created_date, str):
        # Handle ISO format with 'Z' suffix
        if created_date.endswith('Z'):
            created_date = created_date[:-1] + '+00:00'
        created_dt = datetime.datetime.fromisoformat(created_date.replace('Z', '+00:00'))
    else:
        created_dt = created_date
    
    # SLA days based on severity
    sla_days = {
        "CRITICAL": 1,
        "HIGH": 7,
        "MEDIUM": 30,
        "LOW": 90
    }
    
    max_days = sla_days.get(severity.upper(), 90)
    days_open = (current_date - created_dt).days
    days_remaining = max_days - days_open
    
    return {
        "days_open": days_open,
        "sla_days": max_days,
        "days_remaining": days_remaining,
        "is_violation": days_remaining < 0,
        "status": "VIOLATION" if days_remaining < 0 else "WITHIN_SLA"
    }

def format_finding_summary(finding):
    """
    Format a finding into a one-line summary for reports.
    
    Parameters:
    finding (dict): Security Hub finding
    
    Returns:
    str: Formatted summary line
    """
    severity = finding.get("Severity", {}).get("Label", "UNKNOWN")
    title = finding.get("Title", "Unknown finding")
    resource_id = "Unknown"
    
    resources = finding.get("Resources", [])
    if resources:
        resource_id = resources[0].get("Id", "Unknown")
        # Extract just the resource name from ARN
        if ":" in resource_id:
            resource_id = resource_id.split(":")[-1]
    
    return f"[{severity}] {title} - {resource_id}"
'''
    
    # Write the utils module to a file
    try:
        with open("utils.py", "w") as file:
            file.write(utils_code)
        print("✅ Created utils.py module")
    except Exception as e:
        print(f"❌ Error creating utils.py: {e}")
    
    print()

def demonstrate_importing_custom_module():
    """
    Show how to import and use functions from our custom utils module
    """
    print("=== IMPORTING CUSTOM MODULE ===")
    
    try:
        # Import our custom utilities
        # This is like saying "give me access to all functions in utils.py"
        import utils
        
        print("✅ Successfully imported utils module")
        
        # Use functions from our utils module
        print("Testing utils functions:")
        
        # Test severity conversion
        critical_score = utils.severity_to_numeric("CRITICAL")
        medium_score = utils.severity_to_numeric("MEDIUM")
        print(f"  CRITICAL severity score: {critical_score}")
        print(f"  MEDIUM severity score: {medium_score}")
        
        # Test SLA calculation
        test_date = "2024-03-15T10:30:00Z"
        sla_info = utils.calculate_sla_status(test_date, "HIGH")
        print(f"  SLA status: {sla_info['status']}")
        print(f"  Days open: {sla_info['days_open']}")
        print(f"  Days remaining: {sla_info['days_remaining']}")
        
        # Test finding summary
        sample_finding = {
            "Title": "S3 bucket not encrypted",
            "Severity": {"Label": "HIGH"},
            "Resources": [{"Id": "arn:aws:s3:::my-test-bucket"}]
        }
        summary = utils.format_finding_summary(sample_finding)
        print(f"  Finding summary: {summary}")
        
    except ImportError as e:
        print(f"❌ Could not import utils module: {e}")
        print("   Make sure utils.py was created successfully")
    except Exception as e:
        print(f"❌ Error using utils module: {e}")
    
    print()

def demonstrate_selective_imports():
    """
    Show different ways to import specific functions
    """
    print("=== SELECTIVE IMPORT PATTERNS ===")
    
    # Import specific functions instead of the whole module
    try:
        from utils import severity_to_numeric, calculate_sla_status
        
        print("✅ Imported specific functions from utils")
        
        # Now we can use the functions directly (no utils. prefix needed)
        score = severity_to_numeric("CRITICAL")
        print(f"  Direct function call: severity_to_numeric('CRITICAL') = {score}")
        
    except ImportError:
        print("❌ Could not import specific functions")
    
    # Import with alias (useful for long module names)
    try:
        import datetime as dt  # Now we can use 'dt' instead of 'datetime'
        
        current_time = dt.datetime.now()
        print(f"  Using alias: dt.datetime.now() = {current_time.strftime('%Y-%m-%d %H:%M')}")
        
    except ImportError:
        print("❌ Could not import with alias")
    
    print()

def demonstrate_main_pattern():
    """
    Explain the if __name__ == "__main__": pattern
    """
    print("=== THE __name__ == '__main__' PATTERN ===")
    
    print("This pattern lets you write code that:")
    print("  ✅ Runs when the file is executed directly")
    print("  ✅ Doesn't run when the file is imported as a module")
    print()
    print("Example:")
    print("  # In utils.py:")
    print("  def my_function():")
    print("      return 'Hello from utils!'")
    print()
    print("  if __name__ == '__main__':")
    print("      # This only runs if you execute: python utils.py")
    print("      print('Running utils.py directly!')")
    print("      result = my_function()")
    print("      print(result)")
    print()
    print("  # In main.py:")
    print("  import utils  # The if __name__ block won't run")
    print("  result = utils.my_function()  # But we can still use the function")
    print()
    print("GRC CONTEXT: This pattern is perfect for creating modules with")
    print("reusable functions that can also be tested independently.")

def main():
    """
    Main function demonstrating module usage in GRC automation
    """
    print("📦 Learning Modules and Code Organization\n")
    
    # Demonstrate built-in modules
    demonstrate_json_module()
    demonstrate_os_module()
    demonstrate_datetime_module()
    
    # Create and use custom modules
    create_utils_module()
    demonstrate_importing_custom_module()
    demonstrate_selective_imports()
    demonstrate_main_pattern()
    
    print("✅ Lesson 5 Complete!")
    print("💡 Key Takeaway: Modules help organize code and avoid repetition.")
    print("   Import what you need, create what you reuse.")

"""
CHALLENGE:
1. Create a new module called 'aws_helpers.py' with these functions:
   - parse_arn(arn_string): Extract service, region, account, and resource from ARN
   - is_production_resource(tags_dict): Return True if Environment tag is "prod" or "production"
   - calculate_monthly_cost(daily_cost): Convert daily cost to monthly estimate
   - format_account_id(account_id): Format 12-digit account ID with dashes (123-456-789-012)

2. Create a main script that imports your aws_helpers module and tests each function.

3. Add proper docstrings to each function explaining parameters and return values.

4. Use the if __name__ == "__main__": pattern in aws_helpers.py to include test code
   that runs when the module is executed directly.

5. BONUS: Add error handling to your functions for invalid inputs (empty strings, 
   wrong data types, etc.)
"""

# This is the __name__ == "__main__" pattern in action!
# This code only runs when you execute this file directly
if __name__ == "__main__":
    main()
