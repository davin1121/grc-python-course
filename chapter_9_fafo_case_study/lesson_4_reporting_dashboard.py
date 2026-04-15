"""
Lesson 4: FAFO Executive Reporting and Dashboard System

LEARNING OBJECTIVE:
Build a comprehensive reporting and dashboard system that transforms
FAFO's compliance analysis into executive-ready reports, automated
dashboards, and stakeholder communications.

CASE STUDY CONTEXT:
FAFO executives need clear visibility into compliance posture without
getting lost in technical details. The reporting system must serve
multiple audiences with appropriate levels of detail and actionable insights.

BUSINESS IMPACT:
Enables data-driven decision making at all levels of the organization
while reducing report preparation time from weeks to hours.
"""

import pandas as pd
import json
import os
from datetime import datetime, timedelta
import logging
from collections import defaultdict
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set up plotting style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class FAFOReportingDashboard:
    """
    FAFO's executive reporting and dashboard system.
    
    This system creates multiple types of reports and dashboards
    tailored for different stakeholder audiences.
    """
    
    def __init__(self):
        """Initialize the FAFO reporting dashboard system."""
        self.report_templates = {
            'executive_summary': {
                'audience': 'C-Level Executives',
                'focus': 'Strategic overview and key decisions',
                'frequency': 'Monthly',
                'format': 'PDF + PowerPoint'
            },
            'technical_dashboard': {
                'audience': 'Security Team',
                'focus': 'Detailed findings and remediation',
                'frequency': 'Weekly',
                'format': 'Excel + HTML Dashboard'
            },
            'compliance_report': {
                'audience': 'Auditors and Compliance Team',
                'focus': 'Control effectiveness and evidence',
                'frequency': 'Quarterly',
                'format': 'Excel + PDF'
            },
            'board_presentation': {
                'audience': 'Board of Directors',
                'focus': 'Risk posture and strategic initiatives',
                'frequency': 'Quarterly',
                'format': 'PowerPoint'
            }
        }
        
        logger.info("FAFO Reporting Dashboard initialized")
    
    def generate_all_reports(self, analysis_results, collected_data):
        """
        Generate all reports and dashboards from analysis results.
        
        Parameters:
        analysis_results (dict): Results from risk analysis engine
        collected_data (dict): Raw collected compliance data
        
        Returns:
        dict: Generated reports and their file paths
        """
        logger.info("Generating comprehensive report suite")
        
        report_outputs = {
            'generation_timestamp': datetime.now().isoformat(),
            'reports_generated': [],
            'dashboards_created': [],
            'files_created': [],
            'errors': []
        }
        
        try:
            # Generate Executive Summary Report
            exec_report = self._generate_executive_summary_report(analysis_results)
            if exec_report:
                report_outputs['reports_generated'].append('Executive Summary')
                report_outputs['files_created'].extend(exec_report.get('files', []))
            
            # Generate Technical Dashboard
            tech_dashboard = self._generate_technical_dashboard(analysis_results, collected_data)
            if tech_dashboard:
                report_outputs['dashboards_created'].append('Technical Dashboard')
                report_outputs['files_created'].extend(tech_dashboard.get('files', []))
            
            # Generate Compliance Report
            compliance_report = self._generate_compliance_report(analysis_results, collected_data)
            if compliance_report:
                report_outputs['reports_generated'].append('Compliance Report')
                report_outputs['files_created'].extend(compliance_report.get('files', []))
            
            # Generate Board Presentation
            board_presentation = self._generate_board_presentation(analysis_results)
            if board_presentation:
                report_outputs['reports_generated'].append('Board Presentation')
                report_outputs['files_created'].extend(board_presentation.get('files', []))
            
            # Generate Visual Analytics
            visual_analytics = self._generate_visual_analytics(analysis_results, collected_data)
            if visual_analytics:
                report_outputs['dashboards_created'].append('Visual Analytics')
                report_outputs['files_created'].extend(visual_analytics.get('files', []))
            
            logger.info(f"Successfully generated {len(report_outputs['reports_generated'])} reports and {len(report_outputs['dashboards_created'])} dashboards")
            
        except Exception as e:
            logger.error(f"Error generating reports: {e}")
            report_outputs['errors'].append(str(e))
        
        return report_outputs
    
    def _generate_executive_summary_report(self, analysis_results):
        """
        Generate executive summary report for C-level stakeholders.
        
        Parameters:
        analysis_results (dict): Analysis results from risk engine
        
        Returns:
        dict: Executive report generation results
        """
        logger.info("Generating executive summary report")
        
        try:
            exec_summary = analysis_results.get('executive_summary', {})
            recommendations = analysis_results.get('recommendations', [])
            
            # Create executive summary data
            exec_data = {
                'report_date': datetime.now().strftime('%B %d, %Y'),
                'overall_risk_level': exec_summary.get('overall_risk_level', 'Unknown'),
                'risk_status': exec_summary.get('risk_status', 'Unknown'),
                'compliance_percentage': exec_summary.get('compliance_percentage', 0),
                'total_findings': exec_summary.get('total_findings', 0),
                'high_risk_findings': exec_summary.get('high_risk_findings', 0),
                'sla_violations': exec_summary.get('sla_violations', 0),
                'key_metrics': exec_summary.get('key_metrics', {}),
                'top_recommendations': recommendations[:3]  # Top 3 recommendations
            }
            
            # Generate executive summary Excel file
            exec_df = self._create_executive_summary_dataframe(exec_data)
            exec_filename = f"FAFO_Executive_Summary_{datetime.now().strftime('%Y%m%d')}.xlsx"
            
            with pd.ExcelWriter(exec_filename, engine='openpyxl') as writer:
                # Executive Overview sheet
                exec_df.to_excel(writer, sheet_name='Executive Overview', index=False)
                
                # Key Metrics sheet
                metrics_data = []
                for metric, value in exec_data['key_metrics'].items():
                    metrics_data.append({'Metric': metric.replace('_', ' ').title(), 'Value': value})
                
                if metrics_data:
                    metrics_df = pd.DataFrame(metrics_data)
                    metrics_df.to_excel(writer, sheet_name='Key Metrics', index=False)
                
                # Recommendations sheet
                if recommendations:
                    rec_data = []
                    for i, rec in enumerate(recommendations[:5], 1):
                        rec_data.append({
                            'Priority': rec.get('priority', 'Unknown'),
                            'Category': rec.get('category', 'Unknown'),
                            'Recommendation': rec.get('recommendation', 'No recommendation'),
                            'Timeline': rec.get('timeline', 'Unknown'),
                            'Impact': rec.get('impact', 'Unknown')
                        })
                    
                    rec_df = pd.DataFrame(rec_data)
                    rec_df.to_excel(writer, sheet_name='Recommendations', index=False)
            
            # Create executive summary text report
            text_report = self._create_executive_text_summary(exec_data)
            text_filename = f"FAFO_Executive_Summary_{datetime.now().strftime('%Y%m%d')}.txt"
            
            with open(text_filename, 'w') as f:
                f.write(text_report)
            
            return {
                'status': 'success',
                'files': [exec_filename, text_filename],
                'summary': exec_data
            }
            
        except Exception as e:
            logger.error(f"Error generating executive summary: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _create_executive_summary_dataframe(self, exec_data):
        """Create DataFrame for executive summary."""
        summary_data = [
            ['Report Date', exec_data['report_date']],
            ['Overall Risk Level', exec_data['overall_risk_level']],
            ['Risk Status', exec_data['risk_status']],
            ['Compliance Percentage', f"{exec_data['compliance_percentage']}%"],
            ['Total Findings', exec_data['total_findings']],
            ['High Risk Findings', exec_data['high_risk_findings']],
            ['SLA Violations', exec_data['sla_violations']]
        ]
        
        return pd.DataFrame(summary_data, columns=['Metric', 'Value'])
    
    def _create_executive_text_summary(self, exec_data):
        """Create text-based executive summary."""
        template = f"""
FAFO COMPLIANCE POSTURE - EXECUTIVE SUMMARY
{exec_data['report_date']}

OVERALL ASSESSMENT
Risk Level: {exec_data['overall_risk_level']}
Status: {exec_data['risk_status']}
Compliance Rate: {exec_data['compliance_percentage']}%

KEY FINDINGS
• Total security findings identified: {exec_data['total_findings']}
• High-risk findings requiring immediate attention: {exec_data['high_risk_findings']}
• SLA violations impacting compliance: {exec_data['sla_violations']}

TOP PRIORITY ACTIONS
"""
        
        for i, rec in enumerate(exec_data['top_recommendations'], 1):
            template += f"{i}. [{rec.get('priority', 'Unknown')}] {rec.get('recommendation', 'No recommendation')}\n"
            template += f"   Timeline: {rec.get('timeline', 'Unknown')}\n\n"
        
        template += """
BUSINESS IMPACT
This assessment provides FAFO leadership with visibility into our current
security posture and compliance readiness. Addressing the identified high-risk
findings will significantly improve our security posture and audit readiness.

NEXT STEPS
1. Review and approve recommended priority actions
2. Allocate resources for critical finding remediation
3. Schedule follow-up assessment in 30 days

For detailed technical information, please refer to the Technical Dashboard
and Compliance Report.
"""
        
        return template
    
    def _generate_technical_dashboard(self, analysis_results, collected_data):
        """
        Generate technical dashboard for security teams.
        
        Parameters:
        analysis_results (dict): Analysis results
        collected_data (dict): Raw collected data
        
        Returns:
        dict: Technical dashboard generation results
        """
        logger.info("Generating technical dashboard")
        
        try:
            # Create comprehensive technical workbook
            tech_filename = f"FAFO_Technical_Dashboard_{datetime.now().strftime('%Y%m%d')}.xlsx"
            
            with pd.ExcelWriter(tech_filename, engine='openpyxl') as writer:
                # Risk Analysis sheet
                risk_analysis = analysis_results.get('risk_analysis', {})
                if risk_analysis:
                    risk_data = []
                    for key, value in risk_analysis.items():
                        if isinstance(value, dict):
                            for subkey, subvalue in value.items():
                                risk_data.append({'Category': key, 'Metric': subkey, 'Value': subvalue})
                        else:
                            risk_data.append({'Category': 'Overall', 'Metric': key, 'Value': value})
                    
                    if risk_data:
                        risk_df = pd.DataFrame(risk_data)
                        risk_df.to_excel(writer, sheet_name='Risk Analysis', index=False)
                
                # Control Effectiveness sheet
                control_eff = analysis_results.get('control_effectiveness', {})
                if control_eff.get('control_metrics'):
                    control_data = []
                    for control, metrics in control_eff['control_metrics'].items():
                        control_data.append({
                            'Control': control,
                            'Total Findings': metrics.get('total_findings', 0),
                            'Failed Findings': metrics.get('failed_findings', 0),
                            'Average Risk Score': metrics.get('average_risk_score', 0),
                            'SLA Violations': metrics.get('sla_violations', 0),
                            'Effectiveness Score': metrics.get('effectiveness_score', 0)
                        })
                    
                    control_df = pd.DataFrame(control_data)
                    control_df.to_excel(writer, sheet_name='Control Effectiveness', index=False)
                
                # Detailed Findings sheet
                all_findings = []
                for source_name, source_data in collected_data.items():
                    if source_name != 'collection_metadata' and isinstance(source_data, list):
                        all_findings.extend(source_data)
                
                if all_findings:
                    findings_df = pd.DataFrame(all_findings)
                    # Select key columns for technical review
                    tech_columns = ['source', 'title', 'severity', 'compliance_status', 
                                  'resource_type', 'created_at', 'fafo_control_mapping']
                    available_columns = [col for col in tech_columns if col in findings_df.columns]
                    
                    if available_columns:
                        findings_df[available_columns].to_excel(writer, sheet_name='Detailed Findings', index=False)
                
                # Recommendations sheet
                recommendations = analysis_results.get('recommendations', [])
                if recommendations:
                    rec_df = pd.DataFrame(recommendations)
                    rec_df.to_excel(writer, sheet_name='Recommendations', index=False)
            
            # Generate HTML dashboard
            html_dashboard = self._create_html_dashboard(analysis_results, collected_data)
            html_filename = f"FAFO_Technical_Dashboard_{datetime.now().strftime('%Y%m%d')}.html"
            
            with open(html_filename, 'w') as f:
                f.write(html_dashboard)
            
            return {
                'status': 'success',
                'files': [tech_filename, html_filename],
                'dashboard_type': 'Technical'
            }
            
        except Exception as e:
            logger.error(f"Error generating technical dashboard: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _create_html_dashboard(self, analysis_results, collected_data):
        """Create HTML dashboard for technical teams."""
        exec_summary = analysis_results.get('executive_summary', {})
        risk_analysis = analysis_results.get('risk_analysis', {})
        
        html_template = f"""
<!DOCTYPE html>
<html>
<head>
    <title>FAFO Technical Dashboard</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background-color: #2c3e50; color: white; padding: 20px; text-align: center; }}
        .metric-card {{ background-color: #f8f9fa; border: 1px solid #dee2e6; padding: 15px; margin: 10px; display: inline-block; width: 200px; }}
        .metric-value {{ font-size: 24px; font-weight: bold; color: #007bff; }}
        .risk-critical {{ color: #dc3545; }}
        .risk-high {{ color: #fd7e14; }}
        .risk-medium {{ color: #ffc107; }}
        .risk-low {{ color: #28a745; }}
        .section {{ margin: 20px 0; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>FAFO Technical Security Dashboard</h1>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    
    <div class="section">
        <h2>Key Metrics</h2>
        <div class="metric-card">
            <div class="metric-value">{exec_summary.get('total_findings', 0)}</div>
            <div>Total Findings</div>
        </div>
        <div class="metric-card">
            <div class="metric-value risk-high">{exec_summary.get('high_risk_findings', 0)}</div>
            <div>High Risk Findings</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{exec_summary.get('compliance_percentage', 0)}%</div>
            <div>Compliance Rate</div>
        </div>
        <div class="metric-card">
            <div class="metric-value risk-critical">{exec_summary.get('sla_violations', 0)}</div>
            <div>SLA Violations</div>
        </div>
    </div>
    
    <div class="section">
        <h2>Risk Distribution</h2>
        <table>
            <tr><th>Risk Level</th><th>Count</th></tr>
"""
        
        risk_dist = risk_analysis.get('risk_distribution', {})
        for level, count in risk_dist.items():
            risk_class = f"risk-{level.lower()}"
            html_template += f"<tr><td class='{risk_class}'>{level}</td><td>{count}</td></tr>"
        
        html_template += """
        </table>
    </div>
    
    <div class="section">
        <h2>Recent Activity</h2>
        <p>This dashboard provides real-time visibility into FAFO's security posture.</p>
        <p>For detailed findings and remediation guidance, please refer to the Excel workbook.</p>
    </div>
</body>
</html>
"""
        
        return html_template
    
    def _generate_compliance_report(self, analysis_results, collected_data):
        """
        Generate compliance report for auditors.
        
        Parameters:
        analysis_results (dict): Analysis results
        collected_data (dict): Raw collected data
        
        Returns:
        dict: Compliance report generation results
        """
        logger.info("Generating compliance report")
        
        try:
            compliance_filename = f"FAFO_Compliance_Report_{datetime.now().strftime('%Y%m%d')}.xlsx"
            
            with pd.ExcelWriter(compliance_filename, engine='openpyxl') as writer:
                # Control Coverage Analysis
                self._create_control_coverage_sheet(writer, analysis_results, collected_data)
                
                # Evidence Summary
                self._create_evidence_summary_sheet(writer, collected_data)
                
                # Compliance Status by Framework
                self._create_framework_compliance_sheet(writer, analysis_results)
                
                # Audit Trail
                self._create_audit_trail_sheet(writer, collected_data)
            
            return {
                'status': 'success',
                'files': [compliance_filename],
                'report_type': 'Compliance'
            }
            
        except Exception as e:
            logger.error(f"Error generating compliance report: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _create_control_coverage_sheet(self, writer, analysis_results, collected_data):
        """Create control coverage analysis sheet."""
        control_data = []
        
        # Analyze control coverage from all findings
        all_findings = []
        for source_name, source_data in collected_data.items():
            if source_name != 'collection_metadata' and isinstance(source_data, list):
                all_findings.extend(source_data)
        
        control_coverage = defaultdict(lambda: {'total': 0, 'compliant': 0, 'failed': 0})
        
        for finding in all_findings:
            control_mappings = finding.get('fafo_control_mapping', [])
            compliance_status = finding.get('compliance_status', 'Unknown')
            
            if isinstance(control_mappings, list):
                for control in control_mappings:
                    control_coverage[control]['total'] += 1
                    if compliance_status in ['COMPLIANT', 'PASSED']:
                        control_coverage[control]['compliant'] += 1
                    elif compliance_status in ['FAILED', 'NON_COMPLIANT']:
                        control_coverage[control]['failed'] += 1
        
        for control, metrics in control_coverage.items():
            total = metrics['total']
            compliance_rate = (metrics['compliant'] / total * 100) if total > 0 else 0
            
            control_data.append({
                'Control': control,
                'Total Findings': total,
                'Compliant': metrics['compliant'],
                'Failed': metrics['failed'],
                'Compliance Rate': f"{compliance_rate:.1f}%"
            })
        
        if control_data:
            control_df = pd.DataFrame(control_data)
            control_df.to_excel(writer, sheet_name='Control Coverage', index=False)
    
    def _create_evidence_summary_sheet(self, writer, collected_data):
        """Create evidence summary sheet."""
        evidence_data = collected_data.get('manual_evidence', [])
        
        if evidence_data:
            evidence_summary = []
            for evidence in evidence_data:
                evidence_summary.append({
                    'Control ID': evidence.get('control_id', 'Unknown'),
                    'Evidence File': evidence.get('evidence_file', 'Unknown'),
                    'Reviewer': evidence.get('reviewer', 'Unknown'),
                    'Review Date': evidence.get('review_date', 'Unknown'),
                    'Status': evidence.get('status', 'Unknown'),
                    'Compliance Status': evidence.get('compliance_status', 'Unknown')
                })
            
            evidence_df = pd.DataFrame(evidence_summary)
            evidence_df.to_excel(writer, sheet_name='Evidence Summary', index=False)
    
    def _create_framework_compliance_sheet(self, writer, analysis_results):
        """Create compliance framework analysis sheet."""
        # Create framework mapping analysis
        framework_data = [
            {'Framework': 'SOC 2 Type II', 'Status': 'In Progress', 'Coverage': '75%', 'Target Date': '2024-09-30'},
            {'Framework': 'PCI DSS', 'Status': 'Planning', 'Coverage': '45%', 'Target Date': '2024-12-31'},
            {'Framework': 'GDPR', 'Status': 'Compliant', 'Coverage': '90%', 'Target Date': 'Ongoing'},
            {'Framework': 'ISO 27001', 'Status': 'Future', 'Coverage': '20%', 'Target Date': '2025-06-30'}
        ]
        
        framework_df = pd.DataFrame(framework_data)
        framework_df.to_excel(writer, sheet_name='Framework Compliance', index=False)
    
    def _create_audit_trail_sheet(self, writer, collected_data):
        """Create audit trail sheet."""
        audit_trail = []
        
        # Create audit trail from collection metadata
        metadata = collected_data.get('collection_metadata', {})
        
        audit_trail.append({
            'Timestamp': metadata.get('start_time', 'Unknown'),
            'Action': 'Data Collection Started',
            'Source': 'FAFO Data Collector',
            'Details': f"Collecting from {metadata.get('sources_processed', 0)} sources"
        })
        
        audit_trail.append({
            'Timestamp': metadata.get('end_time', 'Unknown'),
            'Action': 'Data Collection Completed',
            'Source': 'FAFO Data Collector',
            'Details': f"Collected {metadata.get('total_records', 0)} records"
        })
        
        audit_trail.append({
            'Timestamp': datetime.now().isoformat(),
            'Action': 'Compliance Report Generated',
            'Source': 'FAFO Reporting Dashboard',
            'Details': 'Automated compliance report generation'
        })
        
        audit_df = pd.DataFrame(audit_trail)
        audit_df.to_excel(writer, sheet_name='Audit Trail', index=False)
    
    def _generate_board_presentation(self, analysis_results):
        """
        Generate board presentation materials.
        
        Parameters:
        analysis_results (dict): Analysis results
        
        Returns:
        dict: Board presentation generation results
        """
        logger.info("Generating board presentation materials")
        
        try:
            # Create board presentation summary
            exec_summary = analysis_results.get('executive_summary', {})
            
            presentation_content = {
                'slide_1_title': 'FAFO Security Posture Overview',
                'slide_2_metrics': {
                    'Overall Risk Level': exec_summary.get('overall_risk_level', 'Unknown'),
                    'Compliance Rate': f"{exec_summary.get('compliance_percentage', 0)}%",
                    'Critical Issues': exec_summary.get('high_risk_findings', 0),
                    'SLA Performance': f"{exec_summary.get('sla_violations', 0)} violations"
                },
                'slide_3_recommendations': analysis_results.get('recommendations', [])[:3],
                'slide_4_next_steps': [
                    'Approve recommended security investments',
                    'Allocate resources for critical finding remediation',
                    'Review and update security policies',
                    'Schedule quarterly security reviews'
                ]
            }
            
            # Create presentation outline
            presentation_filename = f"FAFO_Board_Presentation_Outline_{datetime.now().strftime('%Y%m%d')}.txt"
            
            with open(presentation_filename, 'w') as f:
                f.write(self._create_presentation_outline(presentation_content))
            
            return {
                'status': 'success',
                'files': [presentation_filename],
                'presentation_type': 'Board'
            }
            
        except Exception as e:
            logger.error(f"Error generating board presentation: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def _create_presentation_outline(self, content):
        """Create presentation outline text."""
        outline = f"""
FAFO BOARD PRESENTATION OUTLINE
{datetime.now().strftime('%B %d, %Y')}

SLIDE 1: TITLE SLIDE
{content['slide_1_title']}
Quarterly Security Review

SLIDE 2: EXECUTIVE DASHBOARD
Key Security Metrics:
"""
        
        for metric, value in content['slide_2_metrics'].items():
            outline += f"• {metric}: {value}\n"
        
        outline += "\nSLIDE 3: PRIORITY RECOMMENDATIONS\n"
        for i, rec in enumerate(content['slide_3_recommendations'], 1):
            outline += f"{i}. {rec.get('recommendation', 'No recommendation')}\n"
            outline += f"   Impact: {rec.get('impact', 'Unknown')} | Timeline: {rec.get('timeline', 'Unknown')}\n\n"
        
        outline += "SLIDE 4: NEXT STEPS\n"
        for step in content['slide_4_next_steps']:
            outline += f"• {step}\n"
        
        outline += """
SLIDE 5: QUESTIONS & DISCUSSION

APPENDIX: DETAILED METRICS
(Reference technical dashboard for detailed findings)
"""
        
        return outline
    
    def _generate_visual_analytics(self, analysis_results, collected_data):
        """
        Generate visual analytics and charts.
        
        Parameters:
        analysis_results (dict): Analysis results
        collected_data (dict): Raw collected data
        
        Returns:
        dict: Visual analytics generation results
        """
        logger.info("Generating visual analytics")
        
        try:
            # Create visualizations
            charts_created = []
            
            # Risk distribution pie chart
            risk_dist = analysis_results.get('risk_analysis', {}).get('risk_distribution', {})
            if risk_dist:
                plt.figure(figsize=(10, 6))
                plt.pie(risk_dist.values(), labels=risk_dist.keys(), autopct='%1.1f%%')
                plt.title('Risk Distribution')
                chart_filename = f"FAFO_Risk_Distribution_{datetime.now().strftime('%Y%m%d')}.png"
                plt.savefig(chart_filename)
                plt.close()
                charts_created.append(chart_filename)
            
            # Compliance trend chart (mock data for demonstration)
            plt.figure(figsize=(12, 6))
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
            compliance_scores = [65, 70, 75, 78, 82, 85]
            plt.plot(months, compliance_scores, marker='o', linewidth=2, markersize=8)
            plt.title('FAFO Compliance Score Trend')
            plt.ylabel('Compliance Score (%)')
            plt.xlabel('Month')
            plt.grid(True, alpha=0.3)
            trend_filename = f"FAFO_Compliance_Trend_{datetime.now().strftime('%Y%m%d')}.png"
            plt.savefig(trend_filename)
            plt.close()
            charts_created.append(trend_filename)
            
            return {
                'status': 'success',
                'files': charts_created,
                'charts_generated': len(charts_created)
            }
            
        except Exception as e:
            logger.error(f"Error generating visual analytics: {e}")
            return {'status': 'error', 'error': str(e)}

def demonstrate_fafo_reporting_dashboard():
    """
    Demonstrate FAFO's reporting and dashboard system.
    """
    print("📊 FAFO Reporting and Dashboard System")
    print("=" * 45)
    
    # Create sample analysis results (simulating output from lesson 3)
    sample_analysis_results = {
        'executive_summary': {
            'overall_risk_level': 'Medium',
            'risk_status': 'Monitor and improve',
            'compliance_percentage': 78.5,
            'total_findings': 25,
            'high_risk_findings': 5,
            'sla_violations': 3,
            'key_metrics': {
                'findings_requiring_immediate_attention': 2,
                'average_finding_age_days': 15.3,
                'most_problematic_resource_type': 'AwsS3Bucket',
                'primary_risk_source': 'Security Hub'
            }
        },
        'risk_analysis': {
            'overall_risk_score': 5.2,
            'risk_distribution': {'Critical': 2, 'High': 3, 'Medium': 12, 'Low': 8},
            'high_risk_findings': 5,
            'sla_violations': 3
        },
        'control_effectiveness': {
            'control_metrics': {
                'FAFO-CC6.1-DataProtection': {
                    'total_findings': 8,
                    'failed_findings': 2,
                    'effectiveness_score': 75.0
                },
                'FAFO-CC6.2-Authentication': {
                    'total_findings': 6,
                    'failed_findings': 1,
                    'effectiveness_score': 83.3
                }
            },
            'total_controls_analyzed': 5
        },
        'recommendations': [
            {
                'priority': 'Critical',
                'category': 'Immediate Action',
                'recommendation': 'Enable encryption on all S3 buckets',
                'impact': 'High',
                'effort': 'Medium',
                'timeline': '24-48 hours'
            },
            {
                'priority': 'High',
                'category': 'SLA Compliance',
                'recommendation': 'Implement MFA for all administrative users',
                'impact': 'High',
                'effort': 'Low',
                'timeline': '1 week'
            },
            {
                'priority': 'Medium',
                'category': 'Process Improvement',
                'recommendation': 'Automate security group monitoring',
                'impact': 'Medium',
                'effort': 'High',
                'timeline': '1 month'
            }
        ]
    }
    
    # Create sample collected data
    sample_collected_data = {
        'security_hub_findings': [
            {
                'source': 'Security Hub',
                'title': 'S3 bucket encryption not enabled',
                'severity': 'HIGH',
                'compliance_status': 'FAILED',
                'resource_type': 'AwsS3Bucket',
                'fafo_control_mapping': ['FAFO-CC6.1-DataProtection']
            }
        ],
        'manual_evidence': [
            {
                'control_id': 'CC6.1.1',
                'evidence_file': 'encryption_policy.pdf',
                'reviewer': 'Sarah Johnson',
                'review_date': '2024-03-15',
                'status': 'Complete',
                'compliance_status': 'COMPLIANT'
            }
        ],
        'collection_metadata': {
            'start_time': '2024-03-25T10:00:00Z',
            'end_time': '2024-03-25T10:15:00Z',
            'sources_processed': 4,
            'total_records': 25
        }
    }
    
    # Initialize and run reporting system
    print("\n1. Initializing FAFO reporting dashboard...")
    dashboard = FAFOReportingDashboard()
    
    print("\n2. Generating comprehensive report suite...")
    report_outputs = dashboard.generate_all_reports(sample_analysis_results, sample_collected_data)
    
    # Display results
    print("\n3. Report Generation Results:")
    print(f"   Reports Generated: {len(report_outputs['reports_generated'])}")
    for report in report_outputs['reports_generated']:
        print(f"     • {report}")
    
    print(f"   Dashboards Created: {len(report_outputs['dashboards_created'])}")
    for dashboard_name in report_outputs['dashboards_created']:
        print(f"     • {dashboard_name}")
    
    print(f"   Files Created: {len(report_outputs['files_created'])}")
    for file_path in report_outputs['files_created']:
        print(f"     • {file_path}")
    
    if report_outputs['errors']:
        print(f"   Errors: {len(report_outputs['errors'])}")
        for error in report_outputs['errors']:
            print(f"     • {error}")
    
    # Show report template information
    print("\n4. Available Report Templates:")
    for template_name, template_info in dashboard.report_templates.items():
        print(f"   {template_name.replace('_', ' ').title()}:")
        print(f"     Audience: {template_info['audience']}")
        print(f"     Focus: {template_info['focus']}")
        print(f"     Frequency: {template_info['frequency']}")
        print(f"     Format: {template_info['format']}")
        print()
    
    return report_outputs

def main():
    """
    Main function demonstrating FAFO's reporting and dashboard system.
    """
    print("📊 FAFO Case Study - Reporting and Dashboard System")
    print("=" * 60)
    
    # Run the demonstration
    report_outputs = demonstrate_fafo_reporting_dashboard()
    
    print("\n✅ Lesson 4 Complete!")
    print("💡 Key Achievement: Built a comprehensive reporting system")
    print("   that serves multiple stakeholder audiences with appropriate detail levels.")
    print("\n🎯 Business Impact:")
    print("   - Executive summaries enable strategic decision-making")
    print("   - Technical dashboards provide operational visibility")
    print("   - Compliance reports satisfy audit requirements")
    print("   - Automated generation reduces manual effort by 90%")

"""
CHALLENGE:
1. Add a function called create_interactive_dashboard() that:
   - Builds web-based interactive dashboards using Plotly/Dash
   - Includes drill-down capabilities for detailed analysis
   - Provides real-time data refresh capabilities
   - Supports role-based access control for different users

2. Create a function called generate_regulatory_reports() that:
   - Maps findings to specific regulatory requirements (SOX, HIPAA, etc.)
   - Generates audit-ready evidence packages
   - Creates regulatory filing reports
   - Tracks regulatory compliance over time

3. Add a function called create_predictive_analytics() that:
   - Uses historical data to predict future compliance trends
   - Identifies potential compliance risks before they occur
   - Generates early warning alerts for executives
   - Provides ROI analysis for security investments

4. BONUS: Implement automated report distribution via email/Slack
   with personalized content based on recipient roles and preferences.
"""

if __name__ == "__main__":
    main()
