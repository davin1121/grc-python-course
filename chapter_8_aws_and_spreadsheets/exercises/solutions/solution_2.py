"""
Chapter 8 Exercise 2 Solution: Auditor Data Integration System

This solution demonstrates a comprehensive system for ingesting messy auditor
spreadsheets, cleaning and validating the data, and integrating it with AWS
compliance findings for unified audit reporting.
"""

import pandas as pd
import numpy as np
import os
import re
from datetime import datetime, timedelta

def load_auditor_evidence_with_validation(filename="../mock_data/sample_evidence.csv"):
    """
    Load auditor evidence data with comprehensive validation and cleaning.
    """
    print("📊 Loading auditor evidence data...")
    
    # Try multiple encodings
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    df = None
    
    for encoding in encodings:
        try:
            df = pd.read_csv(filename, encoding=encoding)
            print(f"   ✅ Loaded with {encoding} encoding")
            break
        except (UnicodeDecodeError, FileNotFoundError):
            continue
    
    if df is None:
        print(f"   ❌ Could not load {filename}")
        return pd.DataFrame(), {}
    
    print(f"   Original data: {len(df)} rows, {len(df.columns)} columns")
    
    # Clean and standardize
    cleaned_df = df.copy()
    
    # Standardize column names
    cleaned_df.columns = cleaned_df.columns.str.strip().str.replace(' ', '').str.title()
    
    # Clean string data
    string_columns = cleaned_df.select_dtypes(include=['object']).columns
    for col in string_columns:
        cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
        cleaned_df[col] = cleaned_df[col].str.replace(r'\s+', ' ', regex=True)
        null_values = ['', 'N/A', 'n/a', 'NULL', 'null', 'None', 'none', '-', '--', 'nan']
        cleaned_df[col] = cleaned_df[col].replace(null_values, pd.NA)
    
    # Standardize status values
    if 'Status' in cleaned_df.columns:
        status_mapping = {
            'complete': 'Complete', 'completed': 'Complete', 'done': 'Complete',
            'in progress': 'In Progress', 'in_progress': 'In Progress', 'inprogress': 'In Progress',
            'pending': 'Pending', 'todo': 'Pending', 'to do': 'Pending'
        }
        cleaned_df['Status'] = cleaned_df['Status'].str.lower().map(status_mapping).fillna(cleaned_df['Status'])
    
    # Standardize compliance status
    if 'Compliancestatus' in cleaned_df.columns:
        compliance_mapping = {
            'compliant': 'COMPLIANT', 'non-compliant': 'NON_COMPLIANT',
            'non_compliant': 'NON_COMPLIANT', 'noncompliant': 'NON_COMPLIANT',
            'failed': 'NON_COMPLIANT', 'passed': 'COMPLIANT'
        }
        cleaned_df['Compliancestatus'] = cleaned_df['Compliancestatus'].str.lower().map(compliance_mapping).fillna(cleaned_df['Compliancestatus'])
    
    # Generate quality report
    total_cells = len(cleaned_df) * len(cleaned_df.columns)
    missing_cells = cleaned_df.isnull().sum().sum()
    completeness = ((total_cells - missing_cells) / total_cells) * 100
    
    quality_report = {
        'original_rows': len(df),
        'cleaned_rows': len(cleaned_df),
        'total_columns': len(cleaned_df.columns),
        'missing_cells': int(missing_cells),
        'completeness_percentage': round(completeness, 1),
        'overall_quality': 'Good' if completeness >= 90 else 'Fair' if completeness >= 75 else 'Poor'
    }
    
    print(f"   ✅ Cleaned data: {len(cleaned_df)} rows")
    print(f"   Data quality: {quality_report['overall_quality']} ({quality_report['completeness_percentage']}% complete)")
    
    return cleaned_df, quality_report

