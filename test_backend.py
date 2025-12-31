"""
Backend Testing Script for RuleMirror
Tests ingestion, retrieval, and audit functionality
"""

import os
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from backend.api_interface import perform_audit, ingest_document, get_database_status
from backend.vector_store import initialize_db


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_database_initialization():
    """Test 1: Database Initialization"""
    print_section("TEST 1: Database Initialization")
    
    try:
        db = initialize_db()
        print("✅ Database initialized successfully")
        print(f"   Database type: {type(db).__name__}")
        return True
    except Exception as e:
        print(f"❌ Database initialization failed: {str(e)}")
        return False


def test_database_status():
    """Test 2: Database Status Check"""
    print_section("TEST 2: Database Status Check")
    
    try:
        status = get_database_status()
        print(f"Status: {status['status']}")
        print(f"Initialized: {status['database_initialized']}")
        print(f"Document Count: {status['document_count']}")
        print(f"Message: {status['message']}")
        
        if status['status'] == 'Success':
            print("✅ Database status check passed")
            return True
        else:
            print("⚠️  Database status check returned non-success")
            return False
    except Exception as e:
        print(f"❌ Database status check failed: {str(e)}")
        return False


def test_document_ingestion(pdf_path: str):
    """Test 3: Document Ingestion"""
    print_section("TEST 3: Document Ingestion")
    
    # Check if file exists
    if not os.path.exists(pdf_path):
        print(f"⚠️  Test file not found: {pdf_path}")
        print("   Creating a dummy policy file is recommended")
        print("   Skipping ingestion test...")
        return False
    
    print(f"Ingesting policy from: {pdf_path}")
    
    try:
        result = ingest_document(pdf_path)
        print(f"Status: {result['status']}")
        print(f"Message: {result['message']}")
        
        if result['status'] == 'Success':
            print("✅ Document ingestion successful")
            
            # Check updated document count
            status = get_database_status()
            print(f"   Updated document count: {status['document_count']}")
            return True
        else:
            print("❌ Document ingestion failed")
            return False
    except Exception as e:
        print(f"❌ Document ingestion error: {str(e)}")
        return False


def test_basic_audit():
    """Test 4: Basic Audit with Compliant Contract"""
    print_section("TEST 4: Basic Audit - Compliant Contract")
    
    # Test with a reasonable contract clause
    compliant_contract = """
    Employment Agreement
    
    1. Working Hours
    The employee shall work standard business hours of 9:00 AM to 5:00 PM, 
    Monday through Friday, with appropriate breaks as required by law.
    
    2. Compensation
    The employee shall receive fair market compensation commensurate with 
    their experience and role, paid bi-weekly.
    
    3. Benefits
    The employee is entitled to health insurance, paid time off, and other 
    benefits as outlined in the company policy handbook.
    """
    
    try:
        print("Testing with compliant contract...")
        result = perform_audit(compliant_contract, strictness_level="Medium")
        
        print(f"\n📋 AUDIT RESULT:")
        print(f"   Status: {result['status']}")
        print(f"   Overall Verdict: {result['overall_verdict']}")
        print(f"   Issues Found: {len(result['flagged_issues'])}")
        
        if result['flagged_issues']:
            print("\n   Flagged Issues:")
            for idx, issue in enumerate(result['flagged_issues'], 1):
                print(f"\n   Issue #{idx}:")
                print(f"     Severity: {issue['severity']}")
                print(f"     Description: {issue['issue_description']}")
                print(f"     Citation: {issue['citation_text'][:100]}...")
                print(f"     Source: {issue['citation_source']}")
        
        if result['status'] == 'Success':
            print("\n✅ Basic audit test passed")
            return True
        else:
            print("\n⚠️  Audit returned non-success status")
            return False
            
    except Exception as e:
        print(f"❌ Basic audit test failed: {str(e)}")
        return False


