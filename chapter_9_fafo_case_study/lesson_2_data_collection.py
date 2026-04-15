"""
Lesson 2: FAFO Data Collection System

LEARNING OBJECTIVE:
Build a comprehensive data collection system that automatically gathers
compliance data from multiple AWS services and external sources. This is
the foundation of FAFO's GRC automation platform.

CASE STUDY CONTEXT:
FAFO needs to collect data from Security Hub, Config, CloudTrail, and
manual evidence sources. The system must handle API rate limits,
data normalization, and error recovery for production reliability.

BUSINESS IMPACT:
Reduces manual data collection from 40 hours/month to 2 hours/month
while providing real-time compliance visibility.
"""

import boto3
import json
import pandas as pd
import os
from datetime import datetime, timedelta
from collections import defaultdict
import logging
import time
from botocore.exceptions import ClientError, NoCredentialsError

# Configure logging for production use
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('fafo_data_collection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class FAFODataCollector:
    """
    FAFO's centralized data collection system.
    
    This class handles all data collection from AWS services and external
    sources, providing a unified interface for the GRC automation platform.
    """
    
    def __init__(self, region='us-east-1', use_mock_data=True):
        """
        Initialize the FAFO data collector.
        
        Parameters:
        region (str): AWS region to collect data from
        use_mock_data (bool): Whether to use mock data for offline operation
        """
        self.region = region
        self.use_mock_data = use_mock_data
        self.session = None
        self.collection_stats = {
            'start_time': None,
            'end_time': None,
            'sources_processed': 0,
            'total_records': 0,
            'errors': []
        }
        
        # Initialize AWS session if not using mock data
        if not use_mock_data:
            self.session = self._create_aws_session()
        
        logger.info(f"FAFO Data Collector initialized (mock_data={use_mock_data})")
    
    def _create_aws_session(self):
        """
        Create authenticated AWS session with error handling.
        
        Returns:
        boto3.Session or None: AWS session if successful
        """
        try:
            session = boto3.Session(region_name=self.region)
            # Test the session
            sts_client = session.client('sts')
            identity = sts_client.get_caller_identity()
            logger.info(f"AWS session created for account: {identity.get('Account', 'Unknown')}")
            return session
        except (NoCredentialsError, ClientError) as e:
            logger.warning(f"Could not create AWS session: {e}")
            logger.info("Falling back to mock data mode")
            self.use_mock_data = True
            return None
    
    def collect_all_data(self):
        """
        Collect data from all configured sources.
        
        This is the main entry point for FAFO's data collection process.
        It orchestrates collection from multiple sources and handles errors gracefully.
        
        Returns:
        dict: Collection results with data and statistics
        """
        logger.info("Starting FAFO data collection process")
        self.collection_stats['start_time'] = datetime.now()
        
        # Initialize results structure
        results = {
            'security_hub_findings': [],
            'config_violations': [],
            'cloudtrail_events': [],
            'manual_evidence': [],
            'collection_metadata': {}
        }
        
        # Collect from each data source
        try:
            # Security Hub findings
            logger.info("Collecting Security Hub findings...")
            results['security_hub_findings'] = self._collect_security_hub_findings()
            self.collection_stats['sources_processed'] += 1
            
            # Config rule violations
            logger.info("Collecting Config rule violations...")
            results['config_violations'] = self._collect_config_violations()
            self.collection_stats['sources_processed'] += 1
            
            # CloudTrail events
            logger.info("Collecting CloudTrail events...")
            results['cloudtrail_events'] = self._collect_cloudtrail_events()
            self.collection_stats['sources_processed'] += 1
            
            # Manual evidence
            logger.info("Collecting manual evidence...")
            results['manual_evidence'] = self._collect_manual_evidence()
            self.collection_stats['sources_processed'] += 1
            
        except Exception as e:
            logger.error(f"Error during data collection: {e}")
            self.collection_stats['errors'].append(str(e))
        
        # Finalize collection
        self.collection_stats['end_time'] = datetime.now()
        self.collection_stats['total_records'] = sum([
            len(results['security_hub_findings']),
            len(results['config_violations']),
            len(results['cloudtrail_events']),
            len(results['manual_evidence'])
        ])
        
        results['collection_metadata'] = self.collection_stats.copy()
        
        logger.info(f"Data collection complete: {self.collection_stats['total_records']} records from {self.collection_stats['sources_processed']} sources")
        
        return results
    
    def _collect_security_hub_findings(self):
        """
        Collect Security Hub findings with pagination and filtering.
        
        Returns:
        list: Normalized Security Hub findings
        """
        if self.use_mock_data:
            return self._load_mock_security_hub_findings()
        
        try:
            securityhub = self.session.client('securityhub')
            findings = []
            
            # Use paginator for large result sets
            paginator = securityhub.get_paginator('get_findings')
            
            # Filter for active findings only
            filters = {
                'WorkflowStatus': [{'Value': 'NEW', 'Comparison': 'EQUALS'}]
            }
            
            page_iterator = paginator.paginate(Filters=filters)
            
            for page in page_iterator:
                page_findings = page.get('Findings', [])
                findings.extend(page_findings)
                
                # Respect API rate limits
                time.sleep(0.1)
            
            # Normalize findings data
            normalized_findings = []
            for finding in findings:
                normalized_finding = self._normalize_security_hub_finding(finding)
                normalized_findings.append(normalized_finding)
            
            logger.info(f"Collected {len(normalized_findings)} Security Hub findings")
            return normalized_findings
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"Security Hub API error: {error_code}")
            self.collection_stats['errors'].append(f"Security Hub: {error_code}")
            return self._load_mock_security_hub_findings()
        
        except Exception as e:
            logger.error(f"Unexpected error collecting Security Hub findings: {e}")
            self.collection_stats['errors'].append(f"Security Hub: {str(e)}")
            return []
    
    def _normalize_security_hub_finding(self, finding):
        """
        Normalize Security Hub finding to FAFO standard format.
        
        Parameters:
        finding (dict): Raw Security Hub finding
        
        Returns:
        dict: Normalized finding data
        """
        # Extract resource information
        resources = finding.get('Resources', [])
        primary_resource = resources[0] if resources else {}
        
        # Map to FAFO control framework
        control_mapping = self._map_to_fafo_controls(finding.get('Title', ''))
        
        normalized = {
            'source': 'Security Hub',
            'finding_id': finding.get('Id', 'unknown'),
            'title': finding.get('Title', 'Unknown Finding'),
            'description': finding.get('Description', ''),
            'severity': finding.get('Severity', {}).get('Label', 'MEDIUM'),
            'severity_score': self._convert_severity_to_score(finding.get('Severity', {}).get('Label', 'MEDIUM')),
            'compliance_status': finding.get('Compliance', {}).get('Status', 'UNKNOWN'),
            'resource_id': primary_resource.get('Id', 'unknown'),
            'resource_type': primary_resource.get('Type', 'unknown'),
            'resource_region': primary_resource.get('Region', self.region),
            'created_at': finding.get('CreatedAt', ''),
            'updated_at': finding.get('UpdatedAt', ''),
            'generator_id': finding.get('GeneratorId', ''),
            'fafo_control_mapping': control_mapping,
            'raw_finding': finding  # Keep raw data for detailed analysis
        }
        
        return normalized
    
    def _collect_config_violations(self):
        """
        Collect AWS Config rule violations.
        
        Returns:
        list: Normalized Config violations
        """
        if self.use_mock_data:
            return self._load_mock_config_violations()
        
        try:
            config_client = self.session.client('config')
            violations = []
            
            # Get list of Config rules
            rules_response = config_client.describe_config_rules()
            config_rules = rules_response.get('ConfigRules', [])
            
            for rule in config_rules:
                rule_name = rule['ConfigRuleName']
                
                try:
                    # Get compliance details for this rule
                    compliance_response = config_client.get_compliance_details_by_config_rule(
                        ConfigRuleName=rule_name,
                        ComplianceTypes=['NON_COMPLIANT']
                    )
                    
                    evaluation_results = compliance_response.get('EvaluationResults', [])
                    
                    for result in evaluation_results:
                        normalized_violation = self._normalize_config_violation(result, rule)
                        violations.append(normalized_violation)
                    
                    # Respect API rate limits
                    time.sleep(0.1)
                    
                except ClientError as e:
                    logger.warning(f"Could not get compliance details for rule {rule_name}: {e}")
                    continue
            
            logger.info(f"Collected {len(violations)} Config violations")
            return violations
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"Config API error: {error_code}")
            self.collection_stats['errors'].append(f"Config: {error_code}")
            return self._load_mock_config_violations()
        
        except Exception as e:
            logger.error(f"Unexpected error collecting Config violations: {e}")
            self.collection_stats['errors'].append(f"Config: {str(e)}")
            return []
    
    def _normalize_config_violation(self, evaluation_result, config_rule):
        """
        Normalize Config violation to FAFO standard format.
        
        Parameters:
        evaluation_result (dict): Config evaluation result
        config_rule (dict): Config rule definition
        
        Returns:
        dict: Normalized violation data
        """
        resource_id = evaluation_result.get('EvaluationResultIdentifier', {}).get('EvaluationResultQualifier', {}).get('ResourceId', 'unknown')
        resource_type = evaluation_result.get('EvaluationResultIdentifier', {}).get('EvaluationResultQualifier', {}).get('ResourceType', 'unknown')
        
        # Map Config rule to FAFO controls
        control_mapping = self._map_config_rule_to_fafo_controls(config_rule.get('ConfigRuleName', ''))
        
        normalized = {
            'source': 'Config Rules',
            'finding_id': f"config-{resource_id}-{config_rule.get('ConfigRuleName', 'unknown')}",
            'title': f"Config Rule Violation: {config_rule.get('ConfigRuleName', 'Unknown')}",
            'description': config_rule.get('Description', 'Config rule violation detected'),
            'severity': 'MEDIUM',  # Config violations are typically medium severity
            'severity_score': 2,
            'compliance_status': evaluation_result.get('ComplianceType', 'NON_COMPLIANT'),
            'resource_id': resource_id,
            'resource_type': resource_type,
            'resource_region': self.region,
            'created_at': evaluation_result.get('ConfigRuleInvokedTime', ''),
            'updated_at': evaluation_result.get('ResultRecordedTime', ''),
            'config_rule_name': config_rule.get('ConfigRuleName', ''),
            'fafo_control_mapping': control_mapping,
            'annotation': evaluation_result.get('Annotation', ''),
            'raw_violation': evaluation_result
        }
        
        return normalized
    
    def _collect_cloudtrail_events(self):
        """
        Collect relevant CloudTrail events for compliance monitoring.
        
        Returns:
        list: Normalized CloudTrail events
        """
        if self.use_mock_data:
            return self._load_mock_cloudtrail_events()
        
        try:
            cloudtrail = self.session.client('cloudtrail')
            events = []
            
            # Look for security-relevant events in the last 7 days
            end_time = datetime.now()
            start_time = end_time - timedelta(days=7)
            
            # Define security-relevant event names
            security_events = [
                'ConsoleLogin', 'CreateUser', 'DeleteUser', 'AttachUserPolicy',
                'DetachUserPolicy', 'CreateRole', 'DeleteRole', 'AssumeRole',
                'PutBucketPolicy', 'DeleteBucketPolicy', 'CreateAccessKey'
            ]
            
            for event_name in security_events:
                try:
                    # Use lookup_events for specific event types
                    response = cloudtrail.lookup_events(
                        LookupAttributes=[
                            {
                                'AttributeKey': 'EventName',
                                'AttributeValue': event_name
                            }
                        ],
                        StartTime=start_time,
                        EndTime=end_time,
                        MaxItems=50  # Limit to prevent overwhelming data
                    )
                    
                    for event in response.get('Events', []):
                        normalized_event = self._normalize_cloudtrail_event(event)
                        events.append(normalized_event)
                    
                    # Respect API rate limits
                    time.sleep(0.2)
                    
                except ClientError as e:
                    logger.warning(f"Could not get CloudTrail events for {event_name}: {e}")
                    continue
            
            logger.info(f"Collected {len(events)} CloudTrail events")
            return events
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"CloudTrail API error: {error_code}")
            self.collection_stats['errors'].append(f"CloudTrail: {error_code}")
            return self._load_mock_cloudtrail_events()
        
        except Exception as e:
            logger.error(f"Unexpected error collecting CloudTrail events: {e}")
            self.collection_stats['errors'].append(f"CloudTrail: {str(e)}")
            return []
    
    def _normalize_cloudtrail_event(self, event):
        """
        Normalize CloudTrail event to FAFO standard format.
        
        Parameters:
        event (dict): Raw CloudTrail event
        
        Returns:
        dict: Normalized event data
        """
        # Parse CloudTrail event JSON
        cloud_trail_event = {}
        if 'CloudTrailEvent' in event:
            try:
                cloud_trail_event = json.loads(event['CloudTrailEvent'])
            except json.JSONDecodeError:
                pass
        
        # Determine risk level based on event type
        event_name = event.get('EventName', 'Unknown')
        risk_level = self._assess_cloudtrail_event_risk(event_name, cloud_trail_event)
        
        normalized = {
            'source': 'CloudTrail',
            'finding_id': f"cloudtrail-{event.get('EventId', 'unknown')}",
            'title': f"CloudTrail Event: {event_name}",
            'description': f"User activity: {event_name}",
            'severity': risk_level['severity'],
            'severity_score': risk_level['score'],
            'compliance_status': 'INFORMATIONAL',
            'event_name': event_name,
            'username': event.get('Username', 'Unknown'),
            'source_ip': event.get('SourceIPAddress', 'Unknown'),
            'user_agent': event.get('UserAgent', 'Unknown'),
            'event_time': event.get('EventTime', ''),
            'aws_region': cloud_trail_event.get('awsRegion', self.region),
            'risk_indicators': risk_level['indicators'],
            'raw_event': cloud_trail_event
        }
        
        return normalized
    
    def _collect_manual_evidence(self):
        """
        Collect manual evidence from CSV files and other sources.
        
        Returns:
        list: Normalized manual evidence records
        """
        try:
            # Load evidence from CSV file
            evidence_file = "../mock_data/sample_evidence.csv"
            
            if not os.path.exists(evidence_file):
                logger.warning(f"Manual evidence file not found: {evidence_file}")
                return []
            
            # Read CSV with error handling
            try:
                evidence_df = pd.read_csv(evidence_file)
            except Exception as e:
                logger.error(f"Error reading evidence CSV: {e}")
                return []
            
            # Normalize evidence records
            normalized_evidence = []
            for _, row in evidence_df.iterrows():
                normalized_record = self._normalize_manual_evidence(row)
                normalized_evidence.append(normalized_record)
            
            logger.info(f"Collected {len(normalized_evidence)} manual evidence records")
            return normalized_evidence
            
        except Exception as e:
            logger.error(f"Error collecting manual evidence: {e}")
            self.collection_stats['errors'].append(f"Manual Evidence: {str(e)}")
            return []
    
    def _normalize_manual_evidence(self, evidence_row):
        """
        Normalize manual evidence record to FAFO standard format.
        
        Parameters:
        evidence_row (pandas.Series): Raw evidence record
        
        Returns:
        dict: Normalized evidence data
        """
        # Clean and standardize the data
        control_id = str(evidence_row.get('ControlId', 'Unknown')).strip()
        evidence_file = str(evidence_row.get('EvidenceFile', 'Unknown')).strip()
        reviewer = str(evidence_row.get('Reviewer', 'Unknown')).strip()
        compliance_status = str(evidence_row.get('ComplianceStatus', 'Unknown')).strip().upper()
        
        # Map to FAFO controls
        control_mapping = self._map_manual_evidence_to_fafo_controls(control_id)
        
        normalized = {
            'source': 'Manual Evidence',
            'finding_id': f"evidence-{control_id}-{hash(evidence_file) % 10000}",
            'title': f"Manual Evidence: {evidence_file}",
            'description': f"Manual evidence for control {control_id}",
            'severity': 'INFORMATIONAL',
            'severity_score': 0,
            'compliance_status': compliance_status,
            'control_id': control_id,
            'evidence_file': evidence_file,
            'reviewer': reviewer,
            'review_date': evidence_row.get('ReviewDate', ''),
            'status': evidence_row.get('Status', 'Unknown'),
            'comments': evidence_row.get('Comments', ''),
            'fafo_control_mapping': control_mapping,
            'raw_evidence': evidence_row.to_dict()
        }
        
        return normalized
    
    def _convert_severity_to_score(self, severity):
        """Convert severity label to numeric score for analysis."""
        severity_map = {
            'CRITICAL': 4,
            'HIGH': 3,
            'MEDIUM': 2,
            'LOW': 1,
            'INFORMATIONAL': 0
        }
        return severity_map.get(severity, 1)
    
    def _map_to_fafo_controls(self, finding_title):
        """
        Map Security Hub finding to FAFO control framework.
        
        This function maps AWS findings to FAFO's internal control structure
        based on SOC 2 and other compliance frameworks.
        """
        title_lower = finding_title.lower()
        controls = []
        
        if 'encryption' in title_lower or 'encrypt' in title_lower:
            controls.append('FAFO-CC6.1-DataProtection')
        if 'mfa' in title_lower or 'multi-factor' in title_lower:
            controls.append('FAFO-CC6.2-Authentication')
        if 'public' in title_lower or 'access' in title_lower:
            controls.append('FAFO-CC6.3-AccessControl')
        if 'logging' in title_lower or 'audit' in title_lower:
            controls.append('FAFO-CC7.2-Monitoring')
        if 'backup' in title_lower or 'recovery' in title_lower:
            controls.append('FAFO-A1.2-BusinessContinuity')
        
        return controls if controls else ['FAFO-GEN-GeneralSecurity']
    
    def _map_config_rule_to_fafo_controls(self, rule_name):
        """Map Config rule to FAFO controls."""
        rule_lower = rule_name.lower()
        controls = []
        
        if 'encryption' in rule_lower:
            controls.append('FAFO-CC6.1-DataProtection')
        if 'access' in rule_lower or 'public' in rule_lower:
            controls.append('FAFO-CC6.3-AccessControl')
        if 'logging' in rule_lower or 'cloudtrail' in rule_lower:
            controls.append('FAFO-CC7.2-Monitoring')
        if 'backup' in rule_lower or 'versioning' in rule_lower:
            controls.append('FAFO-A1.2-BusinessContinuity')
        
        return controls if controls else ['FAFO-GEN-GeneralSecurity']
    
    def _map_manual_evidence_to_fafo_controls(self, control_id):
        """Map manual evidence control ID to FAFO controls."""
        if control_id.startswith('CC6.1'):
            return ['FAFO-CC6.1-DataProtection']
        elif control_id.startswith('CC6.2'):
            return ['FAFO-CC6.2-Authentication']
        elif control_id.startswith('CC6.3'):
            return ['FAFO-CC6.3-AccessControl']
        elif control_id.startswith('CC7'):
            return ['FAFO-CC7.2-Monitoring']
        else:
            return ['FAFO-GEN-GeneralSecurity']
    
    def _assess_cloudtrail_event_risk(self, event_name, event_details):
        """Assess risk level of CloudTrail events."""
        high_risk_events = ['CreateUser', 'DeleteUser', 'AttachUserPolicy', 'CreateAccessKey']
        medium_risk_events = ['ConsoleLogin', 'AssumeRole', 'PutBucketPolicy']
        
        indicators = []
        
        if event_name in high_risk_events:
            severity = 'HIGH'
            score = 3
            indicators.append('High-risk administrative action')
        elif event_name in medium_risk_events:
            severity = 'MEDIUM'
            score = 2
            indicators.append('Medium-risk user activity')
        else:
            severity = 'LOW'
            score = 1
            indicators.append('Standard user activity')
        
        # Check for additional risk indicators
        if event_details.get('errorCode'):
            indicators.append('Failed operation')
            score += 1
        
        user_identity = event_details.get('userIdentity', {})
        if user_identity.get('type') == 'Root':
            indicators.append('Root user activity')
            score += 2
            severity = 'CRITICAL'
        
        return {
            'severity': severity,
            'score': min(score, 4),  # Cap at 4
            'indicators': indicators
        }
    
    def _load_mock_security_hub_findings(self):
        """Load mock Security Hub findings for offline operation."""
        try:
            with open("../mock_data/sample_findings.json", 'r') as f:
                findings = json.load(f)
            
            normalized_findings = []
            for finding in findings:
                normalized_finding = self._normalize_security_hub_finding(finding)
                normalized_findings.append(normalized_finding)
            
            logger.info(f"Loaded {len(normalized_findings)} mock Security Hub findings")
            return normalized_findings
            
        except Exception as e:
            logger.error(f"Error loading mock Security Hub findings: {e}")
            return []
    
    def _load_mock_config_violations(self):
        """Load mock Config violations for offline operation."""
        try:
            with open("../mock_data/sample_config_results.json", 'r') as f:
                config_results = json.load(f)
            
            violations = []
            for result in config_results:
                # Create mock config rule structure
                mock_rule = {
                    'ConfigRuleName': result.get('ConfigRuleName', 'unknown'),
                    'Description': f"Config rule: {result.get('ConfigRuleName', 'unknown')}"
                }
                
                normalized_violation = self._normalize_config_violation(result, mock_rule)
                violations.append(normalized_violation)
            
            logger.info(f"Loaded {len(violations)} mock Config violations")
            return violations
            
        except Exception as e:
            logger.error(f"Error loading mock Config violations: {e}")
            return []
    
    def _load_mock_cloudtrail_events(self):
        """Load mock CloudTrail events for offline operation."""
        # Generate sample CloudTrail events
        mock_events = [
            {
                'EventId': 'event-1',
                'EventName': 'ConsoleLogin',
                'EventTime': datetime.now() - timedelta(hours=2),
                'Username': 'admin-sarah',
                'SourceIPAddress': '203.0.113.10',
                'UserAgent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
                'CloudTrailEvent': json.dumps({
                    'eventName': 'ConsoleLogin',
                    'userIdentity': {'type': 'IAMUser', 'userName': 'admin-sarah'},
                    'sourceIPAddress': '203.0.113.10',
                    'awsRegion': 'us-east-1'
                })
            },
            {
                'EventId': 'event-2',
                'EventName': 'CreateUser',
                'EventTime': datetime.now() - timedelta(hours=1),
                'Username': 'admin-sarah',
                'SourceIPAddress': '203.0.113.10',
                'UserAgent': 'aws-cli/2.0.0',
                'CloudTrailEvent': json.dumps({
                    'eventName': 'CreateUser',
                    'userIdentity': {'type': 'IAMUser', 'userName': 'admin-sarah'},
                    'sourceIPAddress': '203.0.113.10',
                    'awsRegion': 'us-east-1',
                    'requestParameters': {'userName': 'new-developer'}
                })
            }
        ]
        
        normalized_events = []
        for event in mock_events:
            normalized_event = self._normalize_cloudtrail_event(event)
            normalized_events.append(normalized_event)
        
        logger.info(f"Generated {len(normalized_events)} mock CloudTrail events")
        return normalized_events