def map_evidence_to_controls(evidence_df):
    """
    Map evidence records to SOC 2 and other compliance controls.
    """
    print("🔗 Mapping evidence to compliance controls...")
    
    # Define control framework mappings
    control_frameworks = {
        'SOC2': {
            'CC6.1': 'Logical and Physical Access Controls',
            'CC6.2': 'Authentication and Authorization',
            'CC6.3': 'System Access Monitoring',
            'CC7.1': 'System Monitoring',
            'CC7.2': 'Logging and Monitoring',
            'CC8.1': 'Change Management'
        },
        'PCI_DSS': {
            '2.1': 'Default Passwords and Security Parameters',
            '3.4': 'Cryptographic Protection',
            '8.2': 'User Authentication Management',
            '10.1': 'Audit Trail Implementation'
        }
    }
    
    # Map evidence to controls
    mapped_controls = set()
    control_coverage = defaultdict(list)
    
    if 'Controlid' in evidence_df.columns:
        for _, row in evidence_df.iterrows():
            control_id = row.get('Controlid')
            if pd.notna(control_id):
                mapped_controls.add(str(control_id))
                
                # Determine framework
                if control_id.startswith('CC'):
                    framework = 'SOC2'
                elif '.' in str(control_id) and len(str(control_id).split('.')) == 2:
                    framework = 'PCI_DSS'
                else:
                    framework = 'Other'
                
                control_coverage[framework].append(control_id)
    
    # Calculate coverage percentages
    coverage_analysis = {}
    for framework, controls in control_frameworks.items():
        framework_controls = set(controls.keys())
        mapped_framework_controls = set(control_coverage.get(framework, []))
        coverage_pct = (len(mapped_framework_controls & framework_controls) / len(framework_controls)) * 100
        
        coverage_analysis[framework] = {
            'total_controls': len(framework_controls),
            'mapped_controls': len(mapped_framework_controls & framework_controls),
            'coverage_percentage': round(coverage_pct, 1),
            'missing_controls': list(framework_controls - mapped_framework_controls)
        }
    
    # Overall results
    total_expected_controls = sum(len(controls) for controls in control_frameworks.values())
    total_mapped_controls = len(mapped_controls)
    overall_coverage = (total_mapped_controls / total_expected_controls) * 100 if total_expected_controls > 0 else 0
    
    results = {
        'mapped_controls': list(mapped_controls),
        'coverage_percentage': round(overall_coverage, 1),
        'framework_coverage': coverage_analysis,
        'total_evidence_records': len(evidence_df)
    }
    
    print(f"   ✅ Mapped {len(mapped_controls)} controls")
    print(f"   Overall coverage: {results['coverage_percentage']}%")
    
    return results

def integrate_aws_and_auditor_data(aws_findings_df, evidence_df):
    """
    Integrate AWS compliance findings with auditor evidence data.
    """
    print("🔗 Integrating AWS and auditor data...")
    
    # Normalize AWS findings
    aws_normalized = aws_findings_df.copy()
    aws_normalized['data_source'] = 'AWS'
    aws_normalized['evidence_type'] = 'Automated Finding'
    
    # Normalize evidence data
    evidence_normalized = evidence_df.copy()
    evidence_normalized['data_source'] = 'Auditor Evidence'
    evidence_normalized['evidence_type'] = 'Manual Evidence'
    
    # Create unified schema
    unified_records = []
    
    # Process AWS findings
    for _, row in aws_normalized.iterrows():
        record = {
            'record_id': row.get('finding_id', f"aws-{len(unified_records)}"),
            'control_id': row.get('control_id', 'Unknown'),
            'title': row.get('title', 'AWS Finding'),
            'severity': row.get('severity', 'MEDIUM'),
            'status': row.get('status', 'Unknown'),
            'resource_type': row.get('resource_type', 'Unknown'),
            'data_source': 'AWS',
            'evidence_type': 'Automated Finding',
            'has_supporting_evidence': False
        }
        unified_records.append(record)
    
    # Process evidence records
    for _, row in evidence_normalized.iterrows():
        record = {
            'record_id': f"evidence-{len(unified_records)}",
            'control_id': row.get('Controlid', 'Unknown'),
            'title': f"Evidence: {row.get('Evidencefile', 'Unknown')}",
            'severity': 'INFO',
            'status': row.get('Status', 'Unknown'),
            'resource_type': 'Evidence Document',
            'data_source': 'Auditor Evidence',
            'evidence_type': 'Manual Evidence',
            'reviewer': row.get('Reviewer', 'Unknown'),
            'compliance_status': row.get('Compliancestatus', 'Unknown')
        }
        unified_records.append(record)
    
    # Create integrated DataFrame
    integrated_df = pd.DataFrame(unified_records)
    
    # Match AWS findings with evidence
    if 'control_id' in integrated_df.columns:
        aws_controls = set(integrated_df[integrated_df['data_source'] == 'AWS']['control_id'])
        evidence_controls = set(integrated_df[integrated_df['data_source'] == 'Auditor Evidence']['control_id'])
        
        # Flag AWS findings with supporting evidence
        for idx, row in integrated_df.iterrows():
            if row['data_source'] == 'AWS' and row['control_id'] in evidence_controls:
                integrated_df.at[idx, 'has_supporting_evidence'] = True
    
    print(f"   ✅ Created integrated dataset with {len(integrated_df)} records")
    print(f"   AWS findings: {len(aws_normalized)}")
    print(f"   Evidence records: {len(evidence_normalized)}")
    
    return integrated_df

