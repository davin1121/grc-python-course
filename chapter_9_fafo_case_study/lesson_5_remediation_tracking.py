"""
Lesson 5: FAFO Remediation Tracking and Workflow Management

LEARNING OBJECTIVE:
Build a comprehensive remediation tracking system that manages the entire
lifecycle of security findings from identification through resolution,
including workflow automation, SLA monitoring, and stakeholder notifications.

CASE STUDY CONTEXT:
FAFO needs to move beyond just identifying security issues to actually
tracking their resolution. The system must manage remediation workflows,
assign ownership, track progress, and ensure nothing falls through the cracks.

BUSINESS IMPACT:
Transforms ad-hoc remediation efforts into a systematic, trackable process
that ensures timely resolution and maintains audit trails for compliance.
"""

import pandas as pd
import json
from datetime import datetime, timedelta
from collections import defaultdict
import logging
from enum import Enum
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RemediationStatus(Enum):
    """Enumeration of possible remediation statuses."""
    NEW = "New"
    ASSIGNED = "Assigned"
    IN_PROGRESS = "In Progress"
    PENDING_VERIFICATION = "Pending Verification"
    RESOLVED = "Resolved"
    CLOSED = "Closed"
    REOPENED = "Reopened"

class RemediationPriority(Enum):
    """Enumeration of remediation priorities."""
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