def demonstrate_fafo_data_collection():
    """
    Demonstrate FAFO's data collection system in action.
    """
    print("🏢 FAFO Data Collection System")
    print("=" * 40)
    
    # Initialize the data collector
    print("\n1. Initializing FAFO data collector...")
    collector = FAFODataCollector(use_mock_data=True)
    
    # Collect all data
    print("\n2. Collecting data from all sources...")
    results = collector.collect_all_data()
    
    # Display collection results
    print("\n3. Data collection results:")
    print(f"   Security Hub findings: {len(results['security_hub_findings'])}")
    print(f"   Config violations: {len(results['config_violations'])}")
    print(f"   CloudTrail events: {len(results['cloudtrail_events'])}")
    print(f"   Manual evidence: {len(results['manual_evidence'])}")
    
    metadata = results['collection_metadata']
    print(f"\n4. Collection statistics:")
    print(f"   Total records: {metadata['total_records']}")
    print(f"   Sources processed: {metadata['sources_processed']}")
    print(f"   Duration: {metadata['end_time'] - metadata['start_time']}")
    print(f"   Errors: {len(metadata['errors'])}")
    
    if metadata['errors']:
        print("   Error details:")
        for error in metadata['errors']:
            print(f"     - {error}")
    
    # Show sample data from each source
    print("\n5. Sample data preview:")
    
    if results['security_hub_findings']:
        sample_finding = results['security_hub_findings'][0]
        print(f"   Security Hub sample: {sample_finding['title']} (Severity: {sample_finding['severity']})")
    
    if results['config_violations']:
        sample_violation = results['config_violations'][0]
        print(f"   Config violation sample: {sample_violation['title']}")
    
    if results['cloudtrail_events']:
        sample_event = results['cloudtrail_events'][0]
        print(f"   CloudTrail sample: {sample_event['event_name']} by {sample_event['username']}")
    
    if results['manual_evidence']:
        sample_evidence = results['manual_evidence'][0]
        print(f"   Manual evidence sample: {sample_evidence['control_id']} - {sample_evidence['evidence_file']}")
    
    return results