def assess_audit_readiness(integrated_df, control_mapping):
    """
    Assess overall audit readiness based on integrated data.
    """
    print("📊 Assessing audit readiness...")
    
    # Calculate evidence completeness by control area
    evidence_completeness = {}
    for framework, coverage in control_mapping['framework_coverage'].items():
        evidence_completeness[framework] = coverage['coverage_percentage']
    
    # Assess evidence quality
    evidence_records = integrated_df[integrated_df['data_source'] == 'Auditor Evidence']
    quality_score = 100  # Start with perfect score
    
    # Deduct for missing reviewers
    if 'reviewer' in evidence_records.columns:
        missing_reviewers = evidence_records['reviewer'].isna().sum()
        quality_score -= (missing_reviewers / len(evidence_records)) * 20
    
    # Deduct for unknown compliance status
    if 'compliance_status' in evidence_records.columns:
        unknown_status = (evidence_records['compliance_status'] == 'Unknown').sum()
        quality_score -= (unknown_status / len(evidence_records)) * 15
    
    # Calculate overall readiness score
    avg_completeness = np.mean(list(evidence_completeness.values())) if evidence_completeness else 0
    readiness_score = (avg_completeness * 0.6 + quality_score * 0.4)
    
    # Identify critical gaps
    critical_gaps = []
    for framework, coverage in control_mapping['framework_coverage'].items():
        if coverage['coverage_percentage'] < 80:
            critical_gaps.append({
                'framework': framework,
                'coverage': coverage['coverage_percentage'],
                'missing_controls': coverage['missing_controls'][:5]  # Top 5 missing
            })
    
    # Generate recommendations
    recommendations = []
    if readiness_score < 70:
        recommendations.append("Significant gaps identified - audit readiness at risk")
    if len(critical_gaps) > 0:
        recommendations.append(f"Address critical gaps in {len(critical_gaps)} frameworks")
    if quality_score < 80:
        recommendations.append("Improve evidence quality and completeness")
    if not recommendations:
        recommendations.append("Audit readiness is good - minor improvements recommended")
    
    assessment = {
        'readiness_score': round(readiness_score, 1),
        'evidence_completeness': evidence_completeness,
        'evidence_quality_score': round(quality_score, 1),
        'critical_gaps': critical_gaps,
        'recommendations': recommendations,
        'total_evidence_records': len(evidence_records),
        'frameworks_assessed': len(evidence_completeness)
    }
    
    print(f"   ✅ Audit readiness score: {assessment['readiness_score']}/100")
    print(f"   Critical gaps: {len(critical_gaps)}")
    
    return assessment

