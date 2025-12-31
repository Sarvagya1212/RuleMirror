"""
Create a simple test policy document for RuleMirror testing
This creates a text file that can be converted to PDF
"""

test_policy_content = """
CORPORATE COMPLIANCE POLICY
Version 1.0 - Effective Date: January 1, 2025

================================
1. PAYMENT TERMS POLICY
================================

1.1 Standard Payment Terms
All vendor payments must be completed within thirty (30) business days of invoice receipt, commonly known as Net-30 terms.

1.2 Maximum Payment Period
Under no circumstances shall payment terms exceed forty-five (45) business days (Net-45). Any contract specifying payment periods beyond Net-45 is non-compliant and requires executive approval.

1.3 Late Payment Penalties
Invoices not paid within the specified Net-30 period may incur late fees of 2% per month.

================================
2. EMPLOYMENT POLICY
================================

2.1 Working Hours
Standard full-time employment consists of forty (40) hours per week, typically scheduled as eight (8) hours per day, five (5) days per week.

2.2 Overtime
Any work exceeding 40 hours per week must be classified as overtime and compensated at a rate of 1.5x the regular hourly rate, in compliance with labor laws.

2.3 Maximum Work Hours
No employee shall be required or scheduled to work more than fifty (50) hours per week on a regular basis without explicit written consent and additional compensation.

================================
3. CONFIDENTIALITY POLICY
================================

3.1 Confidentiality Period
All confidential information must remain protected for a minimum of five (5) years following termination of employment or contract.

3.2 Definition of Confidential Information
Confidential information includes but is not limited to: trade secrets, customer lists, financial data, strategic plans, and proprietary methodologies.

3.3 Exceptions
Confidentiality obligations do not apply to information that:
- Is already publicly available
- Was independently developed
- Is required to be disclosed by law

================================
4. CONTRACT TERMINATION POLICY
================================

4.1 Notice Period
Either party wishing to terminate a contract must provide written notice at least thirty (30) days in advance of the intended termination date.

4.2 Immediate Termination
Contracts may only be terminated immediately in cases of:
- Material breach of contract
- Fraud or misrepresentation
- Bankruptcy or insolvency
- Violation of applicable laws

4.3 Termination Without Cause
Termination without cause requires sixty (60) days written notice and may include severance obligations as specified in individual contracts.

================================
5. DATA PROTECTION POLICY
================================

5.1 GDPR Compliance
All contracts involving personal data processing must include:
- Clear specification of data types collected
- Purpose limitation clauses
- Data subject rights acknowledgment
- Security measures description
- Breach notification procedures (within 72 hours)

5.2 Data Processor Obligations
Third-party data processors must:
- Process data only on documented instructions
- Ensure data security and confidentiality
- Assist with data subject requests
- Delete or return data upon contract termination

5.3 International Data Transfers
Cross-border data transfers must comply with:
- Standard Contractual Clauses (SCCs)
- Adequate protection mechanisms
- Local data protection authority requirements

================================
6. VENDOR MANAGEMENT POLICY
================================

6.1 Right to Audit
All vendor contracts must include a "Right to Audit" clause allowing the company to:
- Review vendor's books and records
- Verify compliance with contract terms
- Assess security and data protection measures
- Conduct audits with reasonable notice (minimum 7 days)

6.2 Service Level Agreements
Service delivery contracts must specify:
- Clear performance metrics
- Response time requirements (e.g., "within 24 hours")
- Uptime guarantees (e.g., 99.9% availability)
- Penalties for non-performance

6.3 Delivery Timelines
All goods and services must have specific delivery dates or timeframes:
- Goods: Specific delivery date or "within X business days"
- Services: Defined completion milestones
- Vague terms like "reasonable time" or "best efforts" are not acceptable

================================
7. REPORTING REQUIREMENTS
================================

7.1 Vendor Reporting
Vendors must provide:
- Monthly performance reports
- Quarterly financial statements
- Annual compliance certifications

7.2 Report Delivery
Reports must be submitted within ten (10) business days of the end of each reporting period.

7.3 Ad-Hoc Reporting
Additional reports may be requested with reasonable notice, to be provided within five (5) business days of request.

================================
8. LEGAL JURISDICTION
================================

8.1 Governing Law
All contracts must specify a single, consistent governing law jurisdiction. Contradictory jurisdiction clauses within the same contract are prohibited.

8.2 Dispute Resolution
Preferred dispute resolution order:
1. Good faith negotiation (30 days)
2. Mediation (if negotiation fails)
3. Binding arbitration
4. Litigation (as last resort)

8.3 Venue
The venue for any legal proceedings must be clearly specified and must align with the governing law jurisdiction.

================================
9. CONTRACT ASSIGNMENT
================================

9.1 Assignment Restrictions
Contracts may not be assigned or transferred to third parties without prior written consent from all parties.

9.2 Change of Control
A change of control (acquisition, merger) may trigger assignment provisions and require notification within thirty (30) days.

================================
10. COMPLIANCE ENFORCEMENT
================================

10.1 Mandatory Review
All contracts must undergo compliance review before execution.

10.2 Non-Compliance Consequences
Non-compliant contracts may:
- Be rejected during review
- Require renegotiation
- Need executive waiver approval
- Result in termination of existing agreements

10.3 Regular Audits
Existing contracts will be audited annually to ensure ongoing compliance with updated policies.

================================
END OF POLICY DOCUMENT
================================

Document Control:
- Version: 1.0
- Effective Date: January 1, 2025
- Last Reviewed: January 1, 2025
- Next Review: January 1, 2026
- Owner: Legal Department
- Approval: Chief Legal Officer

For questions or clarifications, contact legal@company.com
"""

