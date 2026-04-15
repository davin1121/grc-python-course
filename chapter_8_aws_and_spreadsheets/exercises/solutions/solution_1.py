"""
Chapter 8 Exercise 1 Solution: AWS Compliance Data Pipeline

This solution demonstrates a complete compliance data pipeline that integrates
Security Hub findings with Config rule violations, processes the data with
pandas, and generates professional Excel reports.
"""

import pandas as pd
import json
import os
from datetime import datetime, timedelta
from collections import defaultdict

def create_compliance_data_pipeline():
    """
    Main pipeline function that orchestrates the complete compliance workflow.
    """
    print("🔄 Starting compliance data pipeline...")
    
    pipeline_results = {
        'start_time': datetime.now(),
        'total_records': 0,
        'excel_file': None,
        'validation_status': 'Unknown',
        'errors': []
    }
    
    try:
        # Step 1: Load and combine AWS data
        print("   Loading and combining AWS data sources...")
        combined_df = load_and_combine_aws_data()
        
        if combined_df.empty:
            pipeline_results['errors'].append("No data loaded from AWS sources")
            return pipeline_results
        
        pipeline_results['total_records'] = len(combined_df)
        
        # Step 2: Enrich the data
        print("   Enriching compliance data...")
        enriched_df = enrich_compliance_data(combined_df)
        
        # Step 3: Generate executive metrics
        print("   Generating executive dashboard metrics...")
        dashboard_metrics = generate_executive_dashboard_data(enriched_df)
        
        # Step 4: Create remediation plan
        print("   Creating remediation plan...")
        remediation_plan = create_remediation_plan(enriched_df)
        
        # Step 5: Export to Excel
        print("   Exporting to Excel workbook...")
        excel_file = export_compliance_workbook(enriched_df, dashboard_metrics, remediation_plan)
        pipeline_results['excel_file'] = excel_file
        
        # Step 6: Validate results
        print("   Validating pipeline results...")
        validation_results = validate_pipeline_results(enriched_df, dashboard_metrics)
        pipeline_results['validation_status'] = 'PASSED' if validation_results['is_valid'] else 'FAILED'
        
        pipeline_results['end_time'] = datetime.now()
        pipeline_results['duration'] = pipeline_results['end_time'] - pipeline_results['start_time']
        
        return pipeline_results
        
    except Exception as e:
        pipeline_results['errors'].append(str(e))
        return pipeline_results

def load_and_combine_aws_data():
    """
    Load and combine Security Hub findings with Config rule violations.
    """
    combined_records = []
    
    # Load Security Hub findings
    try:
        with open("../mock_data/sample_findings.json", 'r') as f:
            findings_data = json.load(f)
            
        for finding in findings_data:
            # Extract resource information
            resources = finding.get('Resources', [])
            resource_type = resources[0].get('Type', 'Unknown') if resources else 'Unknown'
            resource_id = resources[0].get('Id', 'Unknown') if resources else 'Unknown'
            
            record = {
                'finding_id': finding.get('Id', 'Unknown'),
                'title': finding.get('Title', 'Unknown'),
                'severity': finding.get('Severity', {}).get('Label', 'UNKNOWN'),
                'resource_type': resource_type,
                'resource_id': resource_id,
                'compliance_status': finding.get('Compliance', {}).get('Status', 'UNKNOWN'),
                'source': 'Security Hub',
                'created_at': finding.get('CreatedAt', ''),
                'description': finding.get('Description', '')
            }
            combined_records.append(record)
            
    except FileNotFoundError:
        print("   ⚠️  Security Hub findings file not found")
    except Exception as e:
        print(f"   ⚠️  Error loading Security Hub data: {e}")
    
    # Load Config rule violations
    try:
        with open("../mock_data/sample_config_results.json", 'r') as f:
            config_data = json.load(f)
            
        for config_result in config_data:
            record = {
                'finding_id': f"config-{config_result.get('ResourceId', 'unknown')}",
                'title': f"Config Rule: {config_result.get('ConfigRuleName', 'Unknown')}",
                'severity': 'MEDIUM',  # Config violations are typically medium severity
                'resource_type': config_result.get('ResourceType', 'Unknown'),
                'resource_id': config_result.get('ResourceId', 'Unknown'),
                'compliance_status': config_result.get('ComplianceType', 'UNKNOWN'),
                'source': 'Config Rules',
                'created_at': config_result.get('ResultRecordedTime', ''),
                'description': config_result.get('Annotation', '')
            }
            combined_records.append(record)
            
    except FileNotFoundError:
        print("   ⚠️  Config results file not found")
    except Exception as e:
        print(f"   ⚠️  Error loading Config data: {e}")
    
    # Convert to DataFrame
    df = pd.DataFrame(combined_records)
    print(f"   ✅ Combined {len(df)} records from AWS sources")
    
    return df