class FAFORemediationTracker:
    """
    FAFO's comprehensive remediation tracking and workflow management system.
    
    This system manages the complete lifecycle of security finding remediation,
    from initial assignment through final verification and closure.
    """
    
    def __init__(self):
        """Initialize the FAFO remediation tracking system."""
        self.remediation_database = {}  # In-memory database for demo
        self.workflow_rules = self._initialize_workflow_rules()
        self.sla_thresholds = self._initialize_sla_thresholds()
        self.notification_templates = self._initialize_notification_templates()
        self.team_assignments = self._initialize_team_assignments()
        
        logger.info("FAFO Remediation Tracker initialized")
    
    def _initialize_workflow_rules(self):
        """Initialize workflow rules for different finding types."""
        return {
            'critical_findings': {
                'auto_assign': True,
                'escalation_hours': 4,
                'verification_required': True,
                'approval_required': True
            },
            'high_findings': {
                'auto_assign': True,
                'escalation_hours': 24,
                'verification_required': True,
                'approval_required': False
            },
            'medium_findings': {
                'auto_assign': False,
                'escalation_hours': 72,
                'verification_required': False,
                'approval_required': False
            },
            'low_findings': {
                'auto_assign': False,
                'escalation_hours': 168,  # 1 week
                'verification_required': False,
                'approval_required': False
            }
        }
    
    def _initialize_sla_thresholds(self):
        """Initialize SLA thresholds by severity."""
        return {
            'CRITICAL': {'response_hours': 4, 'resolution_days': 1},
            'HIGH': {'response_hours': 24, 'resolution_days': 7},
            'MEDIUM': {'response_hours': 72, 'resolution_days': 30},
            'LOW': {'response_hours': 168, 'resolution_days': 90}
        }
    
    def _initialize_notification_templates(self):
        """Initialize notification templates for different events."""
        return {
            'assignment': {
                'subject': 'FAFO Security Finding Assigned: {finding_title}',
                'body': 'You have been assigned security finding {finding_id}. Priority: {priority}. Due: {due_date}'
            },
            'escalation': {
                'subject': 'ESCALATION: Overdue Security Finding {finding_id}',
                'body': 'Security finding {finding_id} is overdue. Immediate attention required.'
            },
            'resolution': {
                'subject': 'Security Finding Resolved: {finding_id}',
                'body': 'Security finding {finding_id} has been marked as resolved and is pending verification.'
            },
            'closure': {
                'subject': 'Security Finding Closed: {finding_id}',
                'body': 'Security finding {finding_id} has been verified and closed.'
            }
        }
    
    def _initialize_team_assignments(self):
        """Initialize team assignment rules based on finding characteristics."""
        return {
            'AwsS3Bucket': 'cloud-security-team',
            'AwsIamUser': 'identity-team',
            'AwsRdsDbInstance': 'database-team',
            'AwsEc2Instance': 'infrastructure-team',
            'default': 'security-team'
        }
    
    def create_remediation_tickets(self, analysis_results, collected_data):
        """
        Create remediation tickets from analysis results.
        
        This function processes findings and creates structured remediation
        tickets with proper workflow, assignments, and SLA tracking.
        
        Parameters:
        analysis_results (dict): Results from risk analysis engine
        collected_data (dict): Raw collected compliance data
        
        Returns:
        dict: Remediation ticket creation results
        """
        logger.info("Creating remediation tickets from analysis results")
        
        creation_results = {
            'tickets_created': 0,
            'tickets_auto_assigned': 0,
            'critical_tickets': 0,
            'sla_violations_detected': 0,
            'ticket_details': [],
            'errors': []
        }
        
        try:
            # Process all findings from collected data
            all_findings = []
            for source_name, source_data in collected_data.items():
                if source_name != 'collection_metadata' and isinstance(source_data, list):
                    all_findings.extend(source_data)
            
            # Filter findings that need remediation
            remediation_findings = self._filter_remediation_candidates(all_findings)
            
            for finding in remediation_findings:
                try:
                    ticket = self._create_remediation_ticket(finding)
                    
                    if ticket:
                        # Store ticket in database
                        self.remediation_database[ticket['ticket_id']] = ticket
                        
                        # Update creation statistics
                        creation_results['tickets_created'] += 1
                        creation_results['ticket_details'].append({
                            'ticket_id': ticket['ticket_id'],
                            'title': ticket['title'],
                            'priority': ticket['priority'],
                            'assigned_to': ticket['assigned_to'],
                            'due_date': ticket['due_date']
                        })
                        
                        if ticket['priority'] == RemediationPriority.CRITICAL.value:
                            creation_results['critical_tickets'] += 1
                        
                        if ticket['assigned_to'] != 'Unassigned':
                            creation_results['tickets_auto_assigned'] += 1
                        
                        # Check for immediate SLA violations
                        if self._check_sla_violation(ticket):
                            creation_results['sla_violations_detected'] += 1
                        
                        logger.info(f"Created remediation ticket: {ticket['ticket_id']}")
                        
                except Exception as e:
                    logger.error(f"Error creating ticket for finding {finding.get('finding_id', 'unknown')}: {e}")
                    creation_results['errors'].append(str(e))
            
            logger.info(f"Successfully created {creation_results['tickets_created']} remediation tickets")
            
        except Exception as e:
            logger.error(f"Error in ticket creation process: {e}")
            creation_results['errors'].append(str(e))
        
        return creation_results
    
    def _filter_remediation_candidates(self, findings):
        """
        Filter findings that require remediation tickets.
        
        Parameters:
        findings (list): All collected findings
        
        Returns:
        list: Findings that need remediation
        """
        remediation_candidates = []
        
        for finding in findings:
            # Only create tickets for failed/non-compliant findings
            compliance_status = finding.get('compliance_status', '').upper()
            if compliance_status in ['FAILED', 'NON_COMPLIANT']:
                remediation_candidates.append(finding)
            
            # Also include high-risk informational findings
            elif (finding.get('severity', '').upper() in ['CRITICAL', 'HIGH'] and 
                  finding.get('source') == 'CloudTrail'):
                remediation_candidates.append(finding)
        
        return remediation_candidates
    
    def _create_remediation_ticket(self, finding):
        """
        Create a structured remediation ticket from a finding.
        
        Parameters:
        finding (dict): Security finding data
        
        Returns:
        dict: Remediation ticket
        """
        ticket_id = f"FAFO-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        # Determine priority based on severity and business impact
        priority = self._calculate_remediation_priority(finding)
        
        # Assign to appropriate team
        assigned_team = self._assign_to_team(finding)
        
        # Calculate due date based on SLA
        due_date = self._calculate_due_date(finding, priority)
        
        # Create remediation steps
        remediation_steps = self._generate_remediation_steps(finding)
        
        ticket = {
            'ticket_id': ticket_id,
            'finding_id': finding.get('finding_id', 'unknown'),
            'title': finding.get('title', 'Unknown Security Finding'),
            'description': finding.get('description', ''),
            'severity': finding.get('severity', 'MEDIUM'),
            'priority': priority.value,
            'status': RemediationStatus.NEW.value,
            'assigned_to': assigned_team,
            'assigned_date': datetime.now().isoformat(),
            'due_date': due_date.isoformat(),
            'created_date': datetime.now().isoformat(),
            'resource_type': finding.get('resource_type', 'Unknown'),
            'resource_id': finding.get('resource_id', 'Unknown'),
            'control_mappings': finding.get('fafo_control_mapping', []),
            'remediation_steps': remediation_steps,
            'estimated_effort_hours': self._estimate_effort(finding),
            'business_impact': self._assess_business_impact(finding),
            'verification_required': self._requires_verification(priority),
            'approval_required': self._requires_approval(priority),
            'comments': [],
            'attachments': [],
            'workflow_history': [
                {
                    'timestamp': datetime.now().isoformat(),
                    'action': 'Ticket Created',
                    'user': 'FAFO Automation',
                    'details': f"Auto-created from {finding.get('source', 'Unknown')} finding"
                }
            ]
        }
        
        return ticket
    
    def _calculate_remediation_priority(self, finding):
        """Calculate remediation priority based on multiple factors."""
        severity = finding.get('severity', 'MEDIUM').upper()
        
        # Start with severity-based priority
        if severity == 'CRITICAL':
            base_priority = RemediationPriority.CRITICAL
        elif severity == 'HIGH':
            base_priority = RemediationPriority.HIGH
        elif severity == 'MEDIUM':
            base_priority = RemediationPriority.MEDIUM
        else:
            base_priority = RemediationPriority.LOW
        
        # Adjust based on business impact
        resource_type = finding.get('resource_type', '')
        if resource_type in ['AwsRdsDbInstance', 'AwsS3Bucket']:
            # Critical business systems get priority boost
            if base_priority == RemediationPriority.HIGH:
                base_priority = RemediationPriority.CRITICAL
            elif base_priority == RemediationPriority.MEDIUM:
                base_priority = RemediationPriority.HIGH
        
        # Adjust based on age (older findings get priority boost)
        if 'created_at' in finding:
            try:
                created_date = pd.to_datetime(finding['created_at'])
                age_days = (datetime.now() - created_date.to_pydatetime()).days
                
                if age_days > 30 and base_priority == RemediationPriority.MEDIUM:
                    base_priority = RemediationPriority.HIGH
                elif age_days > 7 and base_priority == RemediationPriority.LOW:
                    base_priority = RemediationPriority.MEDIUM
            except:
                pass  # Ignore date parsing errors
        
        return base_priority
    
    def _assign_to_team(self, finding):
        """Assign finding to appropriate team based on resource type."""
        resource_type = finding.get('resource_type', 'Unknown')
        return self.team_assignments.get(resource_type, self.team_assignments['default'])
    
    def _calculate_due_date(self, finding, priority):
        """Calculate due date based on SLA thresholds."""
        severity = finding.get('severity', 'MEDIUM').upper()
        sla = self.sla_thresholds.get(severity, self.sla_thresholds['MEDIUM'])
        
        due_date = datetime.now() + timedelta(days=sla['resolution_days'])
        
        # Adjust for weekends (simple business day calculation)
        while due_date.weekday() >= 5:  # Saturday = 5, Sunday = 6
            due_date += timedelta(days=1)
        
        return due_date
    
    def _generate_remediation_steps(self, finding):
        """Generate specific remediation steps based on finding type."""
        title = finding.get('title', '').lower()
        resource_type = finding.get('resource_type', '')
        
        steps = []
        
        if 'encryption' in title and 'S3' in resource_type:
            steps = [
                "1. Review current S3 bucket encryption settings",
                "2. Enable server-side encryption (AES-256 or KMS)",
                "3. Update bucket policy to enforce encryption",
                "4. Test encryption implementation",
                "5. Document configuration changes"
            ]
        elif 'mfa' in title and 'iam' in title.lower():
            steps = [
                "1. Identify users without MFA enabled",
                "2. Contact users to set up MFA devices",
                "3. Enable MFA requirement in IAM policies",
                "4. Verify MFA is working for all users",
                "5. Update access procedures documentation"
            ]
        elif 'public' in title and 'S3' in resource_type:
            steps = [
                "1. Review bucket ACL and bucket policy",
                "2. Remove public read/write permissions",
                "3. Implement least-privilege access controls",
                "4. Test legitimate access still works",
                "5. Monitor for access issues"
            ]
        elif 'logging' in title or 'cloudtrail' in title.lower():
            steps = [
                "1. Review current logging configuration",
                "2. Enable CloudTrail logging if disabled",
                "3. Configure log file validation",
                "4. Set up log monitoring and alerting",
                "5. Test log delivery and integrity"
            ]
        else:
            # Generic remediation steps
            steps = [
                "1. Analyze the security finding in detail",
                "2. Research appropriate remediation approach",
                "3. Implement security controls or fixes",
                "4. Test the implementation thoroughly",
                "5. Document changes and update procedures"
            ]
        
        return steps
    
    def _estimate_effort(self, finding):
        """Estimate effort required for remediation in hours."""
        severity = finding.get('severity', 'MEDIUM').upper()
        resource_type = finding.get('resource_type', '')
        
        # Base effort by severity
        base_effort = {
            'CRITICAL': 8,   # 1 day
            'HIGH': 4,       # Half day
            'MEDIUM': 2,     # 2 hours
            'LOW': 1         # 1 hour
        }
        
        effort = base_effort.get(severity, 2)
        
        # Adjust based on resource type complexity
        if resource_type in ['AwsRdsDbInstance', 'AwsEc2Instance']:
            effort *= 1.5  # Database and compute resources are more complex
        elif resource_type == 'AwsS3Bucket':
            effort *= 1.2  # S3 is moderately complex
        
        return int(effort)
    
    def _assess_business_impact(self, finding):
        """Assess business impact of the finding."""
        severity = finding.get('severity', 'MEDIUM').upper()
        resource_type = finding.get('resource_type', '')
        
        if severity == 'CRITICAL':
            return 'High - Immediate business risk'
        elif severity == 'HIGH' and resource_type in ['AwsRdsDbInstance', 'AwsS3Bucket']:
            return 'High - Critical business system affected'
        elif severity == 'HIGH':
            return 'Medium - Security risk to business operations'
        elif severity == 'MEDIUM':
            return 'Medium - Potential compliance or security impact'
        else:
            return 'Low - Minimal business impact'
    
    def _requires_verification(self, priority):
        """Determine if remediation requires verification."""
        return priority in [RemediationPriority.CRITICAL, RemediationPriority.HIGH]
    
    def _requires_approval(self, priority):
        """Determine if remediation requires management approval."""
        return priority == RemediationPriority.CRITICAL
    
    def track_remediation_progress(self):
        """
        Track progress of all active remediation tickets.
        
        Returns:
        dict: Progress tracking results
        """
        logger.info("Tracking remediation progress across all tickets")
        
        progress_summary = {
            'total_tickets': len(self.remediation_database),
            'by_status': defaultdict(int),
            'by_priority': defaultdict(int),
            'overdue_tickets': [],
            'approaching_due': [],
            'recently_resolved': [],
            'sla_performance': {},
            'team_workload': defaultdict(int)
        }
        
        current_time = datetime.now()
        
        for ticket_id, ticket in self.remediation_database.items():
            status = ticket['status']
            priority = ticket['priority']
            assigned_to = ticket['assigned_to']
            due_date = datetime.fromisoformat(ticket['due_date'])
            
            # Count by status and priority
            progress_summary['by_status'][status] += 1
            progress_summary['by_priority'][priority] += 1
            progress_summary['team_workload'][assigned_to] += 1
            
            # Check for overdue tickets
            if current_time > due_date and status not in ['Resolved', 'Closed']:
                overdue_days = (current_time - due_date).days
                progress_summary['overdue_tickets'].append({
                    'ticket_id': ticket_id,
                    'title': ticket['title'],
                    'priority': priority,
                    'assigned_to': assigned_to,
                    'overdue_days': overdue_days
                })
            
            # Check for tickets approaching due date (within 2 days)
            elif (due_date - current_time).days <= 2 and status not in ['Resolved', 'Closed']:
                progress_summary['approaching_due'].append({
                    'ticket_id': ticket_id,
                    'title': ticket['title'],
                    'priority': priority,
                    'assigned_to': assigned_to,
                    'days_remaining': (due_date - current_time).days
                })
            
            # Track recently resolved tickets (last 7 days)
            if status == 'Resolved':
                # Check if resolved recently (simplified - would check actual resolution date)
                progress_summary['recently_resolved'].append({
                    'ticket_id': ticket_id,
                    'title': ticket['title'],
                    'priority': priority
                })
        
        # Calculate SLA performance
        progress_summary['sla_performance'] = self._calculate_sla_performance()
        
        logger.info(f"Progress tracking complete: {progress_summary['total_tickets']} tickets analyzed")
        
        return progress_summary
    
    def _calculate_sla_performance(self):
        """Calculate SLA performance metrics."""
        sla_performance = {
            'overall_compliance': 0,
            'by_priority': {},
            'average_resolution_time': 0,
            'escalation_rate': 0
        }
        
        if not self.remediation_database:
            return sla_performance
        
        total_tickets = len(self.remediation_database)
        compliant_tickets = 0
        total_resolution_time = 0
        resolved_count = 0
        escalated_count = 0
        
        current_time = datetime.now()
        
        for ticket in self.remediation_database.values():
            due_date = datetime.fromisoformat(ticket['due_date'])
            status = ticket['status']
            priority = ticket['priority']
            
            # Check SLA compliance
            if status in ['Resolved', 'Closed']:
                # Simplified - assume resolved on time if status is resolved
                compliant_tickets += 1
                resolved_count += 1
                
                # Calculate resolution time (simplified)
                created_date = datetime.fromisoformat(ticket['created_date'])
                resolution_time = (current_time - created_date).days
                total_resolution_time += resolution_time
                
            elif current_time <= due_date:
                # Still within SLA
                compliant_tickets += 1
            
            # Check for escalations (simplified - overdue by more than 1 day)
            if current_time > due_date + timedelta(days=1):
                escalated_count += 1
        
        # Calculate metrics
        sla_performance['overall_compliance'] = (compliant_tickets / total_tickets) * 100
        sla_performance['average_resolution_time'] = (total_resolution_time / resolved_count) if resolved_count > 0 else 0
        sla_performance['escalation_rate'] = (escalated_count / total_tickets) * 100
        
        return sla_performance
    
    def _check_sla_violation(self, ticket):
        """Check if a ticket violates SLA thresholds."""
        current_time = datetime.now()
        due_date = datetime.fromisoformat(ticket['due_date'])
        return current_time > due_date
    
    def update_ticket_status(self, ticket_id, new_status, user, comments=None):
        """
        Update the status of a remediation ticket.
        
        Parameters:
        ticket_id (str): Ticket identifier
        new_status (str): New status value
        user (str): User making the update
        comments (str): Optional comments
        
        Returns:
        dict: Update results
        """
        if ticket_id not in self.remediation_database:
            return {'success': False, 'error': 'Ticket not found'}
        
        ticket = self.remediation_database[ticket_id]
        old_status = ticket['status']
        
        # Validate status transition
        if not self._validate_status_transition(old_status, new_status):
            return {'success': False, 'error': f'Invalid status transition from {old_status} to {new_status}'}
        
        # Update ticket
        ticket['status'] = new_status
        ticket['last_updated'] = datetime.now().isoformat()
        ticket['last_updated_by'] = user
        
        # Add to workflow history
        history_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': f'Status changed from {old_status} to {new_status}',
            'user': user,
            'details': comments or ''
        }
        ticket['workflow_history'].append(history_entry)
        
        # Add comments if provided
        if comments:
            comment_entry = {
                'timestamp': datetime.now().isoformat(),
                'user': user,
                'comment': comments
            }
            ticket['comments'].append(comment_entry)
        
        logger.info(f"Updated ticket {ticket_id} status from {old_status} to {new_status}")
        
        return {'success': True, 'old_status': old_status, 'new_status': new_status}
    
    def _validate_status_transition(self, old_status, new_status):
        """Validate that a status transition is allowed."""
        valid_transitions = {
            'New': ['Assigned', 'In Progress'],
            'Assigned': ['In Progress', 'New'],
            'In Progress': ['Pending Verification', 'Resolved', 'Assigned'],
            'Pending Verification': ['Resolved', 'Reopened', 'In Progress'],
            'Resolved': ['Closed', 'Reopened'],
            'Closed': ['Reopened'],
            'Reopened': ['Assigned', 'In Progress']
        }
        
        return new_status in valid_transitions.get(old_status, [])
    
    def generate_remediation_report(self):
        """
        Generate comprehensive remediation report.
        
        Returns:
        dict: Remediation report data
        """
        logger.info("Generating comprehensive remediation report")
        
        progress = self.track_remediation_progress()
        
        report = {
            'report_date': datetime.now().isoformat(),
            'executive_summary': {
                'total_active_tickets': progress['total_tickets'],
                'overdue_tickets': len(progress['overdue_tickets']),
                'critical_tickets': progress['by_priority'].get('Critical', 0),
                'sla_compliance_rate': progress['sla_performance']['overall_compliance'],
                'average_resolution_time': progress['sla_performance']['average_resolution_time']
            },
            'status_breakdown': dict(progress['by_status']),
            'priority_breakdown': dict(progress['by_priority']),
            'team_workload': dict(progress['team_workload']),
            'overdue_analysis': progress['overdue_tickets'],
            'upcoming_deadlines': progress['approaching_due'],
            'recent_resolutions': progress['recently_resolved'],
            'sla_performance': progress['sla_performance'],
            'recommendations': self._generate_remediation_recommendations(progress)
        }
        
        return report
    
    def _generate_remediation_recommendations(self, progress):
        """Generate recommendations based on remediation progress."""
        recommendations = []
        
        # Check for overdue tickets
        if progress['overdue_tickets']:
            recommendations.append({
                'category': 'SLA Management',
                'priority': 'High',
                'recommendation': f"Address {len(progress['overdue_tickets'])} overdue tickets immediately",
                'action': 'Escalate to management and reallocate resources'
            })
        
        # Check team workload balance
        team_workload = progress['team_workload']
        if team_workload:
            max_workload = max(team_workload.values())
            min_workload = min(team_workload.values())
            
            if max_workload > min_workload * 2:
                recommendations.append({
                    'category': 'Resource Management',
                    'priority': 'Medium',
                    'recommendation': 'Rebalance workload across teams',
                    'action': 'Consider redistributing tickets or adding resources to overloaded teams'
                })
        
        # Check SLA performance
        sla_compliance = progress['sla_performance']['overall_compliance']
        if sla_compliance < 80:
            recommendations.append({
                'category': 'Process Improvement',
                'priority': 'High',
                'recommendation': f"SLA compliance at {sla_compliance:.1f}% - below target of 90%",
                'action': 'Review remediation processes and consider automation opportunities'
            })
        
        # Check for process automation opportunities
        if progress['total_tickets'] > 20:
            recommendations.append({
                'category': 'Automation',
                'priority': 'Medium',
                'recommendation': 'Consider automating routine remediation tasks',
                'action': 'Implement automated remediation for common finding types'
            })
        
        return recommendations

