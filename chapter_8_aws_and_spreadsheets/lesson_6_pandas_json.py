"""
Lesson 6: Data Processing with pandas and JSON

LEARNING OBJECTIVE:
Learn to use pandas to transform nested AWS JSON data into structured
DataFrames for analysis and reporting. Master JSON normalization and
data enrichment techniques.

GRC CONNECTION:
AWS APIs return complex nested JSON data. pandas helps transform this
raw data into structured tables that executives and auditors can
understand. This is essential for compliance reporting and data analysis.

MOCK DATA:
Uses sample_findings.json to demonstrate real-world data transformation.
"""

import pandas as pd  # Data analysis and manipulation library
import json          # For handling JSON data
import os            # For file operations
from datetime import datetime, timedelta  # For date calculations
import numpy as np   # Numerical operations (pandas dependency)

def load_findings_data(filename="../mock_data/sample_findings.json"):
    """
    Load Security Hub findings from JSON file.
    
    This function handles the initial data loading with proper error handling,
    which is critical for production GRC scripts.
    
    Parameters:
    filename (str): Path to JSON file containing findings data
    
    Returns:
    list: List of Security Hub findings, or empty list if error
    """
    # GRC CONTEXT: Real compliance data comes from multiple sources and formats
    # We need robust data loading that handles missing files and malformed data
    
    try:
        if not os.path.exists(filename):
            print(f"❌ Data file not found: {filename}")
            return []
        
        with open(filename, 'r') as file:
            findings_data = json.load(file)
            print(f"✅ Loaded {len(findings_data)} findings from {filename}")
            return findings_data
            
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in {filename}: {e}")
        return []
        
    except Exception as e:
        print(f"❌ Error loading {filename}: {e}")
        return []

def findings_to_dataframe(findings_list):
    """
    Convert Security Hub findings to a pandas DataFrame.
    
    This function uses pandas' json_normalize to flatten nested JSON
    structures into a tabular format suitable for analysis.
    
    Parameters:
    findings_list (list): List of Security Hub findings
    
    Returns:
    pandas.DataFrame: Flattened findings data
    """
    # GRC CONTEXT: Nested JSON is hard to analyze. DataFrames provide
    # structured rows and columns that work with Excel, SQL, and visualization tools
    
    if not findings_list:
        print("❌ No findings data to process")
        return pd.DataFrame()
    
    print("🔄 Converting findings to DataFrame...")
    
    # Use pandas json_normalize to flatten nested JSON
    # This automatically handles nested dictionaries and creates columns like "Severity.Label"
    df = pd.json_normalize(findings_list)
    
    print(f"✅ Created DataFrame with {len(df)} rows and {len(df.columns)} columns")
    
    # Show basic info about the DataFrame
    print(f"   Memory usage: {df.memory_usage(deep=True).sum() / 1024:.1f} KB")
    print(f"   Column examples: {list(df.columns[:5])}")
    
    return df

def expand_resources(df):
    """
    Expand the nested Resources array into separate rows.
    
    Security Hub findings can affect multiple resources. This function
    creates one row per resource for detailed analysis.
    
    Parameters:
    df (pandas.DataFrame): DataFrame with findings data
    
    Returns:
    pandas.DataFrame: Expanded DataFrame with one row per resource
    """
    # GRC CONTEXT: A single finding might affect multiple S3 buckets or EC2 instances
    # We need to analyze each affected resource separately for remediation planning
    
    if df.empty or 'Resources' not in df.columns:
        print("❌ No Resources column found in DataFrame")
        return df
    
    print("🔄 Expanding Resources array...")
    
    # Create a list to store expanded rows
    expanded_rows = []
    
    for index, row in df.iterrows():
        resources = row.get('Resources', [])
        
        if not resources or not isinstance(resources, list):
            # If no resources, keep the original row but mark resource fields as unknown
            expanded_row = row.copy()
            expanded_row['Resource.Id'] = 'Unknown'
            expanded_row['Resource.Type'] = 'Unknown'
            expanded_row['Resource.Region'] = 'Unknown'
            expanded_rows.append(expanded_row)
        else:
            # Create one row for each resource
            for resource in resources:
                expanded_row = row.copy()
                expanded_row['Resource.Id'] = resource.get('Id', 'Unknown')
                expanded_row['Resource.Type'] = resource.get('Type', 'Unknown')
                expanded_row['Resource.Region'] = resource.get('Region', 'Unknown')
                expanded_rows.append(expanded_row)
    
    # Create new DataFrame from expanded rows
    expanded_df = pd.DataFrame(expanded_rows)
    
    # Remove the original Resources column since we've expanded it
    if 'Resources' in expanded_df.columns:
        expanded_df = expanded_df.drop('Resources', axis=1)
    
    print(f"✅ Expanded to {len(expanded_df)} rows (one per resource)")
    
    return expanded_df

