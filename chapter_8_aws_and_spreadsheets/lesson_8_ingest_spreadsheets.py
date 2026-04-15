"""
Lesson 8: Ingesting and Processing Auditor Spreadsheets

LEARNING OBJECTIVE:
Learn to read, clean, and validate spreadsheet data from auditors and
compliance teams. Handle common data quality issues and standardize
formats for automated processing.

GRC CONNECTION:
Auditors often provide evidence and findings in Excel/CSV format.
This data needs to be cleaned, validated, and integrated with your
automated GRC systems. This lesson teaches robust data ingestion.

MOCK DATA:
Uses sample_evidence.csv with realistic auditor data including
common quality issues like missing values and inconsistent formatting.
"""

import pandas as pd  # Data analysis library
import os            # For file operations
import re            # For regular expressions
from datetime import datetime, timedelta  # For date handling
import numpy as np   # Numerical operations

def load_csv(filename, encoding_fallback=True):
    """
    Load CSV file with encoding fallback for compatibility.
    
    Auditor files often have encoding issues. This function tries
    multiple encodings to ensure successful data loading.
    
    Parameters:
    filename (str): Path to CSV file
    encoding_fallback (bool): Whether to try multiple encodings
    
    Returns:
    pandas.DataFrame: Loaded data or empty DataFrame if failed
    """
    # GRC CONTEXT: Auditor files come from different systems and regions
    # Encoding issues are common and can break automated processing
    
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return pd.DataFrame()
    
    # List of encodings to try
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1'] if encoding_fallback else ['utf-8']
    
    for encoding in encodings:
        try:
            print(f"🔄 Attempting to load {filename} with {encoding} encoding...")
            df = pd.read_csv(filename, encoding=encoding)
            print(f"✅ Successfully loaded with {encoding} encoding")
            print(f"   Shape: {df.shape[0]} rows, {df.shape[1]} columns")
            return df
            
        except UnicodeDecodeError:
            print(f"   ❌ Failed with {encoding} encoding")
            continue
        except Exception as e:
            print(f"   ❌ Error with {encoding}: {e}")
            continue
    
    print(f"❌ Failed to load {filename} with any encoding")
    return pd.DataFrame()

def load_excel(filename, header_row_detection=True):
    """
    Load Excel file with automatic header row detection.
    
    Auditor Excel files often have metadata rows before the actual data.
    This function can detect and skip to the real header row.
    
    Parameters:
    filename (str): Path to Excel file
    header_row_detection (bool): Whether to detect header row automatically
    
    Returns:
    pandas.DataFrame: Loaded data or empty DataFrame if failed
    """
    # GRC CONTEXT: Auditor Excel files are often messy with title rows,
    # metadata, and inconsistent formatting
    
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return pd.DataFrame()
    
    try:
        print(f"🔄 Loading Excel file: {filename}")
        
        if header_row_detection:
            # Try to detect the header row by looking for common patterns
            # Read first 10 rows to analyze
            preview_df = pd.read_excel(filename, nrows=10, header=None)
            
            header_row = 0  # Default to first row
            
            # Look for rows that contain common header keywords
            header_keywords = ['control', 'evidence', 'status', 'date', 'reviewer', 'compliance']
            
            for idx, row in preview_df.iterrows():
                row_text = ' '.join([str(cell).lower() for cell in row if pd.notna(cell)])
                if any(keyword in row_text for keyword in header_keywords):
                    header_row = idx
                    break
            
            print(f"   Detected header row at index: {header_row}")
            df = pd.read_excel(filename, header=header_row)
        else:
            df = pd.read_excel(filename)
        
        print(f"✅ Successfully loaded Excel file")
        print(f"   Shape: {df.shape[0]} rows, {df.shape[1]} columns")
        return df
        
    except Exception as e:
        print(f"❌ Error loading Excel file: {e}")
        return pd.DataFrame()

