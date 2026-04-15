# Lesson 1: Environment Setup and Course Overview

## Learning Objectives

By the end of this lesson, you will:
- Understand why Python is essential for modern GRC work
- Have a properly configured Python development environment
- Know how to run Python scripts and interact with the Python interpreter
- Understand the course structure and learning path

## Why Python for GRC Engineering?

As a GRC engineer working with AWS, you deal with massive amounts of security data every day:
- Thousands of Security Hub findings
- Config rule compliance results across hundreds of resources  
- CloudTrail logs with millions of events
- Audit evidence from multiple sources

**Manual processes don't scale.** Clicking through the AWS console to check 500 S3 buckets for encryption would take hours. Writing a Python script to do the same task takes 5 minutes to run.

**Python is the language of data.** Most security tools, compliance frameworks, and AWS services provide Python SDKs. Learning Python means you can automate any GRC task.

## What You'll Build in This Course

By the end of this course, you'll have built:

1. **Chapter 7**: A complete S3 encryption compliance auditor
2. **Chapter 8**: An automated Security Hub findings processor that exports to Excel
3. **Chapter 9**: A production-ready Lambda function that generates weekly compliance reports

## Environment Setup

### 1. Verify Python Installation

Open your terminal/command prompt and run:

```bash
python --version
```

You should see Python 3.11 or higher. If not, download from [python.org](https://python.org).

### 2. Create Project Directory

Navigate to where you downloaded this course:

```bash
cd C:\Users\dmart\CascadeProjects\grc-python-course
```

### 3. Create Virtual Environment

A virtual environment keeps your course dependencies separate from other Python projects:

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` at the beginning of your command prompt.

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `boto3` - AWS SDK for Python
- `pandas` - Data analysis library
- `openpyxl` - Excel file handling
- `xlsxwriter` - Advanced Excel formatting
- `pytest` - Testing framework
- `requests` - HTTP library

### 6. Test Your Setup

Create a simple test file:

```python
# test_setup.py
import boto3
import pandas as pd
import json

print("✅ All imports successful!")
print(f"✅ Python version: {__import__('sys').version}")
print("✅ Ready to start learning Python for GRC!")
```

Run it:
```bash
python test_setup.py
```

## Understanding the Course Structure

### Mock Data Approach

All lessons use **mock data** from the `mock_data/` folder. This means:
- ✅ No AWS credentials required to start learning
- ✅ Consistent, predictable data for learning
- ✅ Safe to experiment without affecting real AWS resources
- ✅ Works offline

### Lesson File Structure

Every Python lesson follows this pattern:

```python
"""
Lesson X: Topic Name

LEARNING OBJECTIVE:
What you'll learn in this lesson

GRC CONNECTION:
How this applies to real compliance work

MOCK DATA:
What sample data we're using
"""

# Import statements with explanations
import json  # For reading JSON files

# Main lesson code with detailed comments
def main():
    # Every line explained
    pass

# CHALLENGE section at the bottom
"""
CHALLENGE:
Try extending this script by...
"""

if __name__ == "__main__":
    main()
```

### Getting Help

- **Comments**: Every line of code has a comment explaining what it does
- **Docstrings**: Every function explains its purpose and parameters
- **Error handling**: Examples show what can go wrong and how to handle it
- **GRC context**: Comments explain why each technique matters for compliance work

## Next Steps

1. **Complete Lesson 2**: Learn Python variables using AWS resource examples
2. **Practice regularly**: Run each script multiple times with different inputs
3. **Read the comments**: They contain the real learning content
4. **Try the challenges**: Extend each script to deepen your understanding

## GRC Career Impact

After mastering Python for GRC, you'll be able to:

- **Automate compliance reporting** - Generate executive dashboards automatically
- **Scale security assessments** - Check thousands of resources in minutes
- **Integrate security tools** - Connect findings from multiple sources
- **Build custom solutions** - Create tools specific to your organization's needs
- **Advance your career** - Python skills are highly valued in cybersecurity

Ready to transform your GRC work with Python? Let's start with variables and data types in Lesson 2!