def add_business_logic_columns(df):
    """
    Add calculated columns with business logic for GRC analysis.
    
    This function enriches the raw data with fields that executives
    and compliance teams need for decision-making.
    
    Parameters:
    df (pandas.DataFrame): DataFrame with findings data
    
    Returns:
    pandas.DataFrame: DataFrame with additional business logic columns
    """
    # GRC CONTEXT: Raw AWS data needs business context
    # We add risk scores, SLA calculations, and priority flags
    
    if df.empty:
        return df
    
    print("🔄 Adding business logic columns...")
    
    # Create a copy to avoid modifying the original
    enriched_df = df.copy()
    
    # 1. Convert severity labels to numeric scores for sorting and analysis
    severity_map = {
        'CRITICAL': 4,
        'HIGH': 3,
        'MEDIUM': 2,
        'LOW': 1,
        'INFORMATIONAL': 0
    }
    
    enriched_df['SeverityLevel'] = enriched_df.get('Severity.Label', 'UNKNOWN').map(severity_map).fillna(0)
    
    # 2. Calculate age of findings in days
    if 'CreatedAt' in enriched_df.columns:
        # Convert CreatedAt to datetime
        enriched_df['CreatedAt_dt'] = pd.to_datetime(enriched_df['CreatedAt'], errors='coerce')
        
        # Calculate age in days
        current_time = pd.Timestamp.now()
        enriched_df['AgeDays'] = (current_time - enriched_df['CreatedAt_dt']).dt.days
        
        # Handle any conversion errors
        enriched_df['AgeDays'] = enriched_df['AgeDays'].fillna(0)
    else:
        enriched_df['AgeDays'] = 0
    
    # 3. Add SLA violation flags based on severity and age
    def check_sla_violation(row):
        severity = row.get('Severity.Label', 'UNKNOWN').upper()
        age_days = row.get('AgeDays', 0)
        
        # Define SLA thresholds by severity
        sla_thresholds = {
            'CRITICAL': 1,   # 1 day
            'HIGH': 7,       # 7 days
            'MEDIUM': 30,    # 30 days
            'LOW': 90        # 90 days
        }
        
        threshold = sla_thresholds.get(severity, 90)
        return age_days > threshold
    
    enriched_df['SLAViolation'] = enriched_df.apply(check_sla_violation, axis=1)
    
    # 4. Add priority score combining severity and age
    enriched_df['PriorityScore'] = (
        enriched_df['SeverityLevel'] * 10 +  # Severity weight
        np.minimum(enriched_df['AgeDays'] / 10, 5)  # Age weight (capped at 5)
    ).round(1)
    
    # 5. Extract resource name from ARN for readability
    def extract_resource_name(resource_id):
        if pd.isna(resource_id) or resource_id == 'Unknown':
            return 'Unknown'
        
        # Extract resource name from ARN
        if ':' in str(resource_id):
            parts = str(resource_id).split(':')
            return parts[-1] if parts else 'Unknown'
        else:
            return str(resource_id)
    
    if 'Resource.Id' in enriched_df.columns:
        enriched_df['ResourceName'] = enriched_df['Resource.Id'].apply(extract_resource_name)
    
    # 6. Add compliance framework mapping
    def map_to_compliance_framework(title):
        if pd.isna(title):
            return 'Unknown'
        
        title_lower = str(title).lower()
        
        if 'encryption' in title_lower:
            return 'Data Protection'
        elif 'mfa' in title_lower or 'multi-factor' in title_lower:
            return 'Access Control'
        elif 'public' in title_lower or 'open' in title_lower:
            return 'Network Security'
        elif 'logging' in title_lower or 'cloudtrail' in title_lower:
            return 'Audit & Monitoring'
        else:
            return 'General Security'
    
    if 'Title' in enriched_df.columns:
        enriched_df['ComplianceCategory'] = enriched_df['Title'].apply(map_to_compliance_framework)
    
    print(f"✅ Added {len([col for col in enriched_df.columns if col not in df.columns])} business logic columns")
    
    return enriched_df