def main():
    """
    Main function demonstrating FAFO's data collection system.
    """
    print("🏢 FAFO Case Study - Data Collection System")
    print("=" * 50)
    
    # Run the demonstration
    collection_results = demonstrate_fafo_data_collection()
    
    print("\n✅ Lesson 2 Complete!")
    print("💡 Key Achievement: Built a production-ready data collection system")
    print("   that normalizes data from multiple sources into a unified format.")
    print("\n🎯 Business Impact:")
    print("   - Automated data collection reduces manual effort by 95%")
    print("   - Unified data format enables consistent analysis")
    print("   - Error handling ensures reliable operation")
    print("   - Logging provides audit trail for compliance")

"""
CHALLENGE:
1. Add a function called collect_third_party_security_data() that:
   - Integrates with external security tools (Qualys, Nessus, etc.)
   - Handles different API authentication methods
   - Maps external findings to FAFO control framework
   - Implements retry logic for failed API calls

2. Create a function called validate_data_quality() that:
   - Checks for duplicate findings across sources
   - Validates data completeness and accuracy
   - Identifies stale or outdated data
   - Generates data quality reports

3. Add a function called optimize_collection_performance() that:
   - Implements parallel data collection from multiple sources
   - Uses caching to avoid redundant API calls
   - Implements incremental collection for large datasets
   - Monitors and reports collection performance metrics

4. BONUS: Create a real-time data streaming capability that continuously
   monitors AWS services and updates the compliance database in near real-time.
"""

if __name__ == "__main__":
    main()