def enrich_compliance_data(df):
    """
    Enrich the combined compliance data with business logic.
    """
    if df.empty:
        return df
    
    enriched_df = df.copy()
    
    # Add risk scores
    severity_scores = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1, 'INFORMATIONAL': 0}
    enriched_df['severity_score'] = enriched_df['severity'].map(severity_scores).fillna(1)
    
    # Calculate age in days
    enriched_df['created_at_dt'] = pd.to_datetime(enriched_df['created_at'], errors='coerce')
    current_time = pd.Timestamp.now()
    enriched_df['age_days'] = (current_time - enriched_df['created_at_dt']).dt.days.fillna(0)
    
    # SLA violation flags
    def check_sla_violation(row):
        severity = row['severity']
        age_days = row['age_days']
        sla_thresholds = {'CRITICAL': 1, 'HIGH': 7, 'MEDIUM': 30, 'LOW': 90}
        threshold = sla_thresholds.get(severity, 90)
        return age_days > threshold
    
    enriched_df['sla_violation'] = enriched_df.apply(check_sla_violation, axis=1)
    
    # Business impact categories
    def categorize_business_impact(resource_type):
        high_impact_types = ['AwsS3Bucket', 'AwsRdsDbInstance', 'AwsIamUser']
        if resource_type in high_impact_types:
            return 'High'
        elif 'Aws' in resource_type:
            return 'Medium'
        else:
            return 'Low'
    
    enriched_df['business_impact'] = enriched_df['resource_type'].apply(categorize_business_impact)
    
    # Remediation priority scores
    impact_scores = {'High': 3, 'Medium': 2, 'Low': 1}
    enriched_df['impact_score'] = enriched_df['business_impact'].map(impact_scores)
    enriched_df['priority_score'] = (
        enriched_df['severity_score'] * 2 + 
        enriched_df['impact_score'] + 
        (enriched_df['age_days'] / 30).clip(0, 3)
    ).round(1)
    
    # Compliance framework mappings
    def map_to_frameworks(title):
        frameworks = []
        title_lower = title.lower()
        
        if 'encryption' in title_lower or 'encrypt' in title_lower:
            frameworks.extend(['SOC 2 CC6.1', 'PCI DSS 3.4'])
        if 'mfa' in title_lower or 'multi-factor' in title_lower:
            frameworks.extend(['SOC 2 CC6.2', 'NIST AC-2'])
        if 'public' in title_lower or 'access' in title_lower:
            frameworks.extend(['SOC 2 CC6.3', 'ISO 27001 A.9.1'])
        if 'logging' in title_lower or 'audit' in title_lower:
            frameworks.extend(['SOC 2 CC7.2', 'NIST AU-2'])
        
        return '; '.join(frameworks) if frameworks else 'General Security'
    
    enriched_df['compliance_frameworks'] = enriched_df['title'].apply(map_to_frameworks)
    
    return enriched_df