def preview_dataframe_analysis(df):
    """
    Generate a comprehensive preview and analysis of the DataFrame.
    
    This function provides the kind of summary that GRC teams need
    to understand their data before creating reports.
    
    Parameters:
    df (pandas.DataFrame): DataFrame to analyze
    """
    if df.empty:
        print("❌ DataFrame is empty - no analysis possible")
        return
    
    print(f"\n📊 DataFrame Analysis Preview")
    print("=" * 50)
    
    # Basic information
    print(f"📈 BASIC INFORMATION:")
    print(f"   Rows: {len(df):,}")
    print(f"   Columns: {len(df.columns):,}")
    print(f"   Memory usage: {df.memory_usage(deep=True).sum() / 1024:.1f} KB")
    
    # Show column types
    print(f"\n📋 COLUMN TYPES:")
    column_types = df.dtypes.value_counts()
    for dtype, count in column_types.items():
        print(f"   {dtype}: {count} columns")
    
    # Key business metrics
    if 'SeverityLevel' in df.columns:
        print(f"\n⚠️  SEVERITY BREAKDOWN:")
        severity_counts = df['Severity.Label'].value_counts()
        for severity, count in severity_counts.items():
            percentage = (count / len(df)) * 100
            print(f"   {severity}: {count} ({percentage:.1f}%)")
    
    if 'ComplianceCategory' in df.columns:
        print(f"\n📂 COMPLIANCE CATEGORIES:")
        category_counts = df['ComplianceCategory'].value_counts()
        for category, count in category_counts.head().items():
            print(f"   {category}: {count}")
    
    if 'SLAViolation' in df.columns:
        sla_violations = df['SLAViolation'].sum()
        sla_percentage = (sla_violations / len(df)) * 100
        print(f"\n⏰ SLA STATUS:")
        print(f"   Violations: {sla_violations} ({sla_percentage:.1f}%)")
        print(f"   Within SLA: {len(df) - sla_violations} ({100 - sla_percentage:.1f}%)")
    
    if 'Resource.Type' in df.columns:
        print(f"\n🏗️  RESOURCE TYPES:")
        resource_counts = df['Resource.Type'].value_counts()
        for resource_type, count in resource_counts.head().items():
            print(f"   {resource_type}: {count}")
    
    # Sample data
    print(f"\n📋 SAMPLE DATA (first 3 rows):")
    key_columns = ['Title', 'Severity.Label', 'ResourceName', 'AgeDays', 'SLAViolation']
    available_columns = [col for col in key_columns if col in df.columns]
    
    if available_columns:
        sample_df = df[available_columns].head(3)
        print(sample_df.to_string(index=False))
    else:
        print("   Key columns not available for preview")
    
    # Data quality assessment
    print(f"\n🔍 DATA QUALITY:")
    total_cells = len(df) * len(df.columns)
    missing_cells = df.isnull().sum().sum()
    missing_percentage = (missing_cells / total_cells) * 100
    print(f"   Missing values: {missing_cells:,} ({missing_percentage:.1f}%)")
    
    # Columns with most missing values
    missing_by_column = df.isnull().sum().sort_values(ascending=False)
    high_missing = missing_by_column[missing_by_column > 0].head(3)
    
    if not high_missing.empty:
        print(f"   Columns with most missing values:")
        for col, missing_count in high_missing.items():
            missing_pct = (missing_count / len(df)) * 100
            print(f"     {col}: {missing_count} ({missing_pct:.1f}%)")

def demonstrate_pandas_workflow():
    """
    Demonstrate the complete pandas data processing workflow for GRC.
    """
    print("🐼 pandas Data Processing Workflow for GRC")
    print("=" * 50)
    
    # Step 1: Load raw JSON data
    print("\n1. Loading Security Hub findings data...")
    findings_data = load_findings_data()
    
    if not findings_data:
        print("❌ No data available for processing")
        return
    
    # Step 2: Convert to DataFrame
    print("\n2. Converting JSON to pandas DataFrame...")
    df = findings_to_dataframe(findings_data)
    
    if df.empty:
        print("❌ Failed to create DataFrame")
        return
    
    # Step 3: Expand nested resources
    print("\n3. Expanding nested Resources data...")
    expanded_df = expand_resources(df)
    
    # Step 4: Add business logic
    print("\n4. Adding business logic and calculated fields...")
    enriched_df = add_business_logic_columns(expanded_df)
    
    # Step 5: Analyze the results
    print("\n5. Analyzing processed data...")
    preview_dataframe_analysis(enriched_df)
    
    # Step 6: Show practical examples
    print("\n6. Practical analysis examples...")
    demonstrate_practical_analysis(enriched_df)
    
    return enriched_df