def demonstrate_fafo_remediation_tracking():
    """
    Demonstrate FAFO's remediation tracking system.
    """
    print("🎯 FAFO Remediation Tracking System")
    print("=" * 45)
    
    # Create sample analysis results and collected data
    sample_analysis_results = {
        'executive_summary': {
            'total_findings': 15,
            'high_risk_findings': 4
        }
    }
    
    sample_collected_data = {
        'security_hub_findings': [
            {
                'finding_id': 'finding-1',
                'title': 'S3 bucket encryption not enabled',
                'severity': 'HIGH',
                'compliance_status': 'FAILED',
                'resource_type': 'AwsS3Bucket',
                'resource_id': 'my-test-bucket',
                'source': 'Security Hub',
                'created_at': '2024-03-20T10:00:00Z',
                'fafo_control_mapping': ['FAFO-CC6.1-DataProtection']
            },
            {
                'finding_id': 'finding-2',
                'title': 'IAM user without MFA',
                'severity': 'CRITICAL',
                'compliance_status': 'FAILED',
                'resource_type': 'AwsIamUser',
                'resource_id': 'developer-john',
                'source': 'Security Hub',
                'created_at': '2024-03-15T14:30:00Z',
                'fafo_control_mapping': ['FAFO-CC6.2-Authentication']
            }
        ],
        'config_violations': [
            {
                'finding_id': 'config-1',
                'title': 'Config Rule: s3-bucket-public-access-prohibited',
                'severity': 'MEDIUM',
                'compliance_status': 'NON_COMPLIANT',
                'resource_type': 'AwsS3Bucket',
                'resource_id': 'public-bucket',
                'source': 'Config Rules',
                'created_at': '2024-03-18T09:15:00Z',
                'fafo_control_mapping': ['FAFO-CC6.3-AccessControl']
            }
        ]
    }
    
    # Initialize and run remediation tracking
    print("\n1. Initializing FAFO remediation tracker...")
    tracker = FAFORemediationTracker()
    
    print("\n2. Creating remediation tickets...")
    creation_results = tracker.create_remediation_tickets(sample_analysis_results, sample_collected_data)
    
    # Display ticket creation results
    print(f"\n3. Ticket Creation Results:")
    print(f"   Total tickets created: {creation_results['tickets_created']}")
    print(f"   Auto-assigned tickets: {creation_results['tickets_auto_assigned']}")
    print(f"   Critical tickets: {creation_results['critical_tickets']}")
    print(f"   SLA violations detected: {creation_results['sla_violations_detected']}")
    
    if creation_results['ticket_details']:
        print(f"\n   Created Tickets:")
        for ticket in creation_results['ticket_details']:
            print(f"     • {ticket['ticket_id']}: {ticket['title']}")
            print(f"       Priority: {ticket['priority']}, Assigned: {ticket['assigned_to']}")
            print(f"       Due: {ticket['due_date'][:10]}")
    
    # Simulate some ticket updates
    print("\n4. Simulating ticket updates...")
    if creation_results['ticket_details']:
        first_ticket_id = creation_results['ticket_details'][0]['ticket_id']
        
        # Update ticket status
        update_result = tracker.update_ticket_status(
            first_ticket_id, 
            'In Progress', 
            'john.doe@fafo.com',
            'Started working on S3 encryption implementation'
        )
        
        if update_result['success']:
            print(f"   ✅ Updated {first_ticket_id} to In Progress")
        
        # Update to resolved
        update_result = tracker.update_ticket_status(
            first_ticket_id,
            'Resolved',
            'john.doe@fafo.com',
            'Encryption enabled and tested successfully'
        )
        
        if update_result['success']:
            print(f"   ✅ Updated {first_ticket_id} to Resolved")
    
    # Track progress
    print("\n5. Tracking remediation progress...")
    progress = tracker.track_remediation_progress()
    
    print(f"   Total tickets: {progress['total_tickets']}")
    print(f"   Status breakdown:")
    for status, count in progress['by_status'].items():
        print(f"     {status}: {count}")
    
    print(f"   Priority breakdown:")
    for priority, count in progress['by_priority'].items():
        print(f"     {priority}: {count}")
    
    if progress['overdue_tickets']:
        print(f"   ⚠️  Overdue tickets: {len(progress['overdue_tickets'])}")
    
    # Generate remediation report
    print("\n6. Generating remediation report...")
    report = tracker.generate_remediation_report()
    
    exec_summary = report['executive_summary']
    print(f"   📊 EXECUTIVE SUMMARY:")
    print(f"      Active tickets: {exec_summary['total_active_tickets']}")
    print(f"      Overdue tickets: {exec_summary['overdue_tickets']}")
    print(f"      Critical tickets: {exec_summary['critical_tickets']}")
    print(f"      SLA compliance: {exec_summary['sla_compliance_rate']:.1f}%")
    
    recommendations = report['recommendations']
    if recommendations:
        print(f"\n   🎯 TOP RECOMMENDATIONS:")
        for rec in recommendations[:3]:
            print(f"      • [{rec['priority']}] {rec['recommendation']}")
    
    return tracker, report

