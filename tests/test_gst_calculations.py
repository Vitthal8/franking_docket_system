"""
Test Suite for GST Calculations
Comprehensive tests for all GST calculation scenarios
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from decimal import Decimal
from config.gst_rules import GSTRules
from services.gst_calculator import GSTCalculator
from models.article import Article


class TestGSTCalculations:
    """Test suite for GST calculations"""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.tests = []
    
    def assert_equal(self, actual, expected, test_name):
        """Assert two values are equal"""
        if actual == expected:
            self.passed += 1
            self.tests.append((test_name, "PASS", f"✓ {actual} == {expected}"))
            return True
        else:
            self.failed += 1
            self.tests.append((test_name, "FAIL", f"✗ {actual} != {expected}"))
            return False
    
    def assert_almost_equal(self, actual, expected, tolerance, test_name):
        """Assert two values are almost equal (within tolerance)"""
        diff = abs(actual - expected)
        if diff <= tolerance:
            self.passed += 1
            self.tests.append((test_name, "PASS", f"✓ {actual} ≈ {expected} (diff: {diff})"))
            return True
        else:
            self.failed += 1
            self.tests.append((test_name, "FAIL", f"✗ {actual} != {expected} (diff: {diff})"))
            return False
    
    def test_inland_letter_no_gst(self):
        """Test Inland Letter (₹2.50) - No GST"""
        print("\n1. Testing Inland Letter (₹2.50 - No GST)")
        print("-" * 60)
        
        calc = GSTCalculator.calculate_article_gst(rate=2.50, count=100)
        
        self.assert_equal(calc['article_type'], 'INLAND LETTER', "Article type")
        self.assert_equal(calc['gst_applicable'], False, "GST applicable")
        self.assert_equal(calc['net_value'], 2.50, "Net value")
        self.assert_equal(calc['net_postage'], 250.00, "Net postage")
        self.assert_equal(calc['total_gst'], 0.00, "Total GST")
        self.assert_equal(calc['total_value'], 250.00, "Total value")
    
    def test_ordinary_post_gst_included(self):
        """Test Ordinary Post (₹6.00) - GST Included"""
        print("\n2. Testing Ordinary Post (₹6.00 - GST Included)")
        print("-" * 60)
        
        calc = GSTCalculator.calculate_article_gst(rate=6.00, count=50)
        
        self.assert_equal(calc['article_type'], 'ORDINARY POST', "Article type")
        self.assert_equal(calc['gst_applicable'], True, "GST applicable")
        
        # Reverse calculation: 6.00 / 1.18 = 5.08474576...
        # Net value should be 5.08 (rounded)
        self.assert_almost_equal(calc['net_value'], 5.08, 0.01, "Net value")
        
        # Total should match rate × count
        self.assert_equal(calc['total_value'], 300.00, "Total value matches rate × count")
    
    def test_speed_post_50g(self):
        """Test Speed Post 50g (₹22.42) - GST Included"""
        print("\n3. Testing Speed Post 50g (₹22.42 - GST Included)")
        print("-" * 60)
        
        calc = GSTCalculator.calculate_article_gst(rate=22.42, count=25)
        
        self.assert_equal(calc['article_type'], 'SPEED POST (50g)', "Article type")
        self.assert_equal(calc['gst_applicable'], True, "GST applicable")
        
        # 22.42 / 1.18 = 19.00
        self.assert_equal(calc['net_value'], 19.00, "Net value")
        self.assert_equal(calc['net_postage'], 475.00, "Net postage (19.00 × 25)")
        
        # CGST: 475.00 × 9% = 42.75
        self.assert_equal(calc['cgst'], 42.75, "CGST")
        self.assert_equal(calc['sgst'], 42.75, "SGST")
        
        # Total: 22.42 × 25 = 560.50
        self.assert_equal(calc['total_value'], 560.50, "Total value")
    
    def test_speed_post_200g(self):
        """Test Speed Post 200g (₹34.22) - GST Included"""
        print("\n4. Testing Speed Post 200g (₹34.22 - GST Included)")
        print("-" * 60)
        
        calc = GSTCalculator.calculate_article_gst(rate=34.22, count=20)
        
        self.assert_equal(calc['article_type'], 'SPEED POST (200g)', "Article type")
        self.assert_equal(calc['total_value'], 684.40, "Total value (34.22 × 20)")
    
    def test_speed_post_500g(self):
        """Test Speed Post 500g (₹55.46) - GST Included"""
        print("\n5. Testing Speed Post 500g (₹55.46 - GST Included)")
        print("-" * 60)
        
        calc = GSTCalculator.calculate_article_gst(rate=55.46, count=15)
        
        self.assert_equal(calc['article_type'], 'SPEED POST (500g)', "Article type")
        self.assert_equal(calc['total_value'], 831.90, "Total value (55.46 × 15)")
    
    def test_speed_post_1kg(self):
        """Test Speed Post 1kg (₹67.26) - GST Included"""
        print("\n6. Testing Speed Post 1kg (₹67.26 - GST Included)")
        print("-" * 60)
        
        calc = GSTCalculator.calculate_article_gst(rate=67.26, count=10)
        
        self.assert_equal(calc['article_type'], 'SPEED POST (1kg)', "Article type")
        self.assert_equal(calc['total_value'], 672.60, "Total value (67.26 × 10)")
    
    def test_mixed_articles_aggregation(self):
        """Test aggregation of mixed article types"""
        print("\n7. Testing Mixed Articles Aggregation")
        print("-" * 60)
        
        # Create multiple articles
        articles = [
            GSTCalculator.create_article_from_input(2.50, 100, 20),
            GSTCalculator.create_article_from_input(6.00, 50, 50),
            GSTCalculator.create_article_from_input(22.42, 25, 50),
        ]
        
        totals = GSTCalculator.calculate_docket_totals(articles)
        
        # Verify aggregation
        self.assert_equal(totals['total_articles'], 3, "Number of article types")
        self.assert_equal(totals['total_article_count'], 175, "Total article count")
        
        # Total postage = 250 + 254 + 475 = 979
        self.assert_almost_equal(totals['total_postage'], 979.00, 1.00, "Total postage")
        
        # Total GST should be sum of individual GSTs
        expected_gst = 0 + 46.00 + 85.50  # Approx
        self.assert_almost_equal(totals['total_gst'], expected_gst, 2.00, "Total GST")
    
    def test_rate_breakdown_summary(self):
        """Test rate-wise breakdown summary"""
        print("\n8. Testing Rate-wise Breakdown")
        print("-" * 60)
        
        articles = [
            GSTCalculator.create_article_from_input(22.42, 25, 50),
            GSTCalculator.create_article_from_input(22.42, 30, 50),
            GSTCalculator.create_article_from_input(6.00, 50, 20),
        ]
        
        breakdown = GSTCalculator.get_rate_breakdown_summary(articles)
        
        # Should have 2 different rates
        self.assert_equal(len(breakdown), 2, "Number of different rates")
        
        # Find 22.42 rate
        rate_22_42 = next((r for r in breakdown if r['rate'] == 22.42), None)
        self.assert_equal(rate_22_42 is not None, True, "Rate 22.42 found")
        self.assert_equal(rate_22_42['count'], 2, "Two lines of 22.42")
        self.assert_equal(rate_22_42['total_articles'], 55, "Total articles for 22.42")
    
    def test_franking_validation_exact_match(self):
        """Test franking amount validation - exact match"""
        print("\n9. Testing Franking Validation - Exact Match")
        print("-" * 60)
        
        articles = [
            GSTCalculator.create_article_from_input(22.42, 10, 50)
        ]
        
        # Total should be 224.20
        credit_before = 10000.00
        credit_after = 9775.80  # Exact match
        
        is_valid, msg, diff = GSTCalculator.validate_franking_amount(
            credit_before, credit_after, articles
        )
        
        self.assert_equal(is_valid, True, "Validation passes for exact match")
        self.assert_almost_equal(diff, 0.00, 0.01, "Zero difference")
    
    def test_franking_validation_small_difference(self):
        """Test franking amount validation - small acceptable difference"""
        print("\n10. Testing Franking Validation - Small Difference")
        print("-" * 60)
        
        articles = [
            GSTCalculator.create_article_from_input(22.42, 10, 50)
        ]
        
        # Total should be 224.20
        credit_before = 10000.00
        credit_after = 9775.83  # 3 paisa difference
        
        is_valid, msg, diff = GSTCalculator.validate_franking_amount(
            credit_before, credit_after, articles
        )
        
        self.assert_equal(is_valid, True, "Validation passes for small difference")
        self.assert_almost_equal(diff, 0.03, 0.01, "3 paisa difference")
    
    def test_franking_validation_large_mismatch(self):
        """Test franking amount validation - large mismatch"""
        print("\n11. Testing Franking Validation - Large Mismatch")
        print("-" * 60)
        
        articles = [
            GSTCalculator.create_article_from_input(22.42, 10, 50)
        ]
        
        # Total should be 224.20
        credit_before = 10000.00
        credit_after = 9700.00  # 75.80 difference - too large!
        
        is_valid, msg, diff = GSTCalculator.validate_franking_amount(
            credit_before, credit_after, articles
        )
        
        self.assert_equal(is_valid, False, "Validation fails for large mismatch")
        self.assert_almost_equal(diff, 75.80, 0.01, "Large difference detected")
    
    def test_decimal_precision(self):
        """Test decimal precision in calculations"""
        print("\n12. Testing Decimal Precision")
        print("-" * 60)
        
        # This should not have floating point errors
        calc = GSTCalculator.calculate_article_gst(rate=22.42, count=33)
        
        # 22.42 × 33 = 739.86 (exact)
        self.assert_equal(calc['total_value'], 739.86, "Precise calculation")
        
        # Verify no floating point errors
        expected = 22.42 * 33
        self.assert_equal(calc['total_value'], expected, "Matches float multiplication")
    
    def test_gst_round_off_tracking(self):
        """Test GST round-off tracking"""
        print("\n13. Testing GST Round-off Tracking")
        print("-" * 60)
        
        calc = GSTCalculator.calculate_article_gst(rate=6.00, count=50)
        
        # Round-off should be tracked separately
        self.assert_equal(
            hasattr(calc, 'gst_round_off') or 'gst_round_off' in calc,
            True,
            "GST round-off field exists"
        )
        
        # Total GST should equal CGST + SGST + round-off
        calculated_total = calc['cgst'] + calc['sgst'] + calc['gst_round_off']
        self.assert_almost_equal(
            calculated_total,
            calc['total_gst'],
            0.01,
            "GST components sum correctly"
        )
    
    def run_all_tests(self):
        """Run all test cases"""
        print("=" * 80)
        print("GST CALCULATION TEST SUITE")
        print("=" * 80)
        
        # Run all test methods
        self.test_inland_letter_no_gst()
        self.test_ordinary_post_gst_included()
        self.test_speed_post_50g()
        self.test_speed_post_200g()
        self.test_speed_post_500g()
        self.test_speed_post_1kg()
        self.test_mixed_articles_aggregation()
        self.test_rate_breakdown_summary()
        self.test_franking_validation_exact_match()
        self.test_franking_validation_small_difference()
        self.test_franking_validation_large_mismatch()
        self.test_decimal_precision()
        self.test_gst_round_off_tracking()
        
        # Print summary
        print("\n" + "=" * 80)
        print("TEST RESULTS SUMMARY")
        print("=" * 80)
        
        for test_name, status, message in self.tests:
            symbol = "✓" if status == "PASS" else "✗"
            color = "\033[92m" if status == "PASS" else "\033[91m"
            reset = "\033[0m"
            print(f"{color}{symbol} {test_name}: {message}{reset}")
        
        print("\n" + "=" * 80)
        total = self.passed + self.failed
        pass_rate = (self.passed / total * 100) if total > 0 else 0
        
        print(f"Total Tests: {total}")
        print(f"Passed: {self.passed} ({pass_rate:.1f}%)")
        print(f"Failed: {self.failed}")
        
        if self.failed == 0:
            print("\n🎉 ALL TESTS PASSED! 🎉")
        else:
            print(f"\n⚠️  {self.failed} TEST(S) FAILED")
        
        print("=" * 80)
        
        return self.failed == 0


def main():
    """Run test suite"""
    test_suite = TestGSTCalculations()
    success = test_suite.run_all_tests()
    
    # Exit with proper code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