def demonstrate_practical_analysis(df):
    """
    Show practical pandas operations that GRC teams use daily.
    
    Parameters:
    df (pandas.DataFrame): Enriched findings DataFrame
    """
    if df.empty:
        return
    
    print(f"\n🎯 PRACTICAL GRC ANALYSIS EXAMPLES:")
    print("-" * 40)
    
    # Example 1: Find all CRITICAL findings that violate SLA
    if 'Severity.Label' in df.columns and 'SLAViolation' in df.columns:
        critical_sla_violations = df[
            (df['Severity.Label'] == 'CRITICAL') & 
            (df['SLAViolation'] == True)
        ]
        print(f"1. Critical SLA violations: {len(critical_sla_violations)} findings")
    
    # Example 2: Group by resource type and count
    if 'Resource.Type' in df.columns:
        resource_summary = df.groupby('Resource.Type').size().sort_values(ascending=False)
        print(f"2. Top resource types with issues:")
        for resource_type, count in resource_summary.head(3).items():
            print(f"   {resource_type}: {count} findings")
    
    # Example 3: Calculate average age by severity
    if 'Severity.Label' in df.columns and 'AgeDays' in df.columns:
        avg_age_by_severity = df.groupby('Severity.Label')['AgeDays'].mean().round(1)
        print(f"3. Average age by severity:")
        for severity, avg_age in avg_age_by_severity.items():
            print(f"   {severity}: {avg_age} days")
    
    # Example 4: Find oldest unresolved findings
    if 'AgeDays' in df.columns and 'Title' in df.columns:
        oldest_findings = df.nlargest(3, 'AgeDays')[['Title', 'AgeDays', 'Severity.Label']]
        print(f"4. Oldest unresolved findings:")
        for _, row in oldest_findings.iterrows():
            print(f"   {row['Title'][:50]}... ({row['AgeDays']} days, {row['Severity.Label']})")
    
    # Example 5: Compliance category breakdown
    if 'ComplianceCategory' in df.columns:
        category_breakdown = df['ComplianceCategory'].value_counts()
        print(f"5. Issues by compliance category:")
        for category, count in category_breakdown.items():
            percentage = (count / len(df)) * 100
            print(f"   {category}: {count} ({percentage:.1f}%)")

def main():
    """
    Main function demonstrating pandas data processing for GRC.
    """
    print("🐼 Data Processing with pandas and JSON")
    print("=" * 45)
    
    # Run the complete workflow
    enriched_df = demonstrate_pandas_workflow()
    
    if enriched_df is not None and not enriched_df.empty:
        print(f"\n✅ Successfully processed {len(enriched_df)} findings records")
        print("💾 DataFrame is ready for export to Excel, CSV, or further analysis")
    
    print("\n✅ Lesson 6 Complete!")
    print("💡 Key Takeaway: pandas transforms complex JSON into structured data.")
    print("   Use json_normalize, groupby, and calculated columns for GRC insights.")

"""
CHALLENGE:
1. Create a function called generate_executive_metrics() that:
   - Calculates key performance indicators (KPIs) from the DataFrame
   - Computes compliance percentages by category and severity
   - Identifies trends and patterns in the data
   - Returns metrics suitable for executive dashboards

2. Add a function called detect_data_anomalies() that:
   - Identifies unusual patterns in the findings data
   - Flags potential data quality issues
   - Detects outliers in age, severity distribution, or resource types
   - Generates data quality reports

3. Create a function called benchmark_against_industry() that:
   - Compares your findings data against industry benchmarks
   - Calculates relative risk scores
   - Identifies areas where you're above/below industry average
   - Generates competitive analysis reports

4. BONUS: Add time-series analysis to track compliance trends over time
   and predict future compliance posture based on historical data.
"""

if __name__ == "__main__":
    main()
