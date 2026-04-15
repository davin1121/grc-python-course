"""
Lesson 3: FAFO Risk Analysis and Automation Engine

LEARNING OBJECTIVE:
Build an intelligent risk analysis engine that processes collected compliance
data, calculates risk scores, identifies patterns, and generates automated
recommendations for FAFO's security posture improvement.

CASE STUDY CONTEXT:
FAFO needs to move beyond just collecting data to actually analyzing it for
actionable insights. The analysis engine must prioritize risks, identify
trends, and provide clear guidance for remediation efforts.

BUSINESS IMPACT:
Transforms raw compliance data into actionable intelligence, enabling
FAFO to focus resources on the highest-impact security improvements.
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import logging
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FAFORiskAnalysisEngine:
    """
    FAFO's intelligent risk analysis and automation engine.
    
    This engine processes collected compliance data and transforms it into
    actionable risk intelligence for executive decision-making.
    """
    
    def __init__(self):
        """Initialize the FAFO risk analysis engine."""
        self.analysis_results = {}
        self.risk_thresholds = {
            'critical': 8.0,
            'high': 6.0,
            'medium': 4.0,
            'low': 2.0
        }
        
        # FAFO's business context for risk weighting
        self.business_context = {
            'critical_systems': ['AwsRdsDbInstance', 'AwsS3Bucket', 'AwsIamUser'],
            'compliance_frameworks': ['SOC2', 'PCI_DSS', 'GDPR'],
            'business_hours': (9, 17),  # 9 AM to 5 PM UTC
            'high_value_controls': [
                'FAFO-CC6.1-DataProtection',
                'FAFO-CC6.2-Authentication', 
                'FAFO-CC6.3-AccessControl'
            ]
        }
        
        logger.info("FAFO Risk Analysis Engine initialized")
    
    def analyze_compliance_posture(self, collected_data):
        """
        Perform comprehensive compliance posture analysis.
        
        This is the main analysis function that orchestrates all risk
        assessment activities and generates executive-ready insights.
        
        Parameters:
        collected_data (dict): Data from FAFO data collection system
        
        Returns:
        dict: Comprehensive analysis results
        """
        logger.info("Starting comprehensive compliance posture analysis")
        
        # Initialize analysis results structure
        self.analysis_results = {
            'executive_summary': {},
            'risk_analysis': {},
            'control_effectiveness': {},
            'trend_analysis': {},
            'recommendations': [],
            'analysis_metadata': {
                'analysis_date': datetime.now().isoformat(),
                'data_sources_analyzed': len(collected_data),
                'total_findings_analyzed': 0
            }
        }
        
        try:
            # Convert collected data to unified DataFrame
            unified_df = self._create_unified_dataframe(collected_data)
            
            if unified_df.empty:
                logger.warning("No data available for analysis")
                return self.analysis_results
            
            self.analysis_results['analysis_metadata']['total_findings_analyzed'] = len(unified_df)
            
            # Perform core analysis functions
            self._calculate_risk_scores(unified_df)
            self._analyze_control_effectiveness(unified_df)
            self._identify_risk_patterns(unified_df)
            self._generate_trend_analysis(unified_df)
            self._create_executive_summary(unified_df)
            self._generate_automated_recommendations(unified_df)
            
            logger.info("Compliance posture analysis completed successfully")
            
        except Exception as e:
            logger.error(f"Error during compliance analysis: {e}")
            self.analysis_results['error'] = str(e)
        
        return self.analysis_results
    
    def _create_unified_dataframe(self, collected_data):
        """
        Create a unified DataFrame from all collected data sources.
        
        Parameters:
        collected_data (dict): Raw collected data
        
        Returns:
        pandas.DataFrame: Unified compliance data
        """
        logger.info("Creating unified compliance dataset")
        
        all_records = []
        
        # Process each data source
        for source_name, source_data in collected_data.items():
            if source_name == 'collection_metadata':
                continue
                
            if isinstance(source_data, list):
                all_records.extend(source_data)
        
        if not all_records:
            logger.warning("No records found in collected data")
            return pd.DataFrame()
        
        # Create DataFrame
        df = pd.DataFrame(all_records)
        
        # Standardize and enrich the data
        df = self._enrich_unified_data(df)
        
        logger.info(f"Created unified dataset with {len(df)} records")
        return df
    
    def _enrich_unified_data(self, df):
        """
        Enrich the unified dataset with additional analysis fields.
        
        Parameters:
        df (pandas.DataFrame): Raw unified data
        
        Returns:
        pandas.DataFrame: Enriched data ready for analysis
        """
        # Ensure required columns exist
        required_columns = ['severity_score', 'source', 'compliance_status']
        for col in required_columns:
            if col not in df.columns:
                df[col] = 0 if col == 'severity_score' else 'Unknown'
        
        # Calculate age in days for findings
        if 'created_at' in df.columns:
            df['created_at_dt'] = pd.to_datetime(df['created_at'], errors='coerce')
            current_time = pd.Timestamp.now()
            df['age_days'] = (current_time - df['created_at_dt']).dt.days.fillna(0)
        else:
            df['age_days'] = 0
        
        # Add business impact scoring
        df['business_impact_score'] = df.apply(self._calculate_business_impact, axis=1)
        
        # Add SLA violation flags
        df['sla_violation'] = df.apply(self._check_sla_violation, axis=1)
        
        # Calculate composite risk score
        df['composite_risk_score'] = self._calculate_composite_risk_score(df)
        
        # Add risk categories
        df['risk_category'] = df['composite_risk_score'].apply(self._categorize_risk_level)
        
        # Add control mapping analysis
        df['control_coverage'] = df.apply(self._analyze_control_coverage, axis=1)
        
        return df
    
    def _calculate_business_impact(self, row):
        """
        Calculate business impact score for a finding.
        
        Parameters:
        row (pandas.Series): Finding data
        
        Returns:
        float: Business impact score (0-5)
        """
        impact_score = 1.0  # Base score
        
        # Resource type impact
        resource_type = row.get('resource_type', '')
        if resource_type in self.business_context['critical_systems']:
            impact_score += 2.0
        elif 'Aws' in resource_type:
            impact_score += 1.0
        
        # Control importance
        control_mappings = row.get('fafo_control_mapping', [])
        if isinstance(control_mappings, list):
            for control in control_mappings:
                if control in self.business_context['high_value_controls']:
                    impact_score += 1.5
                    break
        
        # Compliance status impact
        compliance_status = row.get('compliance_status', '')
        if compliance_status in ['FAILED', 'NON_COMPLIANT']:
            impact_score += 1.0
        
        # Source credibility
        source = row.get('source', '')
        if source == 'Security Hub':
            impact_score += 0.5  # AWS native findings are highly credible
        
        return min(impact_score, 5.0)  # Cap at 5.0
    
    def _check_sla_violation(self, row):
        """
        Check if a finding violates FAFO's SLA requirements.
        
        Parameters:
        row (pandas.Series): Finding data
        
        Returns:
        bool: True if SLA is violated
        """
        severity = row.get('severity', 'MEDIUM')
        age_days = row.get('age_days', 0)
        
        # FAFO's SLA thresholds by severity
        sla_thresholds = {
            'CRITICAL': 1,   # 1 day
            'HIGH': 7,       # 7 days  
            'MEDIUM': 30,    # 30 days
            'LOW': 90        # 90 days
        }
        
        threshold = sla_thresholds.get(severity, 90)
        return age_days > threshold
    
    def _calculate_composite_risk_score(self, df):
        """
        Calculate composite risk score combining multiple factors.
        
        Parameters:
        df (pandas.DataFrame): Enriched findings data
        
        Returns:
        pandas.Series: Composite risk scores
        """
        # Weighted combination of risk factors
        severity_weight = 0.4
        business_impact_weight = 0.3
        age_weight = 0.2
        sla_weight = 0.1
        
        # Normalize age to 0-5 scale
        max_age = df['age_days'].max() if df['age_days'].max() > 0 else 1
        normalized_age = (df['age_days'] / max_age) * 5
        
        # Calculate composite score
        composite_score = (
            df['severity_score'] * severity_weight +
            df['business_impact_score'] * business_impact_weight +
            normalized_age * age_weight +
            df['sla_violation'].astype(int) * 2 * sla_weight
        )
        
        return composite_score.round(2)
    
    def _categorize_risk_level(self, risk_score):
        """Categorize numeric risk score into risk levels."""
        if risk_score >= self.risk_thresholds['critical']:
            return 'Critical'
        elif risk_score >= self.risk_thresholds['high']:
            return 'High'
        elif risk_score >= self.risk_thresholds['medium']:
            return 'Medium'
        else:
            return 'Low'
    
    def _analyze_control_coverage(self, row):
        """
        Analyze control coverage for a finding.
        
        Parameters:
        row (pandas.Series): Finding data
        
        Returns:
        dict: Control coverage analysis
        """
        control_mappings = row.get('fafo_control_mapping', [])
        
        if not isinstance(control_mappings, list):
            control_mappings = []
        
        coverage_analysis = {
            'mapped_controls': len(control_mappings),
            'has_soc2_mapping': any('CC' in str(control) for control in control_mappings),
            'has_data_protection': any('DataProtection' in str(control) for control in control_mappings),
            'coverage_score': min(len(control_mappings) * 0.5, 2.0)
        }
        
        return coverage_analysis
    
    def _calculate_risk_scores(self, df):
        """
        Calculate comprehensive risk scores and distributions.
        
        Parameters:
        df (pandas.DataFrame): Unified compliance data
        """
        logger.info("Calculating risk scores and distributions")
        
        risk_analysis = {
            'overall_risk_score': df['composite_risk_score'].mean(),
            'risk_distribution': df['risk_category'].value_counts().to_dict(),
            'high_risk_findings': len(df[df['risk_category'].isin(['Critical', 'High'])]),
            'sla_violations': df['sla_violation'].sum(),
            'average_finding_age': df['age_days'].mean(),
            'risk_by_source': df.groupby('source')['composite_risk_score'].mean().to_dict(),
            'risk_by_resource_type': df.groupby('resource_type')['composite_risk_score'].mean().sort_values(ascending=False).head(10).to_dict()
        }
        
        # Calculate risk velocity (how quickly risk is accumulating)
        if 'created_at_dt' in df.columns:
            recent_findings = df[df['created_at_dt'] > (datetime.now() - timedelta(days=30))]
            risk_analysis['risk_velocity'] = {
                'new_findings_30_days': len(recent_findings),
                'new_high_risk_30_days': len(recent_findings[recent_findings['risk_category'].isin(['Critical', 'High'])]),
                'risk_trend': 'Increasing' if len(recent_findings) > len(df) * 0.3 else 'Stable'
            }
        
        self.analysis_results['risk_analysis'] = risk_analysis
    
    def _analyze_control_effectiveness(self, df):
        """
        Analyze the effectiveness of FAFO's security controls.
        
        Parameters:
        df (pandas.DataFrame): Unified compliance data
        """
        logger.info("Analyzing control effectiveness")
        
        # Group by control mappings
        control_effectiveness = {}
        
        for _, row in df.iterrows():
            control_mappings = row.get('fafo_control_mapping', [])
            if isinstance(control_mappings, list):
                for control in control_mappings:
                    if control not in control_effectiveness:
                        control_effectiveness[control] = {
                            'total_findings': 0,
                            'failed_findings': 0,
                            'average_risk_score': 0,
                            'sla_violations': 0,
                            'risk_scores': []
                        }
                    
                    control_effectiveness[control]['total_findings'] += 1
                    control_effectiveness[control]['risk_scores'].append(row.get('composite_risk_score', 0))
                    
                    if row.get('compliance_status') in ['FAILED', 'NON_COMPLIANT']:
                        control_effectiveness[control]['failed_findings'] += 1
                    
                    if row.get('sla_violation', False):
                        control_effectiveness[control]['sla_violations'] += 1
        
        # Calculate effectiveness metrics
        for control, metrics in control_effectiveness.items():
            if metrics['risk_scores']:
                metrics['average_risk_score'] = np.mean(metrics['risk_scores'])
                metrics['effectiveness_score'] = self._calculate_control_effectiveness_score(metrics)
            
            # Remove raw risk scores to reduce size
            del metrics['risk_scores']
        
        # Rank controls by effectiveness
        sorted_controls = sorted(
            control_effectiveness.items(),
            key=lambda x: x[1].get('effectiveness_score', 0),
            reverse=True
        )
        
        self.analysis_results['control_effectiveness'] = {
            'control_metrics': control_effectiveness,
            'most_effective_controls': dict(sorted_controls[:5]),
            'least_effective_controls': dict(sorted_controls[-5:]),
            'total_controls_analyzed': len(control_effectiveness)
        }
    
    def _calculate_control_effectiveness_score(self, metrics):
        """
        Calculate effectiveness score for a control.
        
        Parameters:
        metrics (dict): Control metrics
        
        Returns:
        float: Effectiveness score (0-100)
        """
        total_findings = metrics['total_findings']
        failed_findings = metrics['failed_findings']
        average_risk = metrics['average_risk_score']
        sla_violations = metrics['sla_violations']
        
        if total_findings == 0:
            return 100.0  # No findings means perfect effectiveness
        
        # Calculate effectiveness based on multiple factors
        failure_rate = failed_findings / total_findings
        sla_violation_rate = sla_violations / total_findings
        risk_factor = min(average_risk / 10, 1.0)  # Normalize to 0-1
        
        # Effectiveness score (higher is better)
        effectiveness = 100 * (1 - failure_rate - sla_violation_rate - risk_factor)
        
        return max(effectiveness, 0.0)
    
    def _identify_risk_patterns(self, df):
        """
        Identify patterns and correlations in risk data.
        
        Parameters:
        df (pandas.DataFrame): Unified compliance data
        """
        logger.info("Identifying risk patterns and correlations")
        
        patterns = {
            'temporal_patterns': self._analyze_temporal_patterns(df),
            'resource_patterns': self._analyze_resource_patterns(df),
            'source_patterns': self._analyze_source_patterns(df),
            'severity_patterns': self._analyze_severity_patterns(df)
        }
        
        self.analysis_results['risk_patterns'] = patterns
    
    def _analyze_temporal_patterns(self, df):
        """Analyze temporal patterns in findings."""
        if 'created_at_dt' not in df.columns or df['created_at_dt'].isna().all():
            return {'message': 'No temporal data available'}
        
        # Group by day of week and hour
        df['day_of_week'] = df['created_at_dt'].dt.day_name()
        df['hour_of_day'] = df['created_at_dt'].dt.hour
        
        return {
            'findings_by_day': df['day_of_week'].value_counts().to_dict(),
            'findings_by_hour': df['hour_of_day'].value_counts().to_dict(),
            'peak_finding_day': df['day_of_week'].mode().iloc[0] if not df['day_of_week'].mode().empty else 'Unknown',
            'peak_finding_hour': df['hour_of_day'].mode().iloc[0] if not df['hour_of_day'].mode().empty else 'Unknown'
        }
    
    def _analyze_resource_patterns(self, df):
        """Analyze patterns by resource type."""
        resource_analysis = df.groupby('resource_type').agg({
            'composite_risk_score': ['mean', 'count'],
            'sla_violation': 'sum',
            'business_impact_score': 'mean'
        }).round(2)
        
        # Flatten column names
        resource_analysis.columns = ['avg_risk', 'finding_count', 'sla_violations', 'avg_business_impact']
        
        return {
            'resource_risk_profile': resource_analysis.to_dict('index'),
            'highest_risk_resources': resource_analysis.sort_values('avg_risk', ascending=False).head(5).to_dict('index'),
            'most_problematic_resources': resource_analysis.sort_values('finding_count', ascending=False).head(5).to_dict('index')
        }
    
    def _analyze_source_patterns(self, df):
        """Analyze patterns by data source."""
        source_analysis = df.groupby('source').agg({
            'composite_risk_score': ['mean', 'count'],
            'severity_score': 'mean',
            'business_impact_score': 'mean'
        }).round(2)
        
        source_analysis.columns = ['avg_risk', 'finding_count', 'avg_severity', 'avg_business_impact']
        
        return {
            'source_reliability': source_analysis.to_dict('index'),
            'most_critical_source': source_analysis.sort_values('avg_risk', ascending=False).index[0] if not source_analysis.empty else 'Unknown'
        }
    
    def _analyze_severity_patterns(self, df):
        """Analyze severity distribution patterns."""
        severity_analysis = df.groupby('severity').agg({
            'composite_risk_score': 'mean',
            'age_days': 'mean',
            'sla_violation': 'sum'
        }).round(2)
        
        return {
            'severity_distribution': df['severity'].value_counts().to_dict(),
            'severity_metrics': severity_analysis.to_dict('index'),
            'severity_risk_correlation': df[['severity_score', 'composite_risk_score']].corr().iloc[0, 1] if len(df) > 1 else 0
        }
    
    def _generate_trend_analysis(self, df):
        """
        Generate trend analysis for compliance posture over time.
        
        Parameters:
        df (pandas.DataFrame): Unified compliance data
        """
        logger.info("Generating trend analysis")
        
        if 'created_at_dt' not in df.columns or df['created_at_dt'].isna().all():
            self.analysis_results['trend_analysis'] = {'message': 'No temporal data available for trend analysis'}
            return
        
        # Create time-based aggregations
        df['week'] = df['created_at_dt'].dt.to_period('W')
        df['month'] = df['created_at_dt'].dt.to_period('M')
        
        weekly_trends = df.groupby('week').agg({
            'composite_risk_score': 'mean',
            'finding_id': 'count',
            'sla_violation': 'sum'
        }).round(2)
        
        monthly_trends = df.groupby('month').agg({
            'composite_risk_score': 'mean',
            'finding_id': 'count',
            'sla_violation': 'sum'
        }).round(2)
        
        # Calculate trend direction
        if len(weekly_trends) >= 2:
            recent_avg_risk = weekly_trends['composite_risk_score'].tail(2).mean()
            older_avg_risk = weekly_trends['composite_risk_score'].head(2).mean()
            risk_trend = 'Improving' if recent_avg_risk < older_avg_risk else 'Worsening'
        else:
            risk_trend = 'Insufficient data'
        
        self.analysis_results['trend_analysis'] = {
            'weekly_trends': weekly_trends.to_dict('index'),
            'monthly_trends': monthly_trends.to_dict('index'),
            'overall_risk_trend': risk_trend,
            'trend_analysis_period': f"{df['created_at_dt'].min()} to {df['created_at_dt'].max()}"
        }
    
    def _create_executive_summary(self, df):
        """
        Create executive summary of compliance posture.
        
        Parameters:
        df (pandas.DataFrame): Unified compliance data
        """
        logger.info("Creating executive summary")
        
        total_findings = len(df)
        high_risk_findings = len(df[df['risk_category'].isin(['Critical', 'High'])])
        sla_violations = df['sla_violation'].sum()
        avg_risk_score = df['composite_risk_score'].mean()
        
        # Calculate compliance percentage
        failed_findings = len(df[df['compliance_status'].isin(['FAILED', 'NON_COMPLIANT'])])
        compliance_percentage = ((total_findings - failed_findings) / total_findings * 100) if total_findings > 0 else 100
        
        # Risk level assessment
        if avg_risk_score >= self.risk_thresholds['critical']:
            risk_level = 'Critical'
            risk_status = 'Immediate action required'
        elif avg_risk_score >= self.risk_thresholds['high']:
            risk_level = 'High'
            risk_status = 'Urgent attention needed'
        elif avg_risk_score >= self.risk_thresholds['medium']:
            risk_level = 'Medium'
            risk_status = 'Monitor and improve'
        else:
            risk_level = 'Low'
            risk_status = 'Acceptable risk level'
        
        self.analysis_results['executive_summary'] = {
            'overall_risk_level': risk_level,
            'risk_status': risk_status,
            'compliance_percentage': round(compliance_percentage, 1),
            'total_findings': total_findings,
            'high_risk_findings': high_risk_findings,
            'sla_violations': int(sla_violations),
            'average_risk_score': round(avg_risk_score, 2),
            'key_metrics': {
                'findings_requiring_immediate_attention': len(df[df['risk_category'] == 'Critical']),
                'average_finding_age_days': round(df['age_days'].mean(), 1),
                'most_problematic_resource_type': df.groupby('resource_type')['composite_risk_score'].mean().idxmax() if not df.empty else 'Unknown',
                'primary_risk_source': df.groupby('source')['composite_risk_score'].mean().idxmax() if not df.empty else 'Unknown'
            }
        }
    
    def _generate_automated_recommendations(self, df):
        """
        Generate automated recommendations based on analysis results.
        
        Parameters:
        df (pandas.DataFrame): Unified compliance data
        """
        logger.info("Generating automated recommendations")
        
        recommendations = []
        
        # Critical findings recommendations
        critical_findings = df[df['risk_category'] == 'Critical']
        if len(critical_findings) > 0:
            recommendations.append({
                'priority': 'Critical',
                'category': 'Immediate Action',
                'recommendation': f"Address {len(critical_findings)} critical findings immediately",
                'impact': 'High',
                'effort': 'High',
                'timeline': '24-48 hours'
            })
        
        # SLA violations recommendations
        sla_violations = df[df['sla_violation'] == True]
        if len(sla_violations) > 0:
            recommendations.append({
                'priority': 'High',
                'category': 'SLA Compliance',
                'recommendation': f"Resolve {len(sla_violations)} SLA violations to meet compliance requirements",
                'impact': 'Medium',
                'effort': 'Medium',
                'timeline': '1-2 weeks'
            })
        
        # Resource-specific recommendations
        resource_risks = df.groupby('resource_type')['composite_risk_score'].mean().sort_values(ascending=False)
        if not resource_risks.empty:
            highest_risk_resource = resource_risks.index[0]
            recommendations.append({
                'priority': 'Medium',
                'category': 'Resource Security',
                'recommendation': f"Focus security improvements on {highest_risk_resource} resources",
                'impact': 'Medium',
                'effort': 'Medium',
                'timeline': '2-4 weeks'
            })
        
        # Control effectiveness recommendations
        control_effectiveness = self.analysis_results.get('control_effectiveness', {})
        least_effective = control_effectiveness.get('least_effective_controls', {})
        if least_effective:
            worst_control = list(least_effective.keys())[0]
            recommendations.append({
                'priority': 'Medium',
                'category': 'Control Improvement',
                'recommendation': f"Strengthen {worst_control} control implementation",
                'impact': 'Medium',
                'effort': 'Low',
                'timeline': '1-3 weeks'
            })
        
        # Automation recommendations
        manual_evidence_count = len(df[df['source'] == 'Manual Evidence'])
        total_count = len(df)
        if manual_evidence_count > total_count * 0.3:
            recommendations.append({
                'priority': 'Low',
                'category': 'Process Improvement',
                'recommendation': 'Increase automation to reduce manual evidence collection',
                'impact': 'Low',
                'effort': 'High',
                'timeline': '1-3 months'
            })
        
        self.analysis_results['recommendations'] = recommendations

def demonstrate_fafo_risk_analysis():
    """
    Demonstrate FAFO's risk analysis engine using sample data.
    """
    print("🔍 FAFO Risk Analysis Engine")
    print("=" * 40)
    
    # Create sample collected data (simulating output from lesson 2)
    sample_data = {
        'security_hub_findings': [
            {
                'source': 'Security Hub',
                'finding_id': 'finding-1',
                'title': 'S3 bucket encryption not enabled',
                'severity': 'HIGH',
                'severity_score': 3,
                'compliance_status': 'FAILED',
                'resource_type': 'AwsS3Bucket',
                'created_at': '2024-03-20T10:00:00Z',
                'fafo_control_mapping': ['FAFO-CC6.1-DataProtection']
            },
            {
                'source': 'Security Hub',
                'finding_id': 'finding-2',
                'title': 'IAM user without MFA',
                'severity': 'CRITICAL',
                'severity_score': 4,
                'compliance_status': 'FAILED',
                'resource_type': 'AwsIamUser',
                'created_at': '2024-03-15T14:30:00Z',
                'fafo_control_mapping': ['FAFO-CC6.2-Authentication']
            }
        ],
        'config_violations': [
            {
                'source': 'Config Rules',
                'finding_id': 'config-1',
                'title': 'Config Rule: s3-bucket-public-access-prohibited',
                'severity': 'MEDIUM',
                'severity_score': 2,
                'compliance_status': 'NON_COMPLIANT',
                'resource_type': 'AwsS3Bucket',
                'created_at': '2024-03-18T09:15:00Z',
                'fafo_control_mapping': ['FAFO-CC6.3-AccessControl']
            }
        ],
        'cloudtrail_events': [
            {
                'source': 'CloudTrail',
                'finding_id': 'cloudtrail-1',
                'title': 'CloudTrail Event: CreateUser',
                'severity': 'HIGH',
                'severity_score': 3,
                'compliance_status': 'INFORMATIONAL',
                'event_name': 'CreateUser',
                'username': 'admin-sarah',
                'created_at': '2024-03-22T16:45:00Z',
                'fafo_control_mapping': ['FAFO-CC6.2-Authentication']
            }
        ],
        'manual_evidence': [
            {
                'source': 'Manual Evidence',
                'finding_id': 'evidence-1',
                'title': 'Manual Evidence: MFA_Policy_Screenshot.png',
                'severity': 'INFORMATIONAL',
                'severity_score': 0,
                'compliance_status': 'COMPLIANT',
                'control_id': 'CC6.1.1',
                'created_at': '2024-03-10T12:00:00Z',
                'fafo_control_mapping': ['FAFO-CC6.1-DataProtection']
            }
        ]
    }
    
    # Initialize and run analysis
    print("\n1. Initializing FAFO risk analysis engine...")
    engine = FAFORiskAnalysisEngine()
    
    print("\n2. Analyzing compliance posture...")
    analysis_results = engine.analyze_compliance_posture(sample_data)
    
    # Display results
    print("\n3. Analysis Results:")
    
    # Executive Summary
    exec_summary = analysis_results.get('executive_summary', {})
    print(f"\n   📊 EXECUTIVE SUMMARY:")
    print(f"      Overall Risk Level: {exec_summary.get('overall_risk_level', 'Unknown')}")
    print(f"      Risk Status: {exec_summary.get('risk_status', 'Unknown')}")
    print(f"      Compliance Percentage: {exec_summary.get('compliance_percentage', 0)}%")
    print(f"      Total Findings: {exec_summary.get('total_findings', 0)}")
    print(f"      High Risk Findings: {exec_summary.get('high_risk_findings', 0)}")
    print(f"      SLA Violations: {exec_summary.get('sla_violations', 0)}")
    
    # Risk Analysis
    risk_analysis = analysis_results.get('risk_analysis', {})
    print(f"\n   ⚠️  RISK ANALYSIS:")
    print(f"      Average Risk Score: {risk_analysis.get('overall_risk_score', 0):.2f}")
    
    risk_dist = risk_analysis.get('risk_distribution', {})
    for level, count in risk_dist.items():
        print(f"      {level} Risk: {count} findings")
    
    # Recommendations
    recommendations = analysis_results.get('recommendations', [])
    print(f"\n   🎯 TOP RECOMMENDATIONS:")
    for i, rec in enumerate(recommendations[:3], 1):
        print(f"      {i}. [{rec.get('priority', 'Unknown')}] {rec.get('recommendation', 'No recommendation')}")
        print(f"         Timeline: {rec.get('timeline', 'Unknown')}")
    
    # Control Effectiveness
    control_eff = analysis_results.get('control_effectiveness', {})
    print(f"\n   🛡️  CONTROL EFFECTIVENESS:")
    print(f"      Total Controls Analyzed: {control_eff.get('total_controls_analyzed', 0)}")
    
    most_effective = control_eff.get('most_effective_controls', {})
    if most_effective:
        best_control = list(most_effective.keys())[0]
        print(f"      Most Effective Control: {best_control}")
    
    least_effective = control_eff.get('least_effective_controls', {})
    if least_effective:
        worst_control = list(least_effective.keys())[0]
        print(f"      Needs Improvement: {worst_control}")
    
    return analysis_results

def main():
    """
    Main function demonstrating FAFO's risk analysis engine.
    """
    print("🔍 FAFO Case Study - Risk Analysis Engine")
    print("=" * 50)
    
    # Run the demonstration
    analysis_results = demonstrate_fafo_risk_analysis()
    
    print("\n✅ Lesson 3 Complete!")
    print("💡 Key Achievement: Built an intelligent risk analysis engine")
    print("   that transforms raw compliance data into actionable insights.")
    print("\n🎯 Business Impact:")
    print("   - Automated risk scoring eliminates manual analysis")
    print("   - Pattern recognition identifies systemic issues")
    print("   - Prioritized recommendations focus remediation efforts")
    print("   - Executive summaries enable informed decision-making")

"""
CHALLENGE:
1. Add a function called predict_future_risk() that:
   - Uses historical data to predict future compliance posture
   - Identifies trends that may lead to increased risk
   - Recommends proactive measures to prevent issues
   - Generates risk forecasting reports

2. Create a function called benchmark_against_industry() that:
   - Compares FAFO's risk metrics against industry standards
   - Identifies areas where FAFO is above/below average
   - Provides competitive intelligence on security posture
   - Generates benchmark reports for executives

3. Add a function called optimize_remediation_sequence() that:
   - Uses dependency analysis to determine optimal fix order
   - Considers resource constraints and business impact
   - Minimizes overall risk exposure during remediation
   - Generates detailed remediation project plans

4. BONUS: Implement machine learning-based anomaly detection to identify
   unusual patterns in compliance data that may indicate emerging threats.
"""

if __name__ == "__main__":
    main()
