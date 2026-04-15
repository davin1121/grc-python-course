"""
Lesson 6: Complete Compliance Script - S3 Encryption Audit

LEARNING OBJECTIVE:
Build a complete end-to-end compliance script that reads JSON data,
performs compliance checks, and generates a CSV report. This combines
all Python concepts from previous lessons.

GRC CONNECTION:
This is a real-world GRC automation script. It reads S3 bucket
configurations, checks encryption compliance, and generates an
audit report - exactly what you'd build for SOC 2, PCI DSS, or
internal security assessments.

MOCK DATA:
Uses sample_buckets.json with realistic S3 bucket configurations
including encrypted and unencrypted buckets.
"""

import json  # For reading JSON configuration files
import csv   # For writing CSV reports
import os    # For file path operations
from datetime import datetime  # For timestamps in reports

def load_bucket_data(filename):
    """
    Load S3 bucket configuration data from JSON file.
    
    This function handles file reading with proper error handling,
    which is essential for production GRC scripts.
    
    Parameters:
    filename (str): Path to JSON file containing bucket data
    
    Returns:
    list: List of bucket configuration dictionaries, or empty list if error
    """
    # GRC CONTEXT: Real compliance scripts must handle missing or corrupt data gracefully
    # We can't let a single bad file crash our entire audit process
    
    try:
        # Check if file exists before trying to read it
        if not os.path.exists(filename):
            print(f"❌ Error: File {filename} not found")
            print("   Make sure you're running from the correct directory")
            return []
        
        # Open and read the JSON file
        with open(filename, 'r') as file:
            bucket_data = json.load(file)
            print(f"✅ Successfully loaded {len(bucket_data)} buckets from {filename}")
            return bucket_data
            
    except json.JSONDecodeError as e:
        # Handle malformed JSON
        print(f"❌ Error: Invalid JSON in {filename}")
        print(f"   Details: {e}")
        return []
        
    except Exception as e:
        # Handle any other file reading errors
        print(f"❌ Error reading {filename}: {e}")
        return []

def check_encryption(bucket):
    """
    Check if an S3 bucket has server-side encryption enabled.
    
    This is the core compliance logic - it determines whether each
    bucket meets our encryption requirements.
    
    Parameters:
    bucket (dict): S3 bucket configuration dictionary
    
    Returns:
    dict: Compliance result with detailed information
    """
    # GRC CONTEXT: This function implements the actual compliance rule
    # "All S3 buckets must have server-side encryption enabled"
    
    bucket_name = bucket.get("Name", "Unknown")
    
    # Check for ServerSideEncryptionConfiguration
    encryption_config = bucket.get("ServerSideEncryptionConfiguration")
    
    if encryption_config:
        # Bucket has encryption configured
        rules = encryption_config.get("Rules", [])
        if rules:
            # Get the encryption algorithm from first rule
            algorithm = rules[0].get("ApplyServerSideEncryptionByDefault", {}).get("SSEAlgorithm", "Unknown")
            
            return {
                "bucket_name": bucket_name,
                "compliant": True,
                "encryption_status": "Enabled",
                "encryption_algorithm": algorithm,
                "finding": None,
                "remediation": "No action required"
            }
    
    # Bucket does not have encryption configured
    return {
        "bucket_name": bucket_name,
        "compliant": False,
        "encryption_status": "Disabled",
        "encryption_algorithm": "None",
        "finding": "S3 bucket does not have server-side encryption enabled",
        "remediation": "Enable server-side encryption on bucket"
    }

def generate_compliance_report(bucket_results, output_filename):
    """
    Generate a CSV compliance report from bucket check results.
    
    This creates the deliverable that auditors and executives need -
    a clear, structured report of compliance status.
    
    Parameters:
    bucket_results (list): List of compliance check results
    output_filename (str): Path for output CSV file
    
    Returns:
    bool: True if report generated successfully, False otherwise
    """
    # GRC CONTEXT: CSV reports are the universal format for compliance data
    # Auditors can open them in Excel, executives can review summaries
    
    try:
        with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
            # Define the columns for our compliance report
            fieldnames = [
                'Bucket Name',
                'Compliant',
                'Encryption Status', 
                'Encryption Algorithm',
                'Finding',
                'Remediation Required'
            ]
            
            # Create CSV writer with proper headers
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write header row
            writer.writeheader()
            
            # Write each bucket's compliance status
            for result in bucket_results:
                writer.writerow({
                    'Bucket Name': result['bucket_name'],
                    'Compliant': 'YES' if result['compliant'] else 'NO',
                    'Encryption Status': result['encryption_status'],
                    'Encryption Algorithm': result['encryption_algorithm'],
                    'Finding': result['finding'] or 'None',
                    'Remediation Required': result['remediation']
                })
        
        print(f"✅ Compliance report saved to {output_filename}")
        return True
        
    except Exception as e:
        print(f"❌ Error generating report: {e}")
        return False