def clean_auditor_data(df):
    """
    Clean and standardize auditor data.
    
    This function handles common data quality issues found in
    auditor spreadsheets like extra whitespace and inconsistent casing.
    
    Parameters:
    df (pandas.DataFrame): Raw auditor data
    
    Returns:
    pandas.DataFrame: Cleaned data
    """
    # GRC CONTEXT: Manual data entry leads to inconsistencies
    # Automated cleaning ensures reliable processing
    
    if df.empty:
        print("❌ No data to clean")
        return df
    
    print("🧹 Cleaning auditor data...")
    
    # Create a copy to avoid modifying original
    cleaned_df = df.copy()
    
    # 1. Clean column names
    print("   Standardizing column names...")
    cleaned_df.columns = cleaned_df.columns.str.strip()  # Remove whitespace
    cleaned_df.columns = cleaned_df.columns.str.replace(' ', '')  # Remove spaces
    cleaned_df.columns = cleaned_df.columns.str.title()  # Title case
    
    # 2. Clean string columns
    print("   Cleaning string data...")
    string_columns = cleaned_df.select_dtypes(include=['object']).columns
    
    for col in string_columns:
        if col in cleaned_df.columns:
            # Remove extra whitespace
            cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
            
            # Replace multiple spaces with single space
            cleaned_df[col] = cleaned_df[col].str.replace(r'\s+', ' ', regex=True)
            
            # Handle common null representations
            null_values = ['', 'N/A', 'n/a', 'NULL', 'null', 'None', 'none', '-', '--']
            cleaned_df[col] = cleaned_df[col].replace(null_values, pd.NA)
    
    # 3. Standardize status values
    if 'Status' in cleaned_df.columns:
        print("   Standardizing status values...")
        status_mapping = {
            'complete': 'Complete',
            'completed': 'Complete',
            'done': 'Complete',
            'finished': 'Complete',
            'in progress': 'In Progress',
            'in_progress': 'In Progress',
            'inprogress': 'In Progress',
            'pending': 'Pending',
            'todo': 'Pending',
            'to do': 'Pending',
            'not started': 'Pending'
        }
        
        # Apply mapping (case-insensitive)
        cleaned_df['Status'] = cleaned_df['Status'].str.lower().map(status_mapping).fillna(cleaned_df['Status'])
    
    # 4. Standardize compliance status values
    if 'Compliancestatus' in cleaned_df.columns:
        print("   Standardizing compliance status values...")
        compliance_mapping = {
            'compliant': 'COMPLIANT',
            'non-compliant': 'NON_COMPLIANT',
            'non_compliant': 'NON_COMPLIANT',
            'noncompliant': 'NON_COMPLIANT',
            'not compliant': 'NON_COMPLIANT',
            'failed': 'NON_COMPLIANT',
            'fail': 'NON_COMPLIANT',
            'passed': 'COMPLIANT',
            'pass': 'COMPLIANT'
        }
        
        cleaned_df['Compliancestatus'] = cleaned_df['Compliancestatus'].str.lower().map(compliance_mapping).fillna(cleaned_df['Compliancestatus'])
    
    print(f"✅ Data cleaning complete")
    print(f"   Processed {len(string_columns)} text columns")
    
    return cleaned_df

def cleanse_manual_evidence(df):
    """
    Cleanse manual evidence data with date parsing and validation.
    
    This function handles date parsing and adds validation flags
    for evidence quality assessment.
    
    Parameters:
    df (pandas.DataFrame): Raw evidence data
    
    Returns:
    pandas.DataFrame: Cleansed evidence data with validation flags
    """
    # GRC CONTEXT: Evidence data must be complete and accurate for audits
    # Missing or invalid evidence can lead to audit findings
    
    if df.empty:
        print("❌ No evidence data to cleanse")
        return df
    
    print("🔍 Cleansing manual evidence data...")
    
    cleansed_df = df.copy()
    
    # 1. Parse and standardize dates
    date_columns = ['Reviewdate', 'ReviewDate', 'Date', 'CompletionDate']
    available_date_columns = [col for col in date_columns if col in cleansed_df.columns]
    
    for date_col in available_date_columns:
        print(f"   Processing date column: {date_col}")
        
        # Try to parse dates with multiple formats
        date_formats = ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y-%m-%d %H:%M:%S']
        
        parsed_dates = []
        for date_str in cleansed_df[date_col]:
            parsed_date = None
            
            if pd.notna(date_str):
                for fmt in date_formats:
                    try:
                        parsed_date = datetime.strptime(str(date_str), fmt)
                        break
                    except ValueError:
                        continue
            
            parsed_dates.append(parsed_date)
        
        # Create standardized date column
        cleansed_df[f'{date_col}_Parsed'] = parsed_dates
        
        # Flag invalid dates
        invalid_dates = cleansed_df[date_col].notna() & cleansed_df[f'{date_col}_Parsed'].isna()
        cleansed_df[f'{date_col}_Invalid'] = invalid_dates
        
        invalid_count = invalid_dates.sum()
        if invalid_count > 0:
            print(f"      ⚠️  Found {invalid_count} invalid dates in {date_col}")
    
    # 2. Add evidence completeness score
    print("   Calculating evidence completeness...")
    
    required_fields = ['Controlid', 'Evidencefile', 'Reviewer', 'Compliancestatus']
    available_required = [col for col in required_fields if col in cleansed_df.columns]
    
    if available_required:
        # Calculate completeness score (0-100%)
        completeness_scores = []
        
        for _, row in cleansed_df.iterrows():
            filled_fields = sum(1 for field in available_required if pd.notna(row.get(field)) and str(row.get(field)).strip() != '')
            score = (filled_fields / len(available_required)) * 100
            completeness_scores.append(score)
        
        cleansed_df['CompletenessScore'] = completeness_scores
        
        # Flag incomplete evidence
        cleansed_df['IncompleteEvidence'] = cleansed_df['CompletenessScore'] < 100
        
        incomplete_count = cleansed_df['IncompleteEvidence'].sum()
        avg_completeness = cleansed_df['CompletenessScore'].mean()
        
        print(f"      Average completeness: {avg_completeness:.1f}%")
        print(f"      Incomplete records: {incomplete_count}")
    
    # 3. Add data quality flags
    print("   Adding data quality flags...")
    
    # Flag records with missing critical information
    if 'Controlid' in cleansed_df.columns:
        cleansed_df['MissingControlId'] = cleansed_df['Controlid'].isna()
    
    if 'Reviewer' in cleansed_df.columns:
        cleansed_df['MissingReviewer'] = cleansed_df['Reviewer'].isna()
    
    # Flag old evidence (older than 1 year)
    for date_col in available_date_columns:
        parsed_col = f'{date_col}_Parsed'
        if parsed_col in cleansed_df.columns:
            cutoff_date = datetime.now() - timedelta(days=365)
            cleansed_df[f'{date_col}_Old'] = (
                cleansed_df[parsed_col].notna() & 
                (cleansed_df[parsed_col] < cutoff_date)
            )
    
    print(f"✅ Evidence cleansing complete")
    
    return cleansed_df