def generate_executive_dashboard_data(df):
    """
    Generate executive dashboard metrics from compliance data.
    """
    if df.empty:
        return {}
    
    metrics = {}
    
    # Total findings by severity
    metrics['severity_breakdown'] = df['severity'].value_counts().to_dict()
    
    # Compliance percentage calculation
    total_findings = len(df)
    failed_findings = len(df[df['compliance_status'].isin(['FAILED', 'NON_COMPLIANT'])])
    metrics['compliance_percentage'] = round(((total_findings - failed_findings) / total_findings) * 100, 1) if total_findings > 0 else 100
    
    # Top 5 most problematic resource types
    resource_issues = df.groupby('resource_type').agg({
        'finding_id': 'count',
        'severity_score': 'mean',
        'priority_score': 'mean'
    }).round(1)
    resource_issues.columns = ['issue_count', 'avg_severity', 'avg_priority']
    metrics['top_resource_types'] = resource_issues.sort_values('issue_count', ascending=False).head(5).to_dict('index')
    
    # SLA violation trends
    metrics['sla_violations'] = {
        'total_violations': int(df['sla_violation'].sum()),
        'violation_rate': round((df['sla_violation'].sum() / len(df)) * 100, 1),
        'by_severity': df[df['sla_violation']]['severity'].value_counts().to_dict()
    }
    
    # Risk score distribution
    metrics['risk_distribution'] = {
        'high_risk': int(len(df[df['priority_score'] >= 8])),
        'medium_risk': int(len(df[(df['priority_score'] >= 5) & (df['priority_score'] < 8)])),
        'low_risk': int(len(df[df['priority_score'] < 5])),
        'average_risk': round(df['priority_score'].mean(), 1)
    }
    
    # Remediation backlog metrics
    metrics['remediation_backlog'] = {
        'total_open_findings': int(len(df[df['compliance_status'].isin(['FAILED', 'NON_COMPLIANT'])])),
        'critical_backlog': int(len(df[(df['severity'] == 'CRITICAL') & (df['compliance_status'].isin(['FAILED', 'NON_COMPLIANT']))])),
        'avg_age_days': round(df['age_days'].mean(), 1),
        'oldest_finding_days': int(df['age_days'].max())
    }
    
    return metrics

def create_remediation_plan(df):
    """
    Generate a prioritized remediation plan from compliance data.
    """
    if df.empty:
        return pd.DataFrame()
    
    # Filter to failed/non-compliant findings
    failed_findings = df[df['compliance_status'].isin(['FAILED', 'NON_COMPLIANT'])].copy()
    
    if failed_findings.empty:
        return pd.DataFrame({'message': ['No failed findings requiring remediation']})
    
    # Group by resource type and severity for batch remediation
    remediation_groups = failed_findings.groupby(['resource_type', 'severity']).agg({
        'finding_id': 'count',
        'priority_score': 'mean',
        'age_days': 'mean',
        'business_impact': lambda x: x.mode().iloc[0] if not x.empty else 'Unknown'
    }).round(1)
    
    remediation_groups.columns = ['finding_count', 'avg_priority', 'avg_age_days', 'business_impact']
    
    # Add effort estimates
    def estimate_effort(row):
        finding_count = row['finding_count']
        if finding_count <= 5:
            return 'Low (1-2 days)'
        elif finding_count <= 15:
            return 'Medium (1 week)'
        else:
            return 'High (2+ weeks)'
    
    remediation_groups['effort_estimate'] = remediation_groups.apply(estimate_effort, axis=1)
    
    # Add timeline recommendations
    def recommend_timeline(row):
        avg_priority = row['avg_priority']
        if avg_priority >= 8:
            return 'Immediate (within 24 hours)'
        elif avg_priority >= 6:
            return 'Urgent (within 1 week)'
        elif avg_priority >= 4:
            return 'Standard (within 1 month)'
        else:
            return 'Planned (within 3 months)'
    
    remediation_groups['recommended_timeline'] = remediation_groups.apply(recommend_timeline, axis=1)
    
    # Sort by priority
    remediation_plan = remediation_groups.sort_values('avg_priority', ascending=False).reset_index()
    
    return remediation_plan