def print_summary_statistics(bucket_results):
    """
    Print executive summary statistics to the console.
    
    Executives need high-level metrics, not detailed technical findings.
    This function provides the key numbers for decision-making.
    
    Parameters:
    bucket_results (list): List of compliance check results
    """
    # GRC CONTEXT: Executive reporting focuses on percentages and totals
    # "What's our compliance rate?" is more important than individual bucket details
    
    total_buckets = len(bucket_results)
    compliant_buckets = sum(1 for result in bucket_results if result['compliant'])
    non_compliant_buckets = total_buckets - compliant_buckets
    
    # Calculate compliance percentage
    if total_buckets > 0:
        compliance_percentage = (compliant_buckets / total_buckets) * 100
    else:
        compliance_percentage = 0
    
    print("\n" + "="*50)
    print("S3 ENCRYPTION COMPLIANCE SUMMARY")
    print("="*50)
    print(f"Total buckets audited: {total_buckets}")
    print(f"Compliant buckets: {compliant_buckets}")
    print(f"Non-compliant buckets: {non_compliant_buckets}")
    print(f"Compliance rate: {compliance_percentage:.1f}%")
    
    # Determine overall compliance status
    if compliance_percentage == 100:
        print("✅ STATUS: FULLY COMPLIANT")
    elif compliance_percentage >= 90:
        print("⚠️  STATUS: MOSTLY COMPLIANT - Minor remediation needed")
    elif compliance_percentage >= 75:
        print("⚠️  STATUS: PARTIALLY COMPLIANT - Significant remediation needed")
    else:
        print("❌ STATUS: NON-COMPLIANT - Immediate action required")
    
    print("="*50)

def print_non_compliant_buckets(bucket_results):
    """
    Print detailed information about non-compliant buckets.
    
    Security teams need specific details about what needs to be fixed.
    This provides actionable information for remediation.
    
    Parameters:
    bucket_results (list): List of compliance check results
    """
    # GRC CONTEXT: After the executive summary, technical teams need
    # specific details about what to fix and how to fix it
    
    non_compliant = [result for result in bucket_results if not result['compliant']]
    
    if not non_compliant:
        print("\n🎉 No non-compliant buckets found!")
        return
    
    print(f"\n⚠️  NON-COMPLIANT BUCKETS ({len(non_compliant)} found):")
    print("-" * 60)
    
    for i, result in enumerate(non_compliant, 1):
        print(f"{i}. Bucket: {result['bucket_name']}")
        print(f"   Finding: {result['finding']}")
        print(f"   Action: {result['remediation']}")
        print()

def main():
    """
    Main function that orchestrates the complete compliance audit.
    
    This is the entry point that ties together all our functions
    to create a complete, production-ready compliance script.
    """
    print("🔍 S3 Encryption Compliance Audit")
    print("=" * 40)
    
    # Step 1: Load bucket configuration data
    print("\n📂 Loading S3 bucket data...")
    bucket_data = load_bucket_data("../mock_data/sample_buckets.json")
    
    if not bucket_data:
        print("❌ No bucket data loaded. Audit cannot proceed.")
        return
    
    # Step 2: Perform compliance checks on each bucket
    print("\n🔒 Checking encryption compliance...")
    bucket_results = []
    
    for bucket in bucket_data:
        # Run compliance check on this bucket
        result = check_encryption(bucket)
        bucket_results.append(result)
        
        # Print real-time status for each bucket
        status_icon = "✅" if result['compliant'] else "❌"
        print(f"  {status_icon} {result['bucket_name']}: {result['encryption_status']}")
    
    # Step 3: Generate detailed CSV report
    print("\n📊 Generating compliance report...")
    report_filename = f"s3_encryption_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    if generate_compliance_report(bucket_results, report_filename):
        print(f"   Report saved as: {report_filename}")
    
    # Step 4: Display executive summary
    print_summary_statistics(bucket_results)
    
    # Step 5: Show detailed findings for remediation
    print_non_compliant_buckets(bucket_results)
    
    # Step 6: Provide next steps
    print("\n📋 NEXT STEPS:")
    non_compliant_count = sum(1 for result in bucket_results if not result['compliant'])
    
    if non_compliant_count > 0:
        print(f"1. Review {non_compliant_count} non-compliant buckets listed above")
        print("2. Enable server-side encryption on each bucket")
        print("3. Re-run this audit to verify remediation")
        print("4. Update security policies to prevent future violations")
    else:
        print("1. ✅ All buckets are compliant - no action required")
        print("2. Schedule regular audits to maintain compliance")
        print("3. Consider implementing automated encryption policies")
    
    print(f"\n📄 Detailed report available in: {report_filename}")
    print("✅ Audit complete!")

"""
CHALLENGE:
1. Extend the script to check for additional S3 security controls:
   - Public read access (should be blocked)
   - Versioning enabled (should be enabled for production buckets)
   - MFA Delete enabled (should be enabled for critical buckets)

2. Add a configuration file (config.json) that defines:
   - Which checks to run
   - Compliance thresholds (e.g., 95% compliance required)
   - Email addresses for notifications

3. Implement a function that sends email alerts when compliance drops below threshold.

4. Add command-line arguments so users can specify:
   - Input file path
   - Output file path  
   - Report format (CSV or JSON)

5. BONUS: Create a function that generates remediation scripts (AWS CLI commands)
   to automatically fix the non-compliant buckets.
"""

# Run the audit when this script is executed directly
if __name__ == "__main__":
    main()
