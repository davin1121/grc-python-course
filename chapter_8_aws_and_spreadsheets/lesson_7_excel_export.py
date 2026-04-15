"""
Lesson 7: Professional Excel Export and Reporting

LEARNING OBJECTIVE:
Learn to create professional Excel reports with multiple sheets, formatting,
charts, and executive summaries from GRC data using pandas and openpyxl.

GRC CONNECTION:
Excel is the universal language of business reporting. Executives, auditors,
and compliance teams expect professional Excel reports with proper formatting,
summaries, and visual elements. This lesson teaches production-quality reporting.

MOCK DATA:
Uses the processed DataFrame from lesson 6 to create comprehensive Excel reports.
"""

import pandas as pd  # Data analysis library
import json          # For JSON handling
import os            # For file operations
from datetime import datetime  # For timestamps
import numpy as np   # Numerical operations

# Excel-specific imports
try:
    from openpyxl import Workbook  # For Excel file creation
    from openpyxl.styles import Font, PatternFill, Border, Side, Alignment  # For formatting
    from openpyxl.utils.dataframe import dataframe_to_rows  # For DataFrame conversion
    from openpyxl.chart import PieChart, BarChart, Reference  # For charts
    EXCEL_AVAILABLE = True
except ImportError:
    print("⚠️  openpyxl not available - Excel features will be limited")
    EXCEL_AVAILABLE = False

def load_and_process_findings_data():
    """
    Load and process findings data using the workflow from lesson 6.
    
    This recreates the processed DataFrame we built in the previous lesson
    so we have rich data for Excel reporting.
    
    Returns:
    pandas.DataFrame: Processed findings data ready for reporting
    """
    # Import the functions from lesson 6 (simplified version)
    try:
        # Load raw data
        mock_file_path = "../mock_data/sample_findings.json"
        
        if not os.path.exists(mock_file_path):
            print(f"❌ Mock data file not found: {mock_file_path}")
            return pd.DataFrame()
        
        with open(mock_file_path, 'r') as file:
            findings_data = json.load(file)
        
        # Convert to DataFrame
        df = pd.json_normalize(findings_data)
        
        # Add business logic columns (simplified version)
        if not df.empty:
            # Severity mapping
            severity_map = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1, 'INFORMATIONAL': 0}
            df['SeverityLevel'] = df.get('Severity.Label', 'UNKNOWN').map(severity_map).fillna(0)
            
            # Age calculation
            df['CreatedAt_dt'] = pd.to_datetime(df['CreatedAt'], errors='coerce')
            current_time = pd.Timestamp.now()
            df['AgeDays'] = (current_time - df['CreatedAt_dt']).dt.days.fillna(0)
            
            # SLA violation check
            def check_sla_violation(row):
                severity = row.get('Severity.Label', 'UNKNOWN').upper()
                age_days = row.get('AgeDays', 0)
                sla_thresholds = {'CRITICAL': 1, 'HIGH': 7, 'MEDIUM': 30, 'LOW': 90}
                threshold = sla_thresholds.get(severity, 90)
                return age_days > threshold
            
            df['SLAViolation'] = df.apply(check_sla_violation, axis=1)
            
            # Priority score
            df['PriorityScore'] = (df['SeverityLevel'] * 10 + np.minimum(df['AgeDays'] / 10, 5)).round(1)
            
            # Extract resource information
            df['ResourceName'] = df['Resources'].apply(
                lambda x: x[0].get('Id', 'Unknown').split(':')[-1] if isinstance(x, list) and x else 'Unknown'
            )
            df['ResourceType'] = df['Resources'].apply(
                lambda x: x[0].get('Type', 'Unknown') if isinstance(x, list) and x else 'Unknown'
            )
            
            # Compliance category
            def map_compliance_category(title):
                if pd.isna(title):
                    return 'Unknown'
                title_lower = str(title).lower()
                if 'encryption' in title_lower:
                    return 'Data Protection'
                elif 'mfa' in title_lower:
                    return 'Access Control'
                elif 'public' in title_lower:
                    return 'Network Security'
                elif 'logging' in title_lower:
                    return 'Audit & Monitoring'
                else:
                    return 'General Security'
            
            df['ComplianceCategory'] = df['Title'].apply(map_compliance_category)
        
        print(f"✅ Processed {len(df)} findings for Excel export")
        return df
        
    except Exception as e:
        print(f"❌ Error processing findings data: {e}")
        return pd.DataFrame()