def validate_evidence_schema(df, required_columns=None):
    """
    Validate evidence data against expected schema.
    
    This function checks if the evidence data has all required fields
    and identifies any schema violations.
    
    Parameters:
    df (pandas.DataFrame): Evidence data to validate
    required_columns (list): List of required column names
    
    Returns:
    tuple: (is_valid, list of errors)
    """
    # GRC CONTEXT: Evidence must meet specific schema requirements
    # Schema validation prevents downstream processing errors
    
    if df.empty:
        return False, ["No data provided for validation"]
    
    print("✅ Validating evidence schema...")
    
    # Default required columns for evidence
    if required_columns is None:
        required_columns = ['Controlid', 'Evidencefile', 'Reviewer', 'Compliancestatus']
    
    errors = []
    
    # Check for required columns
    missing_columns = []
    for col in required_columns:
        if col not in df.columns:
            missing_columns.append(col)
    
    if missing_columns:
        errors.append(f"Missing required columns: {missing_columns}")
    
    # Check data types and formats
    if 'Controlid' in df.columns:
        # Control IDs should follow a pattern (e.g., CC6.1.1, A1.2.3)
        control_pattern = r'^[A-Z]{1,3}\d+\.\d+\.\d+$'
        invalid_controls = df[~df['Controlid'].astype(str).str.match(control_pattern, na=False)]
        
        if len(invalid_controls) > 0:
            errors.append(f"Invalid control ID format in {len(invalid_controls)} records")
    
    # Check for completely empty rows
    empty_rows = df.isnull().all(axis=1).sum()
    if empty_rows > 0:
        errors.append(f"Found {empty_rows} completely empty rows")
    
    # Check for duplicate evidence
    if 'Controlid' in df.columns and 'Evidencefile' in df.columns:
        duplicates = df.duplicated(subset=['Controlid', 'Evidencefile']).sum()
        if duplicates > 0:
            errors.append(f"Found {duplicates} duplicate evidence records")
    
    # Overall validation result
    is_valid = len(errors) == 0
    
    if is_valid:
        print(f"   ✅ Schema validation passed")
    else:
        print(f"   ❌ Schema validation failed with {len(errors)} errors:")
        for error in errors:
            print(f"      - {error}")
    
    return is_valid, errors

