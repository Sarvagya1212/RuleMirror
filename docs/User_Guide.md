# RuleMirror User Guide 📘

**Version 1.0 | AI-Powered Contract Compliance Auditor**

---

## Table of Contents
1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Step-by-Step Workflow](#step-by-step-workflow)
4. [Understanding Results](#understanding-results)
5. [Best Practices](#best-practices)
6. [Troubleshooting](#troubleshooting)

---

## Introduction

### What is RuleMirror?
RuleMirror is an AI-powered tool that automatically reviews draft contracts against your organization's policies. It identifies compliance violations, missing clauses, and ambiguous language—saving you hours of manual review time.

### Who Should Use This?
- Legal teams reviewing contracts
- Procurement officers validating vendor agreements
- Compliance officers auditing legal documents
- Contract managers ensuring policy adherence

### What You Need
- Draft contract (text format)
- Company policy documents (PDF format)
- Internet connection (for AI processing)

---

## Getting Started

### Prerequisites Checklist
Before using RuleMirror, ensure you have:

- [ ] RuleMirror installed (see README.md)
- [ ] Google API key configured in `.env` file
- [ ] At least one policy document ingested into the database
- [ ] Draft contract ready for review

### First-Time Setup (5 minutes)

**Step 1: Verify Installation**
```bash
# Open terminal in RuleMirror folder
python test_backend.py
```
✅ If you see "ALL TESTS PASSED", you're ready to go!

**Step 2: Add Your First Policy**
```bash
# Place your policy PDF in data/clean_source/
# Then run:
python -c "from backend.api_interface import ingest_document; print(ingest_document('data/clean_source/your_policy.pdf'))"
```

---

## Step-by-Step Workflow

### Stage 1: Configuration
**Upload Your Organization's Policies**

1. **Prepare Policy Documents**
   - Ensure PDFs are text-searchable (not scanned images)
   - Remove headers/footers (page numbers, "DRAFT" watermarks)
   - Save cleaned versions in `data/clean_source/`

2. **Ingest Policies into Database**
   ```python
   from backend.api_interface import ingest_document
   
   # Example: Add procurement policy
   result = ingest_document('data/clean_source/procurement_policy.pdf')
   print(result['message'])
   # Output: "Document successfully ingested: ..."
   ```

3. **Verify Database Status**
   ```python
   from backend.api_interface import get_database_status
   
   status = get_database_status()
   print(f"Documents in database: {status['document_count']}")
   ```

### Stage 2: Execution
**Run Contract Audit**

1. **Prepare Your Draft Contract**
   - Copy the contract text
   - Remove any sensitive information if testing
   - Save as a string variable

2. **Choose Strictness Level**
   - **Low**: Quick check for obvious violations
   - **Medium**: Standard compliance review (recommended)
   - **High**: Thorough review flagging any ambiguity

3. **Run the Audit**
   ```python
   from backend.api_interface import perform_audit
   
   # Your draft contract
   contract_text = """
   1. Payment Terms
   Payment shall be made within 90 days of invoice receipt.
   
   2. Termination
   Either party may terminate at any time without notice.
   """
   
   # Run audit
   result = perform_audit(contract_text, strictness_level="Medium")
   ```

### Stage 3: Interpretation
**Understanding Your Results**

The audit returns a structured report with three key components:

#### 1. Overall Status
```python
result['status']  # "Success" or "Error"
```
- **Success**: Audit completed normally
- **Error**: System issue (check error message)

#### 2. Overall Verdict
```python
result['overall_verdict']  # Compliance assessment
```
- 🟢 **"Compliant"**: No violations detected
- 🔴 **"Non-Compliant"**: Serious violations found
- 🟡 **"Review Needed"**: Potential issues or ambiguities

#### 3. Flagged Issues List
```python
for issue in result['flagged_issues']:
    print(f"Severity: {issue['severity']}")
    print(f"Issue: {issue['issue_description']}")
    print(f"Rule Violated: {issue['citation_text']}")
    print(f"Source: {issue['citation_source']}")
```

---

## Understanding Results

### Severity Levels Explained

#### 🔴 High Severity
**Definition**: Critical violations that pose significant legal or financial risk

**Examples:**
- Direct contradiction of policy terms (e.g., Net-90 instead of Net-30)
- Missing legally required clauses (e.g., GDPR data protection)
- Violations of labor laws or regulations

**Action Required**: 
✋ **STOP** - Do not proceed with contract. Requires immediate correction.

#### 🟡 Medium Severity
**Definition**: Notable issues that could lead to disputes or compliance problems

**Examples:**
- Missing recommended clauses (e.g., Right to Audit)
- Ambiguous language ("reasonable time" vs specific deadline)
- Deviations from standard practices

**Action Required**: 
⚠️ **REVIEW** - Have legal counsel review before proceeding. May need revision.

#### 🟢 Low Severity
**Definition**: Minor issues or areas for improvement

**Examples:**
- Non-standard wording (but still compliant)
- Optional enhancements suggested
- Best practice recommendations

**Action Required**: 
✅ **CONSIDER** - Optional improvements. Can proceed but note for future.

### Reading the Citation

Each issue includes a citation showing the source of the rule:

```
Citation: "Payment terms shall not exceed Net-45"
Source: procurement_policy.pdf, Page 7
```

**What to do:**
1. Locate the cited page in your policy document
2. Read the full context of the rule
3. Compare with the contract clause
4. Discuss with legal if interpretation is unclear

---

## Best Practices

### For Best Results

#### 1. Keep Policies Updated
- ✅ Ingest new versions when policies change
- ✅ Remove old policy versions from database
- ✅ Date your policy filenames (e.g., `policy_2025.pdf`)

#### 2. Clean Your Input
- ✅ Remove unnecessary formatting from contracts
- ✅ Break long contracts into logical sections
- ✅ Use plain text, avoid tables/images when possible

#### 3. Use Appropriate Strictness
| Contract Type | Recommended Level |
|--------------|-------------------|
| Initial draft | Low |
| Internal review | Medium |
| Final approval | High |
| Simple agreements | Low-Medium |
| Complex deals | High |

#### 4. Validate Results
- ❌ Don't blindly trust AI output
- ✅ Have legal review critical contracts
- ✅ Use RuleMirror as first-pass screening
- ✅ Document your review process

### Common Workflows

**Workflow A: Quick Screening**
```
1. Run audit on Low strictness
2. Address High severity issues only
3. Flag contract for full legal review if needed
```

**Workflow B: Thorough Review**
```
1. Run audit on Medium strictness
2. Address all High and Medium issues
3. Re-run audit to verify fixes
4. Run final High strictness check
5. Legal counsel final review
```

**Workflow C: Vendor Contract Review**
```
1. Ingest relevant policies (procurement, data security)
2. Run audit on received vendor contract
3. Generate report for negotiations
4. Re-audit after revisions
```

---

## Troubleshooting

### Issue: "No violations detected" on obviously bad contract

**Possible Causes:**
- Database empty (no policies ingested)
- Policy doesn't cover the specific area
- Strictness level too low

**Solutions:**
1. Check database status: `get_database_status()`
2. Verify policy covers the contract area
3. Try High strictness level
4. Review `backend/prompts.py` configuration

---

### Issue: Too many false positives

**Possible Causes:**
- Strictness level too high
- Prompt configuration too aggressive
- Policy definitions too rigid

**Solutions:**
1. Lower strictness to Medium or Low
2. Adjust prompts in `backend/prompts.py`
3. Run adversarial tests to calibrate

---

### Issue: Slow performance (>30 seconds)

**Possible Causes:**
- Contract too long (>5000 words)
- Large policy database (>100MB)
- Network/API rate limits

**Solutions:**
1. Break contract into sections
2. Audit high-risk sections first
3. Check internet connection
4. Verify API key has quota remaining

---

## Quick Reference Card

### Essential Commands

```python
# 1. Ingest policy
from backend.api_interface import ingest_document
ingest_document('data/clean_source/policy.pdf')

# 2. Check database
from backend.api_interface import get_database_status
print(get_database_status())

# 3. Audit contract
from backend.api_interface import perform_audit
result = perform_audit("contract text", strictness_level="Medium")

# 4. Print results
print(f"Verdict: {result['overall_verdict']}")
for issue in result['flagged_issues']:
    print(f"- {issue['severity']}: {issue['issue_description']}")
```

### Decision Tree

```
Contract Draft Received
        ↓
    Urgent? ──→ Yes ──→ Low Strictness Quick Scan
        ↓
       No
        ↓
    Medium Strictness Full Audit
        ↓
    High Severity Issues? ──→ Yes ──→ STOP - Requires Legal Review
        ↓
       No
        ↓
    Medium Issues? ──→ Yes ──→ Review with Team Lead
        ↓
       No
        ↓
    Run High Strictness Final Check
        ↓
    Issues? ──→ Yes ──→ Address or Document Risk
        ↓
       No
        ↓
    ✅ Proceed to Signature
```

---

## Support & Resources

**Need Help?**
- 📖 Full Documentation: `README.md`
- 🐛 Report Issues: GitHub Issues
- 📧 Email Support: support@rulemirror.example.com
- 💬 Community: [Discord/Slack link]

**Training Resources:**
- Video Tutorial: [YouTube link]
- Sample Contracts: `tests/test_data/`
- Example Policies: `data/examples/`

---

**Last Updated**: January 2025  
**Version**: 1.0.0  
**Next Review**: Quarterly

---

## Appendix: Sample Output

### Example 1: Compliant Contract
```python
{
    "status": "Success",
    "overall_verdict": "Compliant",
    "flagged_issues": []
}
```
✅ **Action**: Contract meets all policy requirements. Proceed to signature.

### Example 2: Non-Compliant Contract
```python
{
    "status": "Success",
    "overall_verdict": "Non-Compliant",
    "flagged_issues": [
        {
            "severity": "High",
            "issue_description": "Payment terms exceed policy maximum",
            "citation_text": "Payment shall not exceed Net-45 days",
            "citation_source": "procurement_policy.pdf, Page 7"
        },
        {
            "severity": "Medium",
            "issue_description": "Missing Right to Audit clause",
            "citation_text": "All vendor contracts must include audit rights",
            "citation_source": "procurement_policy.pdf, Page 12"
        }
    ]
}
```
❌ **Action**: Do not sign. Requires revisions to address High severity issues.

### Example 3: Review Needed
```python
{
    "status": "Success",
    "overall_verdict": "Review Needed",
    "flagged_issues": [
        {
            "severity": "Medium",
            "issue_description": "Vague delivery timeline",
            "citation_text": "Delivery schedules must specify exact dates",
            "citation_source": "procurement_policy.pdf, Page 9"
        }
    ]
}
```
⚠️ **Action**: Have legal counsel clarify ambiguous terms before signing.

---

**End of User Guide**