"""
Lesson 4: AWS Config Rules Compliance Data

LEARNING OBJECTIVE:
Learn to retrieve and analyze AWS Config compliance data to identify
non-compliant resources and generate remediation reports.

GRC CONNECTION:
AWS Config continuously monitors your resources against compliance rules.
It's essential for demonstrating continuous compliance monitoring and
identifying configuration drift for audit purposes.

MOCK DATA:
Uses sample_config_results.json when AWS credentials aren't available.
"""

import boto3  # AWS SDK
import json   # For handling JSON data
import os     # For file operations
from datetime import datetime, timedelta  # For date operations
from botocore.exceptions import ClientError, NoCredentialsError
from collections import defaultdict  # For grouping data

def create_aws_session(region_name='us-east-1'):
    """
    Create an AWS session with error handling.
    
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

def fetch_config_noncompliance(session, config_rule_names=None, max_results=100):
    """
    Fetch non-compliant resources from AWS Config rules.
    
    This function retrieves all resources that are failing compliance
    checks, which is critical for GRC reporting and remediation planning.
    
    Parameters:
    session (boto3.Session): Authenticated AWS session
    config_rule_names (list): Specific Config rules to check (optional)
    max_results (int): Maximum number of results to retrieve
    
    Returns:
    list: List of non-compliant resource evaluations
    """
    # GRC CONTEXT: Config rules represent your compliance policies
    # Non-compliant resources are violations that need remediation
    
    if not session:
        print("❌ No AWS session available - using mock data")
        return load_mock_config_results()
    
    try:
        # Create Config client
        config_client = session.client('config')
        
        print("🔍 Fetching AWS Config compliance data...")
        
        # First, get list of Config rules if not specified
        if not config_rule_names:
            print("   Getting list of Config rules...")
            rules_response = config_client.describe_config_rules()
            config_rule_names = [rule['ConfigRuleName'] for rule in rules_response.get('ConfigRules', [])]
            print(f"   Found {len(config_rule_names)} Config rules")
        
        if not config_rule_names:
            print("❌ No Config rules found in this region")
            return load_mock_config_results()
        
        all_evaluations = []
        
        # Check compliance for each rule
        for rule_name in config_rule_names:
            try:
                print(f"   Checking rule: {rule_name}")
                
                # Use paginator to handle large result sets
                paginator = config_client.get_paginator('get_compliance_details_by_config_rule')
                
                # Only get NON_COMPLIANT resources
                page_iterator = paginator.paginate(
                    ConfigRuleName=rule_name,
                    ComplianceTypes=['NON_COMPLIANT'],
                    MaxItems=max_results
                )
                
                rule_evaluations = []
                for page in page_iterator:
                    evaluations = page.get('EvaluationResults', [])
                    rule_evaluations.extend(evaluations)
                
                # Add rule name to each evaluation for context
                for evaluation in rule_evaluations:
                    evaluation['ConfigRuleName'] = rule_name
                
                all_evaluations.extend(rule_evaluations)
                
                if rule_evaluations:
                    print(f"      Found {len(rule_evaluations)} non-compliant resources")
                
            except ClientError as e:
                error_code = e.response['Error']['Code']
                if error_code == 'NoSuchConfigRuleException':
                    print(f"      Rule {rule_name} not found")
                else:
                    print(f"      Error checking {rule_name}: {error_code}")
                continue
        
        print(f"✅ Retrieved {len(all_evaluations)} non-compliant evaluations")
        return all_evaluations
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'NoSuchConfigurationRecorderException':
            print("❌ AWS Config is not enabled in this region")
            print("   Enable Config in the AWS console first")
        elif error_code == 'AccessDeniedException':
            print("❌ Access denied - need config:GetComplianceDetailsByConfigRule permission")
        else:
            print(f"❌ Config API error: {error_code}")
        
        print("🔄 Falling back to mock data")
        return load_mock_config_results()
        
    except Exception as e:
        print(f"❌ Unexpected error fetching Config data: {e}")
        print("🔄 Falling back to mock data")
        return load_mock_config_results()

def load_mock_config_results():
    """
    Load sample Config compliance results from mock data file.
    
    Returns:
    list: List of sample Config evaluation results
    """
    try:
        mock_file_path = "../mock_data/sample_config_results.json"
        
        if not os.path.exists(mock_file_path):
            print(f"❌ Mock data file not found: {mock_file_path}")
            return []
        
        with open(mock_file_path, 'r') as file:
            evaluations = json.load(file)
            print(f"📁 Loaded {len(evaluations)} sample Config evaluations from mock data")
            return evaluations
            
    except Exception as e:
        print(f"❌ Error loading mock data: {e}")
        return []

def group_evaluations_by_rule(evaluations):
    """
    Group Config evaluations by rule name for organized reporting.
    
    GRC teams need to understand which compliance rules are failing
    most frequently to prioritize remediation efforts.
    
    Parameters:
    evaluations (list): List of Config evaluation results
    
    Returns:
    dict: Dictionary with rule names as keys, evaluation lists as values
    """
    grouped = defaultdict(list)
    
    for evaluation in evaluations:
        rule_name = evaluation.get('ConfigRuleName', 'Unknown Rule')
        grouped[rule_name].append(evaluation)
    
    print(f"\n📊 Evaluations grouped by {len(grouped)} Config rules:")
    for rule_name, rule_evaluations in grouped.items():
        print(f"   {rule_name}: {len(rule_evaluations)} non-compliant resources")
    
    return dict(grouped)

def group_evaluations_by_resource_type(evaluations):
    """
    Group Config evaluations by AWS resource type.
    
    This helps identify which types of resources have the most
    compliance issues (e.g., S3 buckets, EC2 instances).
    
    Parameters:
    evaluations (list): List of Config evaluation results
    
    Returns:
    dict: Dictionary with resource types as keys, evaluation lists as values
    """
    grouped = defaultdict(list)
    
    for evaluation in evaluations:
        resource_type = evaluation.get('ResourceType', 'Unknown')
        grouped[resource_type].append(evaluation)
    
    print(f"\n📊 Evaluations grouped by {len(grouped)} resource types:")
    for resource_type, type_evaluations in grouped.items():
        print(f"   {resource_type}: {len(type_evaluations)} non-compliant resources")
    
    return dict(grouped)

def extract_evaluation_details(evaluation):
    """
    Extract key information from a Config evaluation result.
    
    Config evaluations contain detailed compliance information.
    This function extracts the most important fields for reporting.
    
    Parameters:
    evaluation (dict): Raw Config evaluation result
    
    Returns:
    dict: Simplified evaluation with key details
    """
    # Handle both API format and mock data format
    if 'EvaluationResultIdentifier' in evaluation:
        # API format
        identifier = evaluation['EvaluationResultIdentifier']
        resource_type = identifier.get('EvaluationResultQualifier', {}).get('ResourceType', 'Unknown')
        resource_id = identifier.get('EvaluationResultQualifier', {}).get('ResourceId', 'Unknown')
        config_rule_name = identifier.get('EvaluationResultQualifier', {}).get('ConfigRuleName', 'Unknown')
        
        compliance_type = evaluation.get('ComplianceType', 'UNKNOWN')
        result_recorded_time = evaluation.get('ResultRecordedTime', 'Unknown')
        annotation = evaluation.get('Annotation', 'No details available')
    else:
        # Mock data format
        resource_type = evaluation.get('ResourceType', 'Unknown')
        resource_id = evaluation.get('ResourceId', 'Unknown')
        config_rule_name = evaluation.get('ConfigRuleName', 'Unknown')
        compliance_type = evaluation.get('ComplianceType', 'UNKNOWN')
        result_recorded_time = evaluation.get('ResultRecordedTime', 'Unknown')
        annotation = evaluation.get('Annotation', 'No details available')
    
    return {
        'config_rule_name': config_rule_name,
        'resource_type': resource_type,
        'resource_id': resource_id,
        'compliance_type': compliance_type,
        'result_recorded_time': result_recorded_time,
        'annotation': annotation
    }

def generate_compliance_summary(evaluations):
    """
    Generate executive summary statistics from Config evaluations.
    
    Executives need high-level metrics about compliance posture.
    
    Parameters:
    evaluations (list): List of Config evaluation results
    
    Returns:
    dict: Summary statistics for executive reporting
    """
    if not evaluations:
        return {
            'total_evaluations': 0,
            'unique_rules': 0,
            'unique_resource_types': 0,
            'most_violated_rule': None,
            'most_problematic_resource_type': None
        }
    
    # Count unique rules and resource types
    rules = set()
    resource_types = set()
    rule_violations = defaultdict(int)
    resource_type_violations = defaultdict(int)
    
    for evaluation in evaluations:
        details = extract_evaluation_details(evaluation)
        rule_name = details['config_rule_name']
        resource_type = details['resource_type']
        
        rules.add(rule_name)
        resource_types.add(resource_type)
        rule_violations[rule_name] += 1
        resource_type_violations[resource_type] += 1
    
    # Find most violated rule and resource type
    most_violated_rule = max(rule_violations.items(), key=lambda x: x[1]) if rule_violations else None
    most_problematic_resource_type = max(resource_type_violations.items(), key=lambda x: x[1]) if resource_type_violations else None
    
    return {
        'total_evaluations': len(evaluations),
        'unique_rules': len(rules),
        'unique_resource_types': len(resource_types),
        'most_violated_rule': most_violated_rule,
        'most_problematic_resource_type': most_problematic_resource_type,
        'rule_violations': dict(rule_violations),
        'resource_type_violations': dict(resource_type_violations)
    }

def print_compliance_report(evaluations):
    """
    Print a formatted compliance report from Config evaluations.
    
    Parameters:
    evaluations (list): List of Config evaluation results
    """
    if not evaluations:
        print("✅ No non-compliant resources found!")
        return
    
    print(f"\n📋 AWS Config Compliance Report")
    print("=" * 50)
    
    # Generate and display summary
    summary = generate_compliance_summary(evaluations)
    
    print(f"\n📊 EXECUTIVE SUMMARY:")
    print(f"   Total non-compliant resources: {summary['total_evaluations']}")
    print(f"   Config rules with violations: {summary['unique_rules']}")
    print(f"   Resource types affected: {summary['unique_resource_types']}")
    
    if summary['most_violated_rule']:
        rule_name, violation_count = summary['most_violated_rule']
        print(f"   Most violated rule: {rule_name} ({violation_count} violations)")
    
    if summary['most_problematic_resource_type']:
        resource_type, violation_count = summary['most_problematic_resource_type']
        print(f"   Most problematic resource type: {resource_type} ({violation_count} violations)")
    
    # Show detailed violations (first 10)
    print(f"\n🔍 DETAILED VIOLATIONS (showing first 10 of {len(evaluations)}):")
    print("-" * 80)
    
    for i, evaluation in enumerate(evaluations[:10], 1):
        details = extract_evaluation_details(evaluation)
        
        print(f"\n{i}. Rule: {details['config_rule_name']}")
        print(f"   Resource: {details['resource_id']} ({details['resource_type']})")
        print(f"   Status: {details['compliance_type']}")
        print(f"   Details: {details['annotation']}")
        print(f"   Recorded: {details['result_recorded_time']}")
    
    if len(evaluations) > 10:
        print(f"\n... and {len(evaluations) - 10} more violations")

def check_multiple_config_rules(session, priority_rules=None):
    """
    Check compliance for multiple Config rules efficiently.
    
    This function demonstrates how to check several important
    compliance rules in a single operation.
    
    Parameters:
    session (boto3.Session): Authenticated AWS session
    priority_rules (list): List of high-priority rule names to check
    
    Returns:
    dict: Results organized by rule name
    """
    # Default high-priority rules for GRC
    if not priority_rules:
        priority_rules = [
            's3-bucket-server-side-encryption-enabled',
            'iam-user-mfa-enabled',
            'encrypted-volumes',
            'cloudtrail-enabled',
            'root-mfa-enabled'
        ]
    
    print(f"\n🎯 Checking {len(priority_rules)} priority Config rules...")
    
    # Fetch evaluations for these specific rules
    evaluations = fetch_config_noncompliance(session, priority_rules)
    
    # Group by rule for analysis
    grouped_by_rule = group_evaluations_by_rule(evaluations)
    
    # Analyze each rule
    rule_analysis = {}
    
    for rule_name in priority_rules:
        rule_evaluations = grouped_by_rule.get(rule_name, [])
        
        rule_analysis[rule_name] = {
            'violation_count': len(rule_evaluations),
            'evaluations': rule_evaluations,
            'status': 'COMPLIANT' if len(rule_evaluations) == 0 else 'NON_COMPLIANT'
        }
        
        status_icon = "✅" if rule_analysis[rule_name]['status'] == 'COMPLIANT' else "❌"
        print(f"   {status_icon} {rule_name}: {len(rule_evaluations)} violations")
    
    return rule_analysis

def demonstrate_config_workflow():
    """
    Demonstrate a complete AWS Config compliance workflow.
    """
    print("⚙️  AWS Config Compliance Analysis Workflow")
    print("=" * 50)
    
    # Step 1: Create AWS session
    print("\n1. Creating AWS session...")
    session = create_aws_session()
    
    # Step 2: Check priority rules
    print("\n2. Checking priority Config rules...")
    rule_analysis = check_multiple_config_rules(session)
    
    # Step 3: Get all non-compliant evaluations
    print("\n3. Fetching all non-compliant evaluations...")
    all_evaluations = fetch_config_noncompliance(session, max_results=50)
    
    if not all_evaluations:
        print("✅ No non-compliant resources found!")
        return
    
    # Step 4: Group and analyze
    print("\n4. Analyzing compliance data...")
    group_evaluations_by_resource_type(all_evaluations)
    
    # Step 5: Generate report
    print("\n5. Generating compliance report...")
    print_compliance_report(all_evaluations)
    
    # Step 6: Provide recommendations
    print("\n6. Generating recommendations...")
    summary = generate_compliance_summary(all_evaluations)
    
    print(f"\n🎯 RECOMMENDATIONS:")
    if summary['total_evaluations'] == 0:
        print("   ✅ All Config rules are compliant - maintain current posture")
    else:
        print(f"   🔧 Remediate {summary['total_evaluations']} non-compliant resources")
        
        if summary['most_violated_rule']:
            rule_name, count = summary['most_violated_rule']
            print(f"   🎯 Priority: Focus on '{rule_name}' rule ({count} violations)")
        
        if summary['most_problematic_resource_type']:
            resource_type, count = summary['most_problematic_resource_type']
            print(f"   🎯 Target: Review {resource_type} resources ({count} violations)")

def main():
    """
    Main function demonstrating AWS Config integration.
    """
    print("⚙️  AWS Config Rules Compliance Analysis")
    print("=" * 45)
    
    # Run the complete workflow
    demonstrate_config_workflow()
    
    print("\n✅ Lesson 4 Complete!")
    print("💡 Key Takeaway: AWS Config provides continuous compliance monitoring.")
    print("   Use it to identify configuration drift and maintain security baselines.")

"""
CHALLENGE:
1. Create a function called generate_remediation_plan() that:
   - Takes Config evaluations and generates specific remediation steps
   - Groups similar violations for batch remediation
   - Estimates time and effort required for each remediation
   - Prioritizes based on risk and business impact

2. Add a function called track_compliance_trends() that:
   - Compares current violations with historical data
   - Identifies improving vs. degrading compliance trends
   - Calculates compliance percentage over time
   - Flags new types of violations

3. Create a function called generate_config_dashboard() that:
   - Creates summary metrics suitable for executive dashboards
   - Calculates compliance scores by service and rule
   - Identifies top remediation priorities
   - Formats data for visualization tools

4. BONUS: Add support for custom Config rules and third-party compliance
   frameworks (CIS, NIST, etc.)
"""

if __name__ == "__main__":
    main()
