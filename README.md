# GRC Python Course for AWS Engineers

## Course Overview

This comprehensive interactive Python course is designed specifically for GRC (Governance, Risk, and Compliance) engineers working with AWS. Based on "GRC Engineering for AWS" by AJ Yawn, this course covers Section 3 - Python for GRC Engineering (Chapters 7, 8, and 9).

## Learning Objectives

By the end of this course, you will be able to:

- **Chapter 7**: Understand Python fundamentals through GRC use cases
- **Chapter 8**: Automate AWS compliance reporting with Python and spreadsheets
- **Chapter 9**: Build production-ready GRC automation systems

## Prerequisites

- **Python 3.11** or higher installed
- **VS Code** or **Windsurf** IDE recommended
- **No AWS credentials required** to start - all lessons work with mock data
- Basic understanding of AWS services (S3, IAM, Security Hub) helpful but not required

## Setup Instructions

1. **Clone or download this course**:
   ```bash
   git clone <repository-url>
   cd grc-python-course
   ```

2. **Create a Python virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. **Install required packages**:
   ```bash
   pip install -r requirements.txt
   ```

## Chapter-by-Chapter Learning Path

### Chapter 7: Why Python for GRC (8 hours)
**Focus**: Python fundamentals with GRC context

1. **lesson_1_setup.md** (30 min) - Environment setup and course overview
2. **lesson_2_variables_and_types.py** (1 hour) - Variables for AWS resources
3. **lesson_3_control_flow.py** (1.5 hours) - Logic for compliance checks
4. **lesson_4_functions.py** (1.5 hours) - Reusable compliance functions
5. **lesson_5_modules.py** (1 hour) - Organizing GRC code
6. **lesson_6_compliance_script.py** (2 hours) - Complete S3 encryption audit
7. **Exercises** (30 min) - Practice problems

### Chapter 8: Python, AWS, and Spreadsheets (12 hours)
**Focus**: AWS automation and data processing

1. **lesson_1_boto3_setup.md** (30 min) - AWS SDK introduction
2. **lesson_2_credentials.py** (1 hour) - Safe credential management
3. **lesson_3_security_hub.py** (1.5 hours) - Fetching security findings
4. **lesson_4_config_rules.py** (1.5 hours) - Config compliance data
5. **lesson_5_cloudtrail.py** (1.5 hours) - Audit trail analysis
6. **lesson_6_pandas_json.py** (2 hours) - Data transformation with pandas
7. **lesson_7_excel_export.py** (2 hours) - Professional reporting
8. **lesson_8_ingest_spreadsheets.py** (1.5 hours) - Processing auditor data
9. **Exercises** (30 min) - Integration challenges

### Chapter 9: FAFO Case Study (8 hours)
**Focus**: Production-ready GRC systems

1. **lesson_1_overview.md** (30 min) - Case study introduction
2. **lesson_2_security_hub_standards.py** (1.5 hours) - Control management
3. **lesson_3_audit_manager_setup.md** (1 hour) - AWS Audit Manager
4. **lesson_4_gitlab_integration.py** (2 hours) - DevSecOps integration
5. **lesson_5_weekly_lambda_report.py** (2.5 hours) - Automated reporting
6. **lesson_6_iam_auditor_role.py** (1 hour) - Secure access patterns
7. **Exercises** (30 min) - Final project

**Total Estimated Time**: 28 hours

## How to Run Each Lesson

Each Python lesson file is designed to be run independently:

```bash
# Navigate to the appropriate chapter folder
cd chapter_7_why_python

# Run a lesson file
python lesson_2_variables_and_types.py
```

All lessons use mock data from the `mock_data/` folder, so no AWS credentials are needed initially.

## When You're Ready for Real AWS

After completing Chapter 8, you'll be ready to connect real AWS credentials:

1. **Install AWS CLI**: `pip install awscli`
2. **Configure credentials**: `aws configure`
3. **Set environment variables**:
   ```bash
   export AWS_PROFILE=your-profile
   export AWS_REGION=us-east-1
   ```
4. **Test connection**: Run `lesson_2_credentials.py` - it will detect real credentials

## GRC Terms Glossary

- **ASFF**: AWS Security Finding Format - standardized JSON for security findings
- **CIS**: Center for Internet Security - security configuration benchmarks
- **Compliance Status**: Whether a resource meets a specific security requirement
- **Control**: A security requirement or safeguard (e.g., "encrypt data at rest")
- **Evidence**: Documentation proving compliance with a control
- **Finding**: A security issue discovered by AWS services or third-party tools
- **FSBP**: Foundational Security Best Practices - AWS's security standard
- **GRC**: Governance, Risk, and Compliance - managing organizational risk
- **Remediation**: Fixing a security issue or compliance gap
- **Resource**: An AWS component (EC2 instance, S3 bucket, IAM user, etc.)
- **Severity**: How critical a security finding is (LOW, MEDIUM, HIGH, CRITICAL)

## Course Philosophy

This course teaches Python through the lens of real GRC work. Every example, exercise, and project relates to actual compliance tasks you'll encounter as a GRC engineer. We believe in:

- **Learning by doing** - every concept includes hands-on practice
- **Real-world relevance** - no toy examples, only practical GRC scenarios  
- **Safety first** - all lessons work offline with mock data
- **Progressive complexity** - from basic variables to production Lambda functions

## Getting Help

- Each lesson file contains detailed comments explaining every line
- Exercise solutions are provided in `exercises/solutions/` folders
- Mock data files show expected input/output formats
- Error handling examples teach you what can go wrong and why

## Next Steps After Completion

Upon finishing this course, you'll be equipped to:

- Automate compliance reporting for your organization
- Build custom GRC tools using AWS APIs
- Process and analyze security data at scale
- Integrate security findings from multiple sources
- Create executive dashboards and audit reports

Ready to transform your GRC career with Python? Let's get started!