def generate_auditor_package(integrated_df, readiness_assessment, output_dir="audit_package"):
    """
    Generate a complete audit package for auditors.
    """
    print("📦 Generating audit package...")
    
    # Create output directory
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    files_created = []
    
    try:
        # Executive summary
        exec_summary = pd.DataFrame([
            ['Audit Readiness Score', f"{readiness_assessment['readiness_score']}/100"],
            ['Total Evidence Records', readiness_assessment['total_evidence_records']],
            ['Frameworks Assessed', readiness_assessment['frameworks_assessed']],
            ['Critical Gaps', len(readiness_assessment['critical_gaps'])],
            ['Evidence Quality Score', f"{readiness_assessment['evidence_quality_score']}/100"]
        ], columns=['Metric', 'Value'])
        
        exec_file = os.path.join(output_dir, 'executive_summary.xlsx')
        exec_summary.to_excel(exec_file, index=False)
        files_created.append(exec_file)
        
        # Detailed evidence matrix
        evidence_matrix = integrated_df[integrated_df['data_source'] == 'Auditor Evidence'].copy()
        if not evidence_matrix.empty:
            matrix_file = os.path.join(output_dir, 'evidence_matrix.xlsx')
            evidence_matrix.to_excel(matrix_file, index=False)
            files_created.append(matrix_file)
        
        # AWS findings requiring attention
        aws_findings = integrated_df[
            (integrated_df['data_source'] == 'AWS') & 
            (integrated_df['has_supporting_evidence'] == False)
        ].copy()
        
        if not aws_findings.empty:
            findings_file = os.path.join(output_dir, 'aws_findings_needing_evidence.xlsx')
            aws_findings.to_excel(findings_file, index=False)
            files_created.append(findings_file)
        
        # Gap analysis report
        if readiness_assessment['critical_gaps']:
            gaps_data = []
            for gap in readiness_assessment['critical_gaps']:
                for control in gap['missing_controls']:
                    gaps_data.append({
                        'Framework': gap['framework'],
                        'Missing Control': control,
                        'Current Coverage': f"{gap['coverage']}%",
                        'Priority': 'High' if gap['coverage'] < 50 else 'Medium'
                    })
            
            if gaps_data:
                gaps_df = pd.DataFrame(gaps_data)
                gaps_file = os.path.join(output_dir, 'gap_analysis.xlsx')
                gaps_df.to_excel(gaps_file, index=False)
                files_created.append(gaps_file)
        
        # Create audit package summary
        package_summary = {
            'package_created': datetime.now().isoformat(),
            'files_created': len(files_created),
            'output_directory': output_dir,
            'readiness_score': readiness_assessment['readiness_score'],
            'package_files': [os.path.basename(f) for f in files_created]
        }
        
        print(f"   ✅ Created audit package with {len(files_created)} files")
        print(f"   Output directory: {output_dir}")
        
        return package_summary
        
    except Exception as e:
        print(f"   ❌ Error creating audit package: {e}")
        return {'error': str(e)}