def generate_data_quality_report(df, original_df=None):
    """
    Generate a comprehensive data quality report.
    
    This report helps auditors and compliance teams understand
    the quality and completeness of their evidence data.
    
    Parameters:
    df (pandas.DataFrame): Processed evidence data
    original_df (pandas.DataFrame): Original data before cleaning (optional)
    
    Returns:
    dict: Data quality metrics and recommendations
    """
    # GRC CONTEXT: Data quality reports help improve evidence collection processes
    # They identify systematic issues that need process improvements
    
    if df.empty:
        return {"error": "No data provided for quality assessment"}
    
    print("📊 Generating data quality report...")
    
    report = {
        "overview": {
            "total_records": len(df),
            "total_columns": len(df.columns),
            "memory_usage_kb": df.memory_usage(deep=True).sum() / 1024
        },
        "completeness": {},
        "validity": {},
        "consistency": {},
        "recommendations": []
    }
    
    # Completeness analysis
    total_cells = len(df) * len(df.columns)
    missing_cells = df.isnull().sum().sum()
    completeness_percentage = ((total_cells - missing_cells) / total_cells) * 100
    
    report["completeness"] = {
        "overall_percentage": round(completeness_percentage, 1),
        "missing_cells": int(missing_cells),
        "columns_with_missing_data": df.isnull().any().sum()
    }
    
    # Column-specific completeness
    column_completeness = {}
    for col in df.columns:
        missing_count = df[col].isnull().sum()
        completeness_pct = ((len(df) - missing_count) / len(df)) * 100
        column_completeness[col] = {
            "completeness_percentage": round(completeness_pct, 1),
            "missing_count": int(missing_count)
        }
    
    report["completeness"]["by_column"] = column_completeness
    
    # Validity analysis
    validity_issues = []
    
    # Check for evidence completeness scores if available
    if 'CompletenessScore' in df.columns:
        avg_completeness = df['CompletenessScore'].mean()
        incomplete_records = (df['CompletenessScore'] < 100).sum()
        
        report["validity"]["evidence_completeness"] = {
            "average_score": round(avg_completeness, 1),
            "incomplete_records": int(incomplete_records)
        }
        
        if avg_completeness < 90:
            validity_issues.append("Low average evidence completeness score")
    
    # Check for date validity if available
    date_columns = [col for col in df.columns if 'Invalid' in col and col.endswith('_Invalid')]
    for date_col in date_columns:
        invalid_count = df[date_col].sum()
        if invalid_count > 0:
            validity_issues.append(f"Invalid dates found in {date_col.replace('_Invalid', '')}")
    
    report["validity"]["issues"] = validity_issues
    
    # Consistency analysis
    consistency_issues = []
    
    # Check status value consistency
    if 'Status' in df.columns:
        unique_statuses = df['Status'].unique()
        expected_statuses = ['Complete', 'In Progress', 'Pending']
        unexpected_statuses = [s for s in unique_statuses if s not in expected_statuses and pd.notna(s)]
        
        if unexpected_statuses:
            consistency_issues.append(f"Unexpected status values: {unexpected_statuses}")
    
    # Check compliance status consistency
    if 'Compliancestatus' in df.columns:
        unique_compliance = df['Compliancestatus'].unique()
        expected_compliance = ['COMPLIANT', 'NON_COMPLIANT']
        unexpected_compliance = [s for s in unique_compliance if s not in expected_compliance and pd.notna(s)]
        
        if unexpected_compliance:
            consistency_issues.append(f"Unexpected compliance values: {unexpected_compliance}")
    
    report["consistency"]["issues"] = consistency_issues
    
    # Generate recommendations
    recommendations = []
    
    if completeness_percentage < 95:
        recommendations.append("Improve data collection processes to reduce missing values")
    
    if len(validity_issues) > 0:
        recommendations.append("Implement data validation at the point of entry")
    
    if len(consistency_issues) > 0:
        recommendations.append("Standardize data entry formats and provide training")
    
    if 'CompletenessScore' in df.columns and df['CompletenessScore'].mean() < 90:
        recommendations.append("Review evidence collection requirements and provide clearer guidance")
    
    if not recommendations:
        recommendations.append("Data quality is good - maintain current processes")
    
    report["recommendations"] = recommendations
    
    return report