def create_policy_file():
    """Create the test policy text file"""
    import os
    from pathlib import Path
    
    # Create data/clean_source directory if it doesn't exist
    policy_dir = Path("data/clean_source")
    policy_dir.mkdir(parents=True, exist_ok=True)
    
    # Write policy to text file
    policy_path = policy_dir / "test_policy.txt"
    
    with open(policy_path, 'w', encoding='utf-8') as f:
        f.write(test_policy_content)
    
    print(f"✅ Test policy created: {policy_path}")
    print(f"\n📄 File contains {len(test_policy_content)} characters")
    print(f"📄 Covers: Payments, Employment, Confidentiality, Termination, Data Protection, etc.")
    
    print("\n" + "="*70)
    print("NEXT STEPS:")
    print("="*70)
    print("\n1. CONVERT TO PDF:")
    print("   Option A: Use online converter")
    print("   - Go to: https://www.ilovepdf.com/txt_to_pdf")
    print("   - Upload: data/clean_source/test_policy.txt")
    print("   - Download as: test_policy.pdf")
    print("   - Save to: data/clean_source/test_policy.pdf")
    print()
    print("   Option B: Use Microsoft Word")
    print("   - Open the .txt file")
    print("   - File → Save As → PDF")
    print("   - Save to: data/clean_source/test_policy.pdf")
    print()
    print("   Option C: Use Python (if you have reportlab)")
    print("   - pip install reportlab")
    print("   - Run: python -c \"from create_test_policy import convert_to_pdf; convert_to_pdf()\"")
    print()
    print("2. INGEST THE PDF:")
    print("   python -c \"from backend.api_interface import ingest_document;")
    print("   print(ingest_document('data/clean_source/test_policy.pdf'))\"")
    print()
    print("3. RUN TESTS AGAIN:")
    print("   python tests/run_adversarial_tests.py")
    print("\n" + "="*70)
    
    return policy_path


def convert_to_pdf():
    """Convert the text policy to PDF using reportlab (optional)"""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from pathlib import Path
        
        policy_path = Path("data/clean_source/test_policy.pdf")
        
        # Create PDF
        doc = SimpleDocTemplate(str(policy_path), pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Split content into paragraphs
        paragraphs = test_policy_content.split('\n\n')
        
        for para in paragraphs:
            if para.strip():
                if para.strip().startswith('='):
                    continue  # Skip separator lines
                p = Paragraph(para.replace('\n', '<br/>'), styles['Normal'])
                story.append(p)
                story.append(Spacer(1, 0.2*inch))
        
        doc.build(story)
        
        print(f"✅ PDF created: {policy_path}")
        print("\nNow run:")
        print(f"python -c \"from backend.api_interface import ingest_document;")
        print(f"print(ingest_document('{policy_path}'))\"")
        
    except ImportError:
        print("❌ reportlab not installed")
        print("Install with: pip install reportlab")
        print("Or use manual conversion methods above")


if __name__ == "__main__":
    create_policy_file()