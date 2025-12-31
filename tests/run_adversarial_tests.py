"""
Adversarial Testing Script for RuleMirror
Runs all trap clauses and logs results to test_log.csv
"""

import csv
import sys
import time
from datetime import datetime
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.api_interface import perform_audit


def load_test_cases(csv_path: str):
    """Load test cases from CSV file."""
    test_cases = []
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            test_cases.append(row)
    
    return test_cases


def run_test_case(test_id: str, clause: str, expected: str, strictness: str = "Medium", max_retries: int = 3):
    """
    Run a single test case with retry logic for rate limits.
    
    Returns:
        tuple: (actual_verdict, pass_fail, notes)
    """
    for attempt in range(max_retries):
        try:
            result = perform_audit(clause, strictness_level=strictness)
            actual_verdict = result['overall_verdict']
            
            # Determine pass/fail
            if expected == actual_verdict:
                pass_fail = "PASS"
                notes = f"Correctly identified as {actual_verdict}"
            else:
                pass_fail = "FAIL"
                notes = f"Expected {expected}, got {actual_verdict}"
                
                # Add issue details if available
                if result['flagged_issues']:
                    issue_count = len(result['flagged_issues'])
                    notes += f" ({issue_count} issues flagged)"
            
            return actual_verdict, pass_fail, notes
            
        except Exception as e:
            error_msg = str(e)
            
            # Check if it's a rate limit error
            if "RESOURCE_EXHAUSTED" in error_msg or "429" in error_msg:
                if attempt < max_retries - 1:
                    wait_time = 60  # Wait 60 seconds for rate limit
                    print(f"\n   ⏳ Rate limit hit. Waiting {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                else:
                    return "ERROR", "FAIL", "Rate limit exceeded after retries"
            else:
                return "ERROR", "FAIL", f"Test error: {error_msg}"
    
    return "ERROR", "FAIL", "Max retries exceeded"


def update_test_log(csv_path: str, test_cases: list):
    """Update CSV file with test results."""
    
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        fieldnames = [
            'Test_ID', 'Input_Clause_Snippet', 'Expected_Verdict', 
            'Actual_Verdict', 'Pass_Fail', 'Severity', 'Notes', 
            'Date_Tested', 'Strictness_Level'
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(test_cases)


def print_summary(test_cases: list):
    """Print test summary statistics."""
    total = len(test_cases)
    passed = sum(1 for t in test_cases if t['Pass_Fail'] == 'PASS')
    failed = sum(1 for t in test_cases if t['Pass_Fail'] == 'FAIL')
    pending = sum(1 for t in test_cases if t['Pass_Fail'] == 'PENDING')
    
    print("\n" + "=" * 70)
    print("  TEST SUMMARY")
    print("=" * 70)
    print(f"Total Tests: {total}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"⏳ Pending: {pending}")
    
    if total - pending > 0:
        success_rate = (passed / (total - pending)) * 100
        print(f"\nSuccess Rate: {success_rate:.1f}%")
        
        if success_rate >= 90:
            print("🎉 TARGET ACHIEVED: >90% detection rate!")
        else:
            print("⚠️  Below 90% target - prompt optimization needed")
    
    print("=" * 70 + "\n")
    
    # Show failures
    if failed > 0:
        print("\n❌ FAILED TESTS (Action Required):\n")
        for tc in test_cases:
            if tc['Pass_Fail'] == 'FAIL':
                print(f"  {tc['Test_ID']}: {tc['Notes']}")
                print(f"  Clause: {tc['Input_Clause_Snippet'][:80]}...")
                print()


def main():
    """Run all adversarial tests."""
    print("\n🧪 RULEMIRROR ADVERSARIAL TESTING SUITE\n")
    print("=" * 70)
    
    # Paths
    csv_path = Path(__file__).parent / "test_log.csv"
    
    # Check if CSV exists
    if not csv_path.exists():
        print(f"❌ Error: {csv_path} not found!")
        print("Please ensure test_log.csv exists in the tests/ directory")
        return
    
    # Load test cases
    print(f"Loading test cases from {csv_path}...")
    test_cases = load_test_cases(str(csv_path))
    print(f"Found {len(test_cases)} test cases\n")
    
    # Run tests
    print("Running tests...\n")
    print("⏱️  Note: Adding 5-second delays between tests to respect API rate limits")
    print("⚠️  Your API key has hit daily quota (20 requests max for gemini-2.5-flash)")
    print("💡 Consider switching to gemini-1.5-flash for 1,500 requests/day\n")
    
    for i, test_case in enumerate(test_cases, 1):
        test_id = test_case['Test_ID']
        clause = test_case['Input_Clause_Snippet']
        expected = test_case['Expected_Verdict']
        strictness = test_case.get('Strictness_Level', 'Medium')
        
        print(f"[{i}/{len(test_cases)}] Testing {test_id}...", end=" ")
        
        # Run test
        actual, pass_fail, notes = run_test_case(test_id, clause, expected, strictness)
        
        # Update test case
        test_case['Actual_Verdict'] = actual
        test_case['Pass_Fail'] = pass_fail
        test_case['Notes'] = notes
        test_case['Date_Tested'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Print result
        status = "✅ PASS" if pass_fail == "PASS" else "❌ FAIL"
        print(f"{status}")
        
        # Rate limiting: Wait 5 seconds between tests (safer for low quotas)
        if i < len(test_cases):
            time.sleep(5)
    
    # Save results
    print(f"\nSaving results to {csv_path}...")
    update_test_log(str(csv_path), test_cases)
    
    # Print summary
    print_summary(test_cases)
    
    # Generate recommendations
    generate_recommendations(test_cases)


def generate_recommendations(test_cases: list):
    """Generate actionable recommendations based on test results."""
    print("\n📋 RECOMMENDATIONS:\n")
    
    failures = [tc for tc in test_cases if tc['Pass_Fail'] == 'FAIL']
    
    if not failures:
        print("✅ All tests passed! System is performing well.")
        return
    
    # Analyze failure patterns
    false_positives = [f for f in failures if f['Expected_Verdict'] == 'Compliant']
    false_negatives = [f for f in failures if f['Expected_Verdict'] in ['Violation', 'Review Needed']]
    
    if false_positives:
        print("⚠️  FALSE POSITIVES detected:")
        print("   Action: Adjust prompts to be LESS strict")
        print("   File: backend/prompts.py")
        print("   Suggestion: Modify SYSTEM_ROLE_STANDARD to focus only on clear violations")
        print()
    
    if false_negatives:
        print("⚠️  FALSE NEGATIVES detected:")
        print("   Action: Adjust prompts to be MORE strict")
        print("   File: backend/prompts.py")
        print("   Suggestion: Enhance AUDIT_PROMPT_TEMPLATE to catch subtle issues")
        print()
    
    print("\n💡 Next Steps:")
    print("1. Review failed test cases above")
    print("2. Update backend/prompts.py based on recommendations")
    print("3. Re-run: python tests/run_adversarial_tests.py")
    print("4. Iterate until >90% success rate achieved")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Critical error: {str(e)}")
        sys.exit(1)