def main():
    """
    Main function demonstrating FAFO's remediation tracking system.
    """
    print("🎯 FAFO Case Study - Remediation Tracking System")
    print("=" * 60)
    
    # Run the demonstration
    tracker, report = demonstrate_fafo_remediation_tracking()
    
    print("\n✅ Lesson 5 Complete!")
    print("💡 Key Achievement: Built a comprehensive remediation tracking system")
    print("   that manages the entire lifecycle of security finding resolution.")
    print("\n🎯 Business Impact:")
    print("   - Systematic tracking prevents findings from being forgotten")
    print("   - SLA monitoring ensures timely resolution")
    print("   - Workflow automation reduces manual overhead")
    print("   - Audit trails provide compliance evidence")

"""
CHALLENGE:
1. Add a function called implement_automated_remediation() that:
   - Automatically fixes common security issues (like enabling encryption)
   - Uses AWS APIs to implement remediation steps
   - Includes rollback capabilities for failed automations
   - Generates detailed logs of automated actions

2. Create a function called setup_escalation_workflows() that:
   - Automatically escalates overdue tickets to management
   - Sends notifications via email, Slack, or other channels
   - Implements escalation matrices based on severity and age
   - Tracks escalation effectiveness and response times

3. Add a function called integrate_with_ticketing_systems() that:
   - Syncs with external systems like Jira, ServiceNow, or GitHub Issues
   - Maintains bidirectional synchronization of ticket status
   - Maps FAFO ticket fields to external system fields
   - Handles conflicts and data consistency issues

4. BONUS: Implement machine learning-based effort estimation that learns
   from historical remediation data to improve future effort predictions.
"""

if __name__ == "__main__":
    main()