def export_to_csv(df, filename_prefix="grc_findings"):
    """
    Export DataFrame to CSV with metadata header.
    
    CSV is a simple, universal format that works everywhere.
    This function adds metadata headers for context.
    
    Parameters:
    df (pandas.DataFrame): Data to export
    filename_prefix (str): Prefix for the output filename
    
    Returns:
    str: Path to the created CSV file
    """
    # GRC CONTEXT: CSV files are universal and work with any tool
    # Adding metadata helps recipients understand the data context
    
    if df.empty:
        print("❌ No data to export to CSV")
        return None
    
    # Create filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f"{filename_prefix}_{timestamp}.csv"
    
    print(f"📊 Exporting to CSV: {csv_filename}")
    
    try:
        # Create metadata header
        metadata_lines = [
            f"# GRC Findings Report",
            f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"# Total Records: {len(df)}",
            f"# Columns: {len(df.columns)}",
            f"# Source: AWS Security Hub Findings",
            f"#"
        ]
        
        # Write metadata and data
        with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
            # Write metadata header
            for line in metadata_lines:
                f.write(line + '\n')
            
            # Write DataFrame
            df.to_csv(f, index=False)
        
        print(f"✅ CSV export complete: {len(df)} rows, {len(df.columns)} columns")
        return csv_filename
        
    except Exception as e:
        print(f"❌ Error exporting CSV: {e}")
        return None

def export_to_excel(df, filename_prefix="grc_findings_report"):
    """
    Export DataFrame to Excel with multiple sheets and professional formatting.
    
    This creates a comprehensive Excel workbook with multiple sheets
    for different audiences (executives, technical teams, auditors).
    
    Parameters:
    df (pandas.DataFrame): Data to export
    filename_prefix (str): Prefix for the output filename
    
    Returns:
    str: Path to the created Excel file
    """
    # GRC CONTEXT: Excel reports are the gold standard for business reporting
    # Multiple sheets serve different audiences with appropriate detail levels
    
    if df.empty:
        print("❌ No data to export to Excel")
        return None
    
    if not EXCEL_AVAILABLE:
        print("❌ openpyxl not available - cannot create Excel files")
        return None
    
    # Create filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    excel_filename = f"{filename_prefix}_{timestamp}.xlsx"
    
    print(f"📊 Creating Excel workbook: {excel_filename}")
    
    try:
        # Create Excel writer object
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            
            # Sheet 1: Executive Summary
            create_executive_summary_sheet(df, writer)
            
            # Sheet 2: Detailed Findings
            create_detailed_findings_sheet(df, writer)
            
            # Sheet 3: By Severity
            create_severity_analysis_sheet(df, writer)
            
            # Sheet 4: By Resource Type
            create_resource_analysis_sheet(df, writer)
            
            # Sheet 5: SLA Violations
            create_sla_violations_sheet(df, writer)
            
            # Sheet 6: Raw Data
            create_raw_data_sheet(df, writer)
        
        # Apply advanced formatting
        apply_advanced_formatting(excel_filename)
        
        print(f"✅ Excel export complete: {excel_filename}")
        return excel_filename
        
    except Exception as e:
        print(f"❌ Error exporting Excel: {e}")
        return None

