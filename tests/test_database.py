"""
Database Validation Tests
Tests for database schema, relationships, and data integrity
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import Database
from config.gst_rules import GSTRules
from models.customer import Customer, CustomerRepository
from models.machine import FrankingMachine, FrankingMachineRepository
from services.docket_service import DocketService
from datetime import date


class TestDatabase:
    """Database validation tests"""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        # Use in-memory database for testing
        self.db = Database(":memory:")
        GSTRules.set_db(self.db)  # wire rates to DB
        
    def test_database_creation(self):
        """Test database and tables are created"""
        print("\n1. Testing Database Creation")
        print("-" * 60)
        
        try:
            # Check if tables exist
            tables = self.db.execute_query(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
            table_names = [t['name'] for t in tables]
            
            required_tables = [
                'customers', 'franking_machines', 'dockets',
                'docket_articles', 'daily_summary', 'postal_rates'
            ]
            
            for table in required_tables:
                if table in table_names:
                    print(f"  ✓ Table '{table}' exists")
                    self.passed += 1
                else:
                    print(f"  ✗ Table '{table}' missing")
                    self.failed += 1
        except Exception as e:
            print(f"  ✗ Error: {e}")
            self.failed += 1
    
    def test_customer_crud(self):
        """Test customer CRUD operations"""
        print("\n2. Testing Customer CRUD")
        print("-" * 60)
        
        repo = CustomerRepository(self.db)
        
        # Create
        customer = Customer(
            customer_name="Test Customer",
            customer_address="123 Test Street",
            phone_number="9876543210"
        )
        
        try:
            customer_id = repo.create(customer)
            print(f"  ✓ Created customer ID: {customer_id}")
            self.passed += 1
        except Exception as e:
            print(f"  ✗ Create failed: {e}")
            self.failed += 1
            return
        
        # Read
        try:
            retrieved = repo.get_by_id(customer_id)
            if retrieved and retrieved.customer_name == "Test Customer":
                print(f"  ✓ Retrieved customer: {retrieved.customer_name}")
                self.passed += 1
            else:
                print(f"  ✗ Retrieved customer mismatch")
                self.failed += 1
        except Exception as e:
            print(f"  ✗ Read failed: {e}")
            self.failed += 1
        
        # Update
        try:
            retrieved.customer_name = "Updated Customer"
            repo.update(retrieved)
            updated = repo.get_by_id(customer_id)
            if updated.customer_name == "Updated Customer":
                print(f"  ✓ Updated customer name")
                self.passed += 1
            else:
                print(f"  ✗ Update failed")
                self.failed += 1
        except Exception as e:
            print(f"  ✗ Update failed: {e}")
            self.failed += 1
        
        # Delete (soft)
        try:
            repo.delete(customer_id, soft=True)
            all_active = repo.get_all(active_only=True)
            if customer_id not in [c.customer_id for c in all_active]:
                print(f"  ✓ Soft deleted customer")
                self.passed += 1
            else:
                print(f"  ✗ Soft delete failed")
                self.failed += 1
        except Exception as e:
            print(f"  ✗ Delete failed: {e}")
            self.failed += 1
    
    def test_machine_crud(self):
        """Test machine CRUD operations"""
        print("\n3. Testing Machine CRUD")
        print("-" * 60)
        
        repo = FrankingMachineRepository(self.db)
        
        # Create
        machine = FrankingMachine(
            machine_code="TEST001",
            machine_name="Test Machine",
            licensee_name="Test Licensee",
            license_id="LIC-TEST-001"
        )
        
        try:
            machine_id = repo.create(machine)
            print(f"  ✓ Created machine ID: {machine_id}")
            self.passed += 1
        except Exception as e:
            print(f"  ✗ Create failed: {e}")
            self.failed += 1
            return
        
        # Test unique constraint
        try:
            duplicate = FrankingMachine(
                machine_code="TEST001",
                machine_name="Duplicate",
                licensee_name="Test",
                license_id="LIC-DUP-001"
            )
            repo.create(duplicate)
            print(f"  ✗ Unique constraint not enforced")
            self.failed += 1
        except Exception:
            print(f"  ✓ Unique constraint enforced on machine_code")
            self.passed += 1
    
    def test_docket_creation_with_transaction(self):
        """Test docket creation with transaction rollback"""
        print("\n4. Testing Docket Transaction")
        print("-" * 60)
        
        # First create required data
        cust_repo = CustomerRepository(self.db)
        mach_repo = FrankingMachineRepository(self.db)
        
        customer = Customer(
            customer_name="Trans Test Customer",
            customer_address="Test Address"
        )
        customer_id = cust_repo.create(customer)
        
        machine = FrankingMachine(
            machine_code="TRANS001",
            machine_name="Trans Test",
            licensee_name="Test",
            license_id="LIC-TRANS-001"
        )
        machine_id = mach_repo.create(machine)
        
        # Test successful transaction
        try:
            service = DocketService(self.db)
            success, msg, docket = service.create_docket(
                customer_id=customer_id,
                machine_id=machine_id,
                credit_before=1000.00,
                credit_after=775.80,
                article_data=[
                    {'rate': 22.42, 'count': 10, 'weight': 50}
                ]
            )
            
            if success:
                print(f"  ✓ Docket created: {docket.docket_number}")
                self.passed += 1
            else:
                print(f"  ✗ Docket creation failed: {msg}")
                self.failed += 1
        except Exception as e:
            print(f"  ✗ Transaction failed: {e}")
            self.failed += 1
    
    def test_foreign_key_constraints(self):
        """Test foreign key relationships"""
        print("\n5. Testing Foreign Key Constraints")
        print("-" * 60)
        
        # This test verifies cascade delete
        try:
            # Create customer and docket
            cust_repo = CustomerRepository(self.db)
            customer = Customer(
                customer_name="FK Test",
                customer_address="Test"
            )
            customer_id = cust_repo.create(customer)
            
            mach_repo = FrankingMachineRepository(self.db)
            machine = FrankingMachine(
                machine_code="FK001",
                machine_name="FK Test",
                licensee_name="Test",
                license_id="LIC-FK-001"
            )
            machine_id = mach_repo.create(machine)
            
            service = DocketService(self.db)
            success, msg, docket = service.create_docket(
                customer_id=customer_id,
                machine_id=machine_id,
                credit_before=1000.00,
                credit_after=775.80,
                article_data=[
                    {'rate': 22.42, 'count': 10, 'weight': 50}
                ]
            )
            
            if success:
                print(f"  ✓ Created test docket with articles")
                self.passed += 1
                
                # Now delete the docket and verify articles are deleted
                from models.article import ArticleRepository
                article_repo = ArticleRepository(self.db)
                
                articles_before = article_repo.get_by_docket(docket.docket_id)
                print(f"  ✓ Articles before delete: {len(articles_before)}")
                
                service.docket_repo.delete(docket.docket_id)
                
                articles_after = article_repo.get_by_docket(docket.docket_id)
                if len(articles_after) == 0:
                    print(f"  ✓ Cascade delete working (articles deleted)")
                    self.passed += 1
                else:
                    print(f"  ✗ Cascade delete failed")
                    self.failed += 1
        except Exception as e:
            print(f"  ✗ Foreign key test failed: {e}")
            self.failed += 1
    
    def test_daily_summary_update(self):
        """Test daily summary aggregation"""
        print("\n6. Testing Daily Summary")
        print("-" * 60)
        
        try:
            # Create multiple dockets for today
            cust_repo = CustomerRepository(self.db)
            customer = Customer(
                customer_name="Summary Test",
                customer_address="Test"
            )
            customer_id = cust_repo.create(customer)
            
            mach_repo = FrankingMachineRepository(self.db)
            machine = FrankingMachine(
                machine_code="SUM001",
                machine_name="Summary Test",
                licensee_name="Test",
                license_id="LIC-SUM-001"
            )
            machine_id = mach_repo.create(machine)
            
            service = DocketService(self.db)
            
            # Create 3 dockets
            for i in range(3):
                service.create_docket(
                    customer_id=customer_id,
                    machine_id=machine_id,
                    credit_before=1000.00,
                    credit_after=775.80,
                    article_data=[
                        {'rate': 22.42, 'count': 10, 'weight': 50}
                    ]
                )
            
            # Check daily summary
            summary = service.get_daily_summary(date.today())
            
            if summary['total_dockets'] >= 3:
                print(f"  ✓ Daily summary shows {summary['total_dockets']} dockets")
                self.passed += 1
            else:
                print(f"  ✗ Daily summary incorrect: {summary['total_dockets']}")
                self.failed += 1
                
            if summary['grand_total'] > 0:
                print(f"  ✓ Grand total calculated: ₹{summary['grand_total']:.2f}")
                self.passed += 1
            else:
                print(f"  ✗ Grand total not calculated")
                self.failed += 1
                
        except Exception as e:
            print(f"  ✗ Daily summary test failed: {e}")
            self.failed += 1
    
    def test_docket_number_generation(self):
        """Test unique docket number generation"""
        print("\n7. Testing Docket Number Generation")
        print("-" * 60)
        
        try:
            # Get next docket number
            docket_num = self.db.get_next_docket_number(
                machine_id=1,
                date="2026-02-10"
            )
            
            print(f"  ✓ Generated docket number: {docket_num}")
            self.passed += 1
            
            # Verify format
            if "-" in docket_num and docket_num.endswith("001"):
                print(f"  ✓ Docket number format correct")
                self.passed += 1
            else:
                print(f"  ✗ Docket number format incorrect")
                self.failed += 1
                
        except Exception as e:
            print(f"  ✗ Docket number generation failed: {e}")
            self.failed += 1
    
    def run_all_tests(self):
        """Run all database tests"""
        print("=" * 80)
        print("DATABASE VALIDATION TEST SUITE")
        print("=" * 80)
        
        self.test_database_creation()
        self.test_customer_crud()
        self.test_machine_crud()
        self.test_docket_creation_with_transaction()
        self.test_foreign_key_constraints()
        self.test_daily_summary_update()
        self.test_docket_number_generation()
        
        # Print summary
        print("\n" + "=" * 80)
        print("TEST RESULTS SUMMARY")
        print("=" * 80)
        
        total = self.passed + self.failed
        pass_rate = (self.passed / total * 100) if total > 0 else 0
        
        print(f"Total Tests: {total}")
        print(f"Passed: {self.passed} ({pass_rate:.1f}%)")
        print(f"Failed: {self.failed}")
        
        if self.failed == 0:
            print("\n🎉 ALL DATABASE TESTS PASSED! 🎉")
        else:
            print(f"\n⚠️  {self.failed} TEST(S) FAILED")
        
        print("=" * 80)
        
        # Cleanup
        self.db.close()
        
        return self.failed == 0


def main():
    """Run database test suite"""
    test_suite = TestDatabase()
    success = test_suite.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