def print_data_quality_report(report):
    """
    Print a formatted data quality report.
    
    Parameters:
    report (dict): Data quality report from generate_data_quality_report()
    """
    if "error" in report:
        print(f"❌ {report['error']}")
        return
    
    print(f"\n📊 DATA QUALITY REPORT")
    print("=" * 50)
    
    # Overview
    overview = report["overview"]
    print(f"\n📈 OVERVIEW:")
    print(f"   Total records: {overview['total_records']:,}")
    print(f"   Total columns: {overview['total_columns']}")
    print(f"   Memory usage: {overview['memory_usage_kb']:.1f} KB")
    
    # Completeness
    completeness = report["completeness"]
    print(f"\n📋 COMPLETENESS:")
    print(f"   Overall: {completeness['overall_percentage']}%")
    print(f"   Missing cells: {completeness['missing_cells']:,}")
    print(f"   Columns with missing data: {completeness['columns_with_missing_data']}")
    
    # Show worst columns
    by_column = completeness["by_column"]
    worst_columns = sorted(by_column.items(), key=lambda x: x[1]["completeness_percentage"])[:3]
    if worst_columns:
        print(f"   Columns needing attention:")
        for col, stats in worst_columns:
            if stats["completeness_percentage"] < 100:
                print(f"     {col}: {stats['completeness_percentage']}% complete")
    
    # Validity
    validity = report["validity"]
    print(f"\n✅ VALIDITY:")
    if validity.get("evidence_completeness"):
        evidence = validity["evidence_completeness"]
        print(f"   Evidence completeness: {evidence['average_score']}%")
        print(f"   Incomplete records: {evidence['incomplete_records']}")
    
    if validity["issues"]:
        print(f"   Issues found:")
        for issue in validity["issues"]:
            print(f"     - {issue}")
    else:
        print(f"   No validity issues found")
    
    # Consistency
    consistency = report["consistency"]
    print(f"\n🔄 CONSISTENCY:")
    if consistency["issues"]:
        print(f"   Issues found:")
        for issue in consistency["issues"]:
            print(f"     - {issue}")
    else:
        print(f"   No consistency issues found")
    
    # Recommendations
    recommendations = report["recommendations"]
    print(f"\n🎯 RECOMMENDATIONS:")
    for i, rec in enumerate(recommendations, 1):
        print(f"   {i}. {rec}")

def demonstrate_spreadsheet_ingestion_workflow():
    """
    Demonstrate the complete spreadsheet ingestion workflow.
    """
    print("📊 Spreadsheet Ingestion and Processing Workflow")
    print("=" * 55)
    
    # Step 1: Load raw data
    print("\n1. Loading auditor evidence data...")
    raw_df = load_csv("../mock_data/sample_evidence.csv")
    
    if raw_df.empty:
        print("❌ No data loaded - workflow cannot continue")
        return
    
    print(f"   Loaded {len(raw_df)} records with {len(raw_df.columns)} columns")
    
    # Step 2: Clean the data
    print("\n2. Cleaning and standardizing data...")
    cleaned_df = clean_auditor_data(raw_df)
    
    # Step 3: Cleanse evidence-specific data
    print("\n3. Cleansing evidence data...")
    cleansed_df = cleanse_manual_evidence(cleaned_df)
    
    # Step 4: Validate schema
    print("\n4. Validating data schema...")
    is_valid, errors = validate_evidence_schema(cleansed_df)
    
    if not is_valid:
        print("   ⚠️  Schema validation issues found - review before processing")
    
    # Step 5: Generate quality report
    print("\n5. Generating data quality report...")
    quality_report = generate_data_quality_report(cleansed_df, raw_df)
    print_data_quality_report(quality_report)
    
    # Step 6: Export cleaned data
    print("\n6. Exporting cleaned data...")
    try:
        output_filename = f"cleaned_evidence_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        cleansed_df.to_csv(output_filename, index=False)
        print(f"   ✅ Cleaned data exported to: {output_filename}")
    except Exception as e:
        print(f"   ❌ Export failed: {e}")
    
    return cleansed_df

def main():
    """
    Main function demonstrating spreadsheet ingestion for GRC.
    """
    print("📊 Ingesting and Processing Auditor Spreadsheets")
    print("=" * 55)
    
    # Run the complete workflow
    processed_df = demonstrate_spreadsheet_ingestion_workflow()
    
    if processed_df is not None and not processed_df.empty:
        print(f"\n✅ Successfully processed {len(processed_df)} evidence records")
        print("💾 Data is ready for integration with GRC systems")
    
    print("\n✅ Lesson 8 Complete!")
    print("💡 Key Takeaway: Clean, validate, and standardize external data.")
    print("   Robust ingestion prevents downstream processing errors.")

"""
CHALLENGE:
1. Create a function called auto_categorize_evidence() that:
   - Uses machine learning to automatically categorize evidence types
   - Maps evidence to appropriate compliance controls
   - Identifies missing evidence for required controls
   - Suggests evidence collection priorities

2. Add a function called detect_evidence_anomalies() that:
   - Identifies unusual patterns in evidence data
   - Flags potential data entry errors or fraud
   - Detects evidence that doesn't match expected patterns
   - Generates alerts for manual review

3. Create a function called integrate_with_grc_system() that:
   - Maps cleaned evidence to your GRC database schema
   - Handles conflicts with existing evidence records
   - Tracks evidence lineage and audit trails
   - Generates integration reports

4. BONUS: Add support for processing evidence attachments (PDFs, images)
   and extracting metadata for automated evidence validation.
"""

if __name__ == "__main__":
    main()