def export_compliance_workbook(df, dashboard_metrics, remediation_plan, filename_prefix="compliance_report"):
    """
    Export comprehensive Excel workbook with multiple sheets.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    excel_filename = f"{filename_prefix}_{timestamp}.xlsx"
    
    try:
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            # Executive Summary sheet
            exec_summary = pd.DataFrame([
                ['Total Findings', len(df)],
                ['Compliance Percentage', f"{dashboard_metrics.get('compliance_percentage', 0)}%"],
                ['SLA Violations', dashboard_metrics.get('sla_violations', {}).get('total_violations', 0)],
                ['High Risk Findings', dashboard_metrics.get('risk_distribution', {}).get('high_risk', 0)],
                ['Average Age (Days)', dashboard_metrics.get('remediation_backlog', {}).get('avg_age_days', 0)]
            ], columns=['Metric', 'Value'])
            exec_summary.to_excel(writer, sheet_name='Executive Summary', index=False)
            
            # Detailed Findings sheet
            detail_columns = ['title', 'severity', 'resource_type', 'compliance_status', 'age_days', 'priority_score', 'business_impact']
            available_columns = [col for col in detail_columns if col in df.columns]
            df[available_columns].to_excel(writer, sheet_name='Detailed Findings', index=False)
            
            # Risk Analysis sheet
            risk_analysis = df.groupby('severity').agg({
                'finding_id': 'count',
                'age_days': 'mean',
                'priority_score': 'mean'
            }).round(1)
            risk_analysis.columns = ['Count', 'Avg Age', 'Avg Priority']
            risk_analysis.to_excel(writer, sheet_name='Risk Analysis')
            
            # Remediation Plan sheet
            remediation_plan.to_excel(writer, sheet_name='Remediation Plan', index=False)
            
            # Data Quality sheet
            quality_metrics = pd.DataFrame([
                ['Total Records', len(df)],
                ['Missing Values', df.isnull().sum().sum()],
                ['Data Sources', df['source'].nunique()],
                ['Unique Resource Types', df['resource_type'].nunique()]
            ], columns=['Metric', 'Value'])
            quality_metrics.to_excel(writer, sheet_name='Data Quality', index=False)
        
        print(f"   ✅ Excel workbook created: {excel_filename}")
        return excel_filename
        
    except Exception as e:
        print(f"   ❌ Error creating Excel workbook: {e}")
        return None

def validate_pipeline_results(df, dashboard_metrics):
    """
    Validate pipeline results for data quality and completeness.
    """
    validation_results = {
        'is_valid': True,
        'checks_passed': 0,
        'checks_failed': 0,
        'issues': []
    }
    
    # Check 1: Data completeness
    if df.empty:
        validation_results['issues'].append("DataFrame is empty")
        validation_results['is_valid'] = False
        validation_results['checks_failed'] += 1
    else:
        validation_results['checks_passed'] += 1
    
    # Check 2: Required columns present
    required_columns = ['finding_id', 'title', 'severity', 'compliance_status']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        validation_results['issues'].append(f"Missing required columns: {missing_columns}")
        validation_results['is_valid'] = False
        validation_results['checks_failed'] += 1
    else:
        validation_results['checks_passed'] += 1
    
    # Check 3: Valid severity levels
    if not df.empty and 'severity' in df.columns:
        valid_severities = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFORMATIONAL']
        invalid_severities = df[~df['severity'].isin(valid_severities)]['severity'].unique()
        if len(invalid_severities) > 0:
            validation_results['issues'].append(f"Invalid severity levels: {invalid_severities}")
            validation_results['is_valid'] = False
            validation_results['checks_failed'] += 1
        else:
            validation_results['checks_passed'] += 1
    
    # Check 4: Dashboard metrics accuracy
    if dashboard_metrics and not df.empty:
        expected_total = len(df)
        severity_total = sum(dashboard_metrics.get('severity_breakdown', {}).values())
        if expected_total != severity_total:
            validation_results['issues'].append("Dashboard severity totals don't match DataFrame")
            validation_results['is_valid'] = False
            validation_results['checks_failed'] += 1
        else:
            validation_results['checks_passed'] += 1
    
    return validation_results

def main():
    """
    Main function demonstrating the complete compliance data pipeline solution.
    """
    print("🔄 AWS Compliance Data Pipeline Solution")
    print("=" * 50)
    
    # Run the complete pipeline
    pipeline_results = create_compliance_data_pipeline()
    
    # Display results
    if pipeline_results:
        print(f"\n📊 PIPELINE RESULTS:")
        print(f"   Records processed: {pipeline_results['total_records']}")
        print(f"   Excel report: {pipeline_results['excel_file'] or 'Not created'}")
        print(f"   Validation status: {pipeline_results['validation_status']}")
        
        if pipeline_results.get('duration'):
            print(f"   Execution time: {pipeline_results['duration'].total_seconds():.1f} seconds")
        
        if pipeline_results['errors']:
            print(f"   Errors encountered:")
            for error in pipeline_results['errors']:
                print(f"     - {error}")
    
    print("\n✅ Solution demonstrates:")
    print("   - Loading and combining multiple AWS data sources")
    print("   - Data enrichment with business logic and risk scoring")
    print("   - Executive dashboard metrics calculation")
    print("   - Prioritized remediation planning")
    print("   - Multi-sheet Excel export with professional formatting")
    print("   - Comprehensive data validation and quality checks")

if __name__ == "__main__":
    main()