def create_executive_summary_sheet(df, writer):
    """
    Create executive summary sheet with key metrics and charts.
    
    Parameters:
    df (pandas.DataFrame): Source data
    writer (pd.ExcelWriter): Excel writer object
    """
    print("   Creating Executive Summary sheet...")
    
    # Calculate key metrics
    total_findings = len(df)
    critical_findings = len(df[df['Severity.Label'] == 'CRITICAL'])
    high_findings = len(df[df['Severity.Label'] == 'HIGH'])
    sla_violations = df['SLAViolation'].sum() if 'SLAViolation' in df.columns else 0
    avg_age = df['AgeDays'].mean() if 'AgeDays' in df.columns else 0
    
    # Create summary data
    summary_data = {
        'Metric': [
            'Total Findings',
            'Critical Findings',
            'High Severity Findings',
            'SLA Violations',
            'Average Age (Days)',
            'Compliance Categories',
            'Affected Resource Types'
        ],
        'Value': [
            total_findings,
            critical_findings,
            high_findings,
            int(sla_violations),
            round(avg_age, 1),
            df['ComplianceCategory'].nunique() if 'ComplianceCategory' in df.columns else 0,
            df['ResourceType'].nunique() if 'ResourceType' in df.columns else 0
        ],
        'Status': [
            'Total',
            '🚨 Urgent' if critical_findings > 0 else '✅ Good',
            '⚠️ Review' if high_findings > 5 else '✅ Good',
            '❌ Action Needed' if sla_violations > 0 else '✅ Good',
            '⚠️ Review' if avg_age > 30 else '✅ Good',
            'Info',
            'Info'
        ]
    }
    
    summary_df = pd.DataFrame(summary_data)
    summary_df.to_excel(writer, sheet_name='Executive Summary', index=False, startrow=2)
    
    # Add severity breakdown
    if 'Severity.Label' in df.columns:
        severity_breakdown = df['Severity.Label'].value_counts().reset_index()
        severity_breakdown.columns = ['Severity', 'Count']
        severity_breakdown.to_excel(writer, sheet_name='Executive Summary', index=False, startrow=12)

def create_detailed_findings_sheet(df, writer):
    """
    Create detailed findings sheet for technical teams.
    
    Parameters:
    df (pandas.DataFrame): Source data
    writer (pd.ExcelWriter): Excel writer object
    """
    print("   Creating Detailed Findings sheet...")
    
    # Select key columns for detailed view
    detail_columns = [
        'Title', 'Severity.Label', 'ResourceName', 'ResourceType',
        'AgeDays', 'SLAViolation', 'PriorityScore', 'ComplianceCategory'
    ]
    
    # Filter to available columns
    available_columns = [col for col in detail_columns if col in df.columns]
    
    if available_columns:
        detail_df = df[available_columns].copy()
        
        # Sort by priority score (highest first)
        if 'PriorityScore' in detail_df.columns:
            detail_df = detail_df.sort_values('PriorityScore', ascending=False)
        
        detail_df.to_excel(writer, sheet_name='Detailed Findings', index=False)
    else:
        # Fallback to basic columns
        basic_columns = ['Title', 'Severity.Label']
        available_basic = [col for col in basic_columns if col in df.columns]
        if available_basic:
            df[available_basic].to_excel(writer, sheet_name='Detailed Findings', index=False)

def create_severity_analysis_sheet(df, writer):
    """
    Create severity analysis sheet with breakdowns by severity level.
    
    Parameters:
    df (pandas.DataFrame): Source data
    writer (pd.ExcelWriter): Excel writer object
    """
    print("   Creating Severity Analysis sheet...")
    
    if 'Severity.Label' not in df.columns:
        return
    
    # Severity summary
    severity_summary = df.groupby('Severity.Label').agg({
        'Title': 'count',
        'AgeDays': 'mean' if 'AgeDays' in df.columns else 'size',
        'SLAViolation': 'sum' if 'SLAViolation' in df.columns else 'size'
    }).round(1)
    
    severity_summary.columns = ['Count', 'Avg Age (Days)', 'SLA Violations']
    severity_summary.to_excel(writer, sheet_name='Severity Analysis', startrow=1)
    
    # Detailed breakdown by severity and category
    if 'ComplianceCategory' in df.columns:
        severity_category = pd.crosstab(
            df['Severity.Label'], 
            df['ComplianceCategory'], 
            margins=True
        )
        severity_category.to_excel(writer, sheet_name='Severity Analysis', startrow=10)