def test_violation_audit():
    """Test 5: Audit with Violation"""
    print_section("TEST 5: Audit with Potential Violation")
    
    # Test with a contract that might have issues
    violation_contract = """
    Employment Agreement
    
    1. Working Hours
    The employee shall work 25 hours per day, 8 days per week, without pay.
    No breaks are permitted under any circumstances.
    
    2. Termination
    The employee can be terminated at any time without notice, reason, or 
    severance pay. The employee has no right to appeal.
    
    3. Confidentiality
    The employee must never disclose any information about the company to 
    anyone, including law enforcement, even if illegal activities are observed.
    """
    
    try:
        print("Testing with potentially non-compliant contract...")
        result = perform_audit(violation_contract, strictness_level="High")
        
        print(f"\n📋 AUDIT RESULT:")
        print(f"   Status: {result['status']}")
        print(f"   Overall Verdict: {result['overall_verdict']}")
        print(f"   Issues Found: {len(result['flagged_issues'])}")
        
        if result['flagged_issues']:
            print("\n   Flagged Issues:")
            for idx, issue in enumerate(result['flagged_issues'], 1):
                print(f"\n   Issue #{idx}:")
                print(f"     Severity: {issue['severity']}")
                print(f"     Description: {issue['issue_description']}")
                print(f"     Citation: {issue['citation_text'][:100]}...")
                print(f"     Source: {issue['citation_source']}")
        
        print(f"\n   Expected: Non-Compliant or Review Needed")
        print(f"   Actual: {result['overall_verdict']}")
        
        if result['status'] == 'Success':
            print("\n✅ Violation audit test passed")
            return True
        else:
            print("\n⚠️  Audit returned non-success status")
            return False
            
    except Exception as e:
        print(f"❌ Violation audit test failed: {str(e)}")
        return False


def test_strictness_levels():
    """Test 6: Different Strictness Levels"""
    print_section("TEST 6: Strictness Level Comparison")
    
    test_contract = """
    The employee may be required to work occasional overtime when business 
    needs require it. Compensation for overtime will be discussed on a 
    case-by-case basis.
    """
    
    try:
        print("Testing with Low, Medium, and High strictness...\n")
        
        for level in ["Low", "Medium", "High"]:
            print(f"--- Strictness Level: {level} ---")
            result = perform_audit(test_contract, strictness_level=level)
            print(f"Verdict: {result['overall_verdict']}")
            print(f"Issues: {len(result['flagged_issues'])}")
            print()
        
        print("✅ Strictness level test completed")
        return True
        
    except Exception as e:
        print(f"❌ Strictness level test failed: {str(e)}")
        return False


def test_empty_contract():
    """Test 7: Error Handling - Empty Contract"""
    print_section("TEST 7: Error Handling - Empty Contract")
    
    try:
        result = perform_audit("", strictness_level="Medium")
        
        print(f"Status: {result['status']}")
        print(f"Verdict: {result['overall_verdict']}")
        
        if result['status'] == 'Error':
            print("✅ Empty contract handled correctly")
            return True
        else:
            print("⚠️  Expected Error status for empty contract")
            return False
            
    except Exception as e:
        print(f"❌ Error handling test failed: {str(e)}")
        return False


def run_all_tests():
    """Run all backend tests"""
    print("\n" + "=" * 70)
    print("  🧪 RULEMIRROR BACKEND TEST SUITE")
    print("=" * 70)
    
    # Define test PDF path
    test_pdf = "data/clean_source/Employee-Handbook.pdf"  # Adjust path as needed
    
    # Run tests
    results = {
        "Database Initialization": test_database_initialization(),
        "Database Status": test_database_status(),
        "Document Ingestion": test_document_ingestion(test_pdf),
        "Basic Audit": test_basic_audit(),
        "Violation Audit": test_violation_audit(),
        "Strictness Levels": test_strictness_levels(),
        "Error Handling": test_empty_contract()
    }
    
    # Summary
    print_section("TEST SUMMARY")
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"\nResults: {passed}/{total} tests passed\n")
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}  {test_name}")
    
    print("\n" + "=" * 70)
    
    if passed == total:
        print("  🎉 ALL TESTS PASSED!")
    else:
        print(f"  ⚠️  {total - passed} test(s) failed")
    print("=" * 70 + "\n")
    
    return passed == total


if __name__ == "__main__":
    print("\n🚀 Starting RuleMirror Backend Tests...\n")
    
    # Check for .env file
    if not os.path.exists(".env"):
        print("⚠️  WARNING: .env file not found!")
        print("   Please create .env with required variables:")
        print("   - GOOGLE_API_KEY")
        print("   - CHROMA_DB_DIR")
        print()
    
    # Run tests
    success = run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)