def detect_evidence_anomalies(evidence_df):
    """
    Detect anomalies and potential issues in evidence data.
    """
    print("🔍 Detecting evidence anomalies...")
    
    anomalies = {
        'duplicates': [],
        'suspicious_patterns': [],
        'old_evidence': [],
        'inconsistent_metadata': [],
        'severity_counts': {}
    }
    
    if evidence_df.empty:
        return anomalies
    
    # Check for duplicates
    if 'Controlid' in evidence_df.columns and 'Evidencefile' in evidence_df.columns:
        duplicates = evidence_df[evidence_df.duplicated(subset=['Controlid', 'Evidencefile'], keep=False)]
        if not duplicates.empty:
            anomalies['duplicates'] = duplicates.to_dict('records')
            anomalies['severity_counts']['duplicates'] = len(duplicates)
    
    # Check for suspicious patterns (same reviewer, same date)
    if 'Reviewer' in evidence_df.columns:
        reviewer_counts = evidence_df['Reviewer'].value_counts()
        suspicious_reviewers = reviewer_counts[reviewer_counts > len(evidence_df) * 0.8].index.tolist()
        if suspicious_reviewers:
            anomalies['suspicious_patterns'].append({
                'type': 'Single reviewer dominance',
                'details': f"Reviewer(s) {suspicious_reviewers} reviewed >80% of evidence"
            })
    
    # Check for old evidence (>1 year)
    date_columns = [col for col in evidence_df.columns if 'date' in col.lower()]
    for date_col in date_columns:
        try:
            evidence_df[f'{date_col}_parsed'] = pd.to_datetime(evidence_df[date_col], errors='coerce')
            cutoff_date = datetime.now() - timedelta(days=365)
            old_evidence = evidence_df[evidence_df[f'{date_col}_parsed'] < cutoff_date]
            if not old_evidence.empty:
                anomalies['old_evidence'].extend(old_evidence.to_dict('records'))
        except:
            continue
    
    # Check metadata consistency
    if 'Status' in evidence_df.columns and 'Compliancestatus' in evidence_df.columns:
        inconsistent = evidence_df[
            (evidence_df['Status'] == 'Complete') & 
            (evidence_df['Compliancestatus'] == 'NON_COMPLIANT')
        ]
        if not inconsistent.empty:
            anomalies['inconsistent_metadata'].extend(inconsistent.to_dict('records'))
    
    # Calculate severity
    total_anomalies = (len(anomalies['duplicates']) + 
                      len(anomalies['suspicious_patterns']) + 
                      len(anomalies['old_evidence']) + 
                      len(anomalies['inconsistent_metadata']))
    
    anomalies['total_anomalies'] = total_anomalies
    anomalies['severity'] = 'High' if total_anomalies > 5 else 'Medium' if total_anomalies > 2 else 'Low'
    
    print(f"   ✅ Detected {total_anomalies} anomalies (severity: {anomalies['severity']})")
    
    return anomalies

def create_evidence_gap_analysis(control_mapping, integrated_df):
    """
    Create detailed gap analysis for missing or insufficient evidence.
    """
    print("📊 Creating evidence gap analysis...")
    
    gaps = []
    
    # Analyze each framework
    for framework, coverage in control_mapping['framework_coverage'].items():
        for missing_control in coverage['missing_controls']:
            # Estimate risk impact
            risk_impact = 'High' if framework == 'SOC2' else 'Medium'
            
            # Estimate effort
            effort = 'Low (1-2 days)' if 'CC6' in missing_control else 'Medium (3-5 days)'
            
            gap = {
                'Framework': framework,
                'Control_ID': missing_control,
                'Gap_Type': 'Missing Evidence',
                'Risk_Impact': risk_impact,
                'Effort_Estimate': effort,
                'Priority_Score': 3 if risk_impact == 'High' else 2,
                'Recommended_Action': f"Collect evidence for {missing_control}",
                'Target_Date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
            }
            gaps.append(gap)
    
    # Create DataFrame and prioritize
    gaps_df = pd.DataFrame(gaps)
    if not gaps_df.empty:
        gaps_df = gaps_df.sort_values(['Priority_Score', 'Framework'], ascending=[False, True])
    
    print(f"   ✅ Identified {len(gaps)} evidence gaps")
    
    return gaps_df