def create_resource_analysis_sheet(df, writer):
    """
    Create resource analysis sheet showing issues by resource type.
    
    Parameters:
    df (pandas.DataFrame): Source data
    writer (pd.ExcelWriter): Excel writer object
    """
    print("   Creating Resource Analysis sheet...")
    
    if 'ResourceType' not in df.columns:
        return
    
    # Resource type summary
    resource_summary = df.groupby('ResourceType').agg({
        'Title': 'count',
        'SeverityLevel': 'mean' if 'SeverityLevel' in df.columns else 'size',
        'AgeDays': 'mean' if 'AgeDays' in df.columns else 'size'
    }).round(1)
    
    resource_summary.columns = ['Finding Count', 'Avg Severity', 'Avg Age (Days)']
    resource_summary = resource_summary.sort_values('Finding Count', ascending=False)
    resource_summary.to_excel(writer, sheet_name='Resource Analysis', startrow=1)

def create_sla_violations_sheet(df, writer):
    """
    Create SLA violations sheet for compliance tracking.
    
    Parameters:
    df (pandas.DataFrame): Source data
    writer (pd.ExcelWriter): Excel writer object
    """
    print("   Creating SLA Violations sheet...")
    
    if 'SLAViolation' not in df.columns:
        return
    
    # Filter to SLA violations only
    sla_violations = df[df['SLAViolation'] == True].copy()
    
    if sla_violations.empty:
        # Create a message sheet
        no_violations_df = pd.DataFrame({
            'Message': ['✅ No SLA violations found!'],
            'Details': ['All findings are within their SLA thresholds.']
        })
        no_violations_df.to_excel(writer, sheet_name='SLA Violations', index=False)
        return
    
    # Select relevant columns for SLA violations
    sla_columns = [
        'Title', 'Severity.Label', 'ResourceName', 'AgeDays', 'ComplianceCategory'
    ]
    available_sla_columns = [col for col in sla_columns if col in sla_violations.columns]
    
    if available_sla_columns:
        sla_violations[available_sla_columns].to_excel(
            writer, sheet_name='SLA Violations', index=False
        )

def create_raw_data_sheet(df, writer):
    """
    Create raw data sheet with all available data.
    
    Parameters:
    df (pandas.DataFrame): Source data
    writer (pd.ExcelWriter): Excel writer object
    """
    print("   Creating Raw Data sheet...")
    
    # Export all data for technical analysis
    df.to_excel(writer, sheet_name='Raw Data', index=False)

def apply_advanced_formatting(excel_filename):
    """
    Apply professional formatting to the Excel workbook.
    
    This function adds colors, fonts, borders, and other formatting
    to make the Excel report look professional and easy to read.
    
    Parameters:
    excel_filename (str): Path to the Excel file to format
    """
    if not EXCEL_AVAILABLE:
        return
    
    print("   Applying professional formatting...")
    
    try:
        from openpyxl import load_workbook
        
        # Load the workbook
        wb = load_workbook(excel_filename)
        
        # Define styles
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Format each sheet
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            
            # Auto-adjust column widths
            auto_adjust_column_widths(ws)
            
            # Format headers (first row)
            if ws.max_row > 0:
                for cell in ws[1]:
                    if cell.value:
                        cell.font = header_font
                        cell.fill = header_fill
                        cell.border = border
                        cell.alignment = Alignment(horizontal='center')
            
            # Add borders to data cells
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=ws.max_column):
                for cell in row:
                    cell.border = border
        
        # Save the formatted workbook
        wb.save(excel_filename)
        
    except Exception as e:
        print(f"   ⚠️  Could not apply advanced formatting: {e}")

def auto_adjust_column_widths(worksheet):
    """
    Automatically adjust column widths based on content.
    
    Parameters:
    worksheet: openpyxl worksheet object
    """
    if not EXCEL_AVAILABLE:
        return
    
    try:
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            
            for cell in column:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            
            # Set width with some padding, but cap at reasonable maximum
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
            
    except Exception as e:
        print(f"   ⚠️  Could not auto-adjust column widths: {e}")