def validate_integration_results(integrated_df, original_aws_count, original_evidence_count):
    """
    Validate the data integration results for accuracy and completeness.
    """
    print("✅ Validating integration results...")
    
    validation = {
        'is_valid': True,
        'checks_passed': 0,
        'checks_failed': 0,
        'issues': []
    }
    
    # Check record counts
    expected_total = original_aws_count + original_evidence_count
    actual_total = len(integrated_df)
    
    if actual_total == expected_total:
        validation['checks_passed'] += 1
    else:
        validation['issues'].append(f"Record count mismatch: expected {expected_total}, got {actual_total}")
        validation['is_valid'] = False
        validation['checks_failed'] += 1
    
    # Check data sources
    if 'data_source' in integrated_df.columns:
        aws_count = len(integrated_df[integrated_df['data_source'] == 'AWS'])
        evidence_count = len(integrated_df[integrated_df['data_source'] == 'Auditor Evidence'])
        
        if aws_count == original_aws_count and evidence_count == original_evidence_count:
            validation['checks_passed'] += 1
        else:
            validation['issues'].append("Data source counts don't match originals")
            validation['is_valid'] = False
            validation['checks_failed'] += 1
    
    # Check required columns
    required_columns = ['record_id', 'control_id', 'data_source']
    missing_columns = [col for col in required_columns if col not in integrated_df.columns]
    
    if not missing_columns:
        validation['checks_passed'] += 1
    else:
        validation['issues'].append(f"Missing required columns: {missing_columns}")
        validation['is_valid'] = False
        validation['checks_failed'] += 1
    
    print(f"   ✅ Validation {'PASSED' if validation['is_valid'] else 'FAILED'}")
    print(f"   Checks passed: {validation['checks_passed']}, failed: {validation['checks_failed']}")
    
    return validation

def main():
    """
    Main function demonstrating the complete auditor data integration solution.
    """
    print("🔗 Auditor Data Integration System Solution")
    print("=" * 55)
    
    # Step 1: Load and validate auditor evidence
    evidence_df, quality_report = load_auditor_evidence_with_validation()
    
    if evidence_df.empty:
        print("❌ No evidence data loaded - cannot continue")
        return
    
    # Step 2: Map evidence to controls
    control_mapping = map_evidence_to_controls(evidence_df)
    
    # Step 3: Create mock AWS data and integrate
    mock_aws_findings = pd.DataFrame({
        'finding_id': ['finding-1', 'finding-2', 'finding-3'],
        'control_id': ['CC6.1.1', 'CC6.1.2', 'CC7.1.1'],
        'severity': ['HIGH', 'CRITICAL', 'MEDIUM'],
        'status': ['FAILED', 'FAILED', 'PASSED'],
        'title': ['IAM MFA not enabled', 'Root account without MFA', 'CloudTrail enabled'],
        'resource_type': ['AwsIamUser', 'AwsAccount', 'AwsCloudTrail']
    })
    
    integrated_df = integrate_aws_and_auditor_data(mock_aws_findings, evidence_df)
    
    # Step 4: Assess audit readiness
    readiness_assessment = assess_audit_readiness(integrated_df, control_mapping)
    
    # Step 5: Generate audit package
    package_results = generate_auditor_package(integrated_df, readiness_assessment)
    
    # Step 6: Detect anomalies
    anomalies = detect_evidence_anomalies(evidence_df)
    
    # Step 7: Create gap analysis
    gaps_df = create_evidence_gap_analysis(control_mapping, integrated_df)
    
    # Step 8: Validate results
    validation = validate_integration_results(integrated_df, len(mock_aws_findings), len(evidence_df))
    
    # Summary
    print(f"\n📊 INTEGRATION SUMMARY:")
    print(f"   Evidence records processed: {len(evidence_df)}")
    print(f"   AWS findings integrated: {len(mock_aws_findings)}")
    print(f"   Audit readiness score: {readiness_assessment['readiness_score']}/100")
    print(f"   Evidence gaps identified: {len(gaps_df)}")
    print(f"   Anomalies detected: {anomalies['total_anomalies']} ({anomalies['severity']} severity)")
    print(f"   Audit package files: {package_results.get('files_created', 0)}")
    print(f"   Validation status: {'PASSED' if validation['is_valid'] else 'FAILED'}")
    
    print("\n✅ Solution demonstrates:")
    print("   - Robust data loading with encoding detection")
    print("   - Comprehensive data cleaning and standardization")
    print("   - Control framework mapping and coverage analysis")
    print("   - AWS and auditor data integration")
    print("   - Audit readiness assessment with scoring")
    print("   - Professional audit package generation")
    print("   - Anomaly detection and data quality validation")

if __name__ == "__main__":
    main()