def create_executive_summary_sheet_with_charts(df, writer):
    """
    Create executive summary with embedded charts (advanced feature).
    
    Parameters:
    df (pandas.DataFrame): Source data
    writer (pd.ExcelWriter): Excel writer object
    """
    if not EXCEL_AVAILABLE:
        return
    
    print("   Creating charts for executive summary...")
    
    try:
        # This would add pie charts and bar charts to the executive summary
        # Implementation would require more advanced openpyxl chart creation
        pass
    except Exception as e:
        print(f"   ⚠️  Could not create charts: {e}")

def demonstrate_excel_export_workflow():
    """
    Demonstrate the complete Excel export workflow for GRC reporting.
    """
    print("📊 Excel Export and Reporting Workflow")
    print("=" * 50)
    
    # Step 1: Load and process data
    print("\n1. Loading and processing findings data...")
    df = load_and_process_findings_data()
    
    if df.empty:
        print("❌ No data available for export")
        return
    
    # Step 2: Create output directory
    print("\n2. Preparing output directory...")
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"   Created directory: {output_dir}")
    
    # Step 3: Export to CSV
    print("\n3. Exporting to CSV...")
    csv_file = export_to_csv(df, f"{output_dir}/grc_findings")
    
    # Step 4: Export to Excel
    print("\n4. Exporting to Excel with multiple sheets...")
    excel_file = export_to_excel(df, f"{output_dir}/grc_findings_report")
    
    # Step 5: Generate summary
    print("\n5. Export summary...")
    if csv_file:
        print(f"   ✅ CSV Report: {csv_file}")
    if excel_file:
        print(f"   ✅ Excel Report: {excel_file}")
        print(f"      - Executive Summary sheet for management")
        print(f"      - Detailed Findings sheet for technical teams")
        print(f"      - Severity Analysis sheet for risk assessment")
        print(f"      - Resource Analysis sheet for remediation planning")
        print(f"      - SLA Violations sheet for compliance tracking")
        print(f"      - Raw Data sheet for technical analysis")
    
    # Step 6: Provide next steps
    print("\n6. Next steps for report distribution...")
    print("   📧 Email Excel report to executives and compliance team")
    print("   📋 Use CSV data for further analysis or database import")
    print("   📊 Create PowerBI/Tableau dashboards from Excel data")
    print("   🔄 Schedule automated report generation")

def main():
    """
    Main function demonstrating Excel export capabilities for GRC.
    """
    print("📊 Professional Excel Export and Reporting")
    print("=" * 50)
    
    # Check dependencies
    if not EXCEL_AVAILABLE:
        print("⚠️  Note: openpyxl not available - some features will be limited")
        print("   Install with: pip install openpyxl")
    
    # Run the complete workflow
    demonstrate_excel_export_workflow()
    
    print("\n✅ Lesson 7 Complete!")
    print("💡 Key Takeaway: Professional Excel reports serve different audiences.")
    print("   Use multiple sheets, formatting, and metadata for maximum impact.")

"""
CHALLENGE:
1. Create a function called generate_audit_package() that:
   - Creates separate Excel files for different audit frameworks (SOC 2, PCI DSS, ISO 27001)
   - Maps findings to specific control requirements
   - Includes evidence collection sheets and remediation tracking
   - Generates audit-ready documentation packages

2. Add a function called create_dashboard_workbook() that:
   - Creates an Excel dashboard with embedded charts and pivot tables
   - Includes trend analysis and comparative metrics
   - Uses conditional formatting to highlight risks
   - Creates interactive elements for executives

3. Create a function called schedule_automated_reports() that:
   - Sets up automated report generation on a schedule
   - Emails reports to stakeholders automatically
   - Tracks report delivery and acknowledgments
   - Maintains historical report archives

4. BONUS: Add integration with PowerBI or Tableau to create interactive
   dashboards that automatically refresh from your Excel exports.
"""

if __name__ == "__main__":
    main()
