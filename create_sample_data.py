"""
Sample Data Generator
Creates sample customers, machines, and dockets for testing
"""

import sys
import os
from datetime import date, timedelta
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.database import Database
from models.customer import Customer, CustomerRepository
from models.machine import FrankingMachine, FrankingMachineRepository
from services.docket_service import DocketService
from config.gst_rules import GSTRules


def create_sample_customers(db):
    """Create sample customers"""
    print("\nCreating sample customers...")
    customer_repo = CustomerRepository(db)
    
    customers_data = [
        {
            'customer_name': 'ABC Enterprises Pvt Ltd',
            'customer_address': '123 MG Road, Mumbai, Maharashtra - 400001',
            'contact_person': 'Rajesh Kumar',
            'phone_number': '9876543210',
            'email': 'rajesh@abcenterprises.com',
            'gst_number': '27AAAAA0000A1Z5'
        },
        {
            'customer_name': 'XYZ Solutions India',
            'customer_address': '456 Brigade Road, Bangalore, Karnataka - 560001',
            'contact_person': 'Priya Sharma',
            'phone_number': '8765432109',
            'email': 'priya@xyzsolutions.in',
            'gst_number': '29BBBBB1111B2Z6'
        },
        {
            'customer_name': 'Global Tech Services',
            'customer_address': '789 Park Street, Kolkata, West Bengal - 700016',
            'contact_person': 'Amit Das',
            'phone_number': '7654321098',
            'email': 'amit@globaltech.com',
            'gst_number': '19CCCCC2222C3Z7'
        },
        {
            'customer_name': 'Prime Marketing Solutions',
            'customer_address': '321 Anna Salai, Chennai, Tamil Nadu - 600002',
            'contact_person': 'Lakshmi Iyer',
            'phone_number': '6543210987',
            'email': 'lakshmi@primemkt.in',
            'gst_number': '33DDDDD3333D4Z8'
        },
        {
            'customer_name': 'Digital Innovations Hub',
            'customer_address': '654 Connaught Place, New Delhi - 110001',
            'contact_person': 'Vikram Singh',
            'phone_number': '5432109876',
            'email': 'vikram@digihub.co.in',
            'gst_number': '07EEEEE4444E5Z9'
        }
    ]
    
    created_customers = []
    for data in customers_data:
        customer = Customer(**data)
        customer_id = customer_repo.create(customer)
        created_customers.append(customer_id)
        print(f"  ✓ Created: {data['customer_name']}")
    
    return created_customers


def create_sample_machines(db):
    """Create sample franking machines"""
    print("\nCreating sample franking machines...")
    machine_repo = FrankingMachineRepository(db)
    
    machines_data = [
        {
            'machine_code': 'FM001',
            'machine_name': 'Franking Machine Alpha',
            'location': 'Mumbai Branch',
            'licensee_name': 'ABC Postal Services',
            'license_id': 'LIC-MH-2024-001',
            'window_ticket_count': 10,
            'credit_meter_before': 50000.00,
            'credit_meter_after': 49000.00,
            'credit_before_franking': 50000.00,
            'credit_after_franking': 49000.00,
        },
        {
            'machine_code': 'FM002',
            'machine_name': 'Franking Machine Beta',
            'location': 'Bangalore Branch',
            'licensee_name': 'XYZ Mailing Solutions',
            'license_id': 'LIC-KA-2024-002',
            'window_ticket_count': 8,
            'credit_meter_before': 75000.00,
            'credit_meter_after': 73500.00,
            'credit_before_franking': 75000.00,
            'credit_after_franking': 73500.00,
        },
        {
            'machine_code': 'FM003',
            'machine_name': 'Franking Machine Gamma',
            'location': 'Delhi Branch',
            'licensee_name': 'Prime Mail Services',
            'license_id': 'LIC-DL-2024-003',
            'window_ticket_count': 12,
            'credit_meter_before': 100000.00,
            'credit_meter_after': 98000.00,
            'credit_before_franking': 100000.00,
            'credit_after_franking': 98000.00,
        }
    ]
    
    created_machines = []
    for data in machines_data:
        machine = FrankingMachine(**data)
        machine_id = machine_repo.create(machine)
        created_machines.append(machine_id)
        print(f"  ✓ Created: {data['machine_code']} - {data['machine_name']}")
    
    return created_machines


def create_sample_dockets(db, customer_ids, machine_ids):
    """Create sample dockets"""
    print("\nCreating sample dockets...")
    docket_service = DocketService(db)
    
    # Get available rates
    available_rates = GSTRules.get_available_rates()
    rates = [rate for rate, _ in available_rates]
    
    # Create dockets for the past 5 days
    today = date.today()
    dockets_created = 0
    
    for days_ago in range(5):
        docket_date = today - timedelta(days=days_ago)
        num_dockets = random.randint(2, 5)  # 2-5 dockets per day
        
        for _ in range(num_dockets):
            customer_id = random.choice(customer_ids)
            machine_id = random.choice(machine_ids)
            
            # Random credit values
            credit_before = random.uniform(5000, 50000)
            
            # Create 1-4 article types per docket
            article_data = []
            total_expected = 0
            
            num_articles = random.randint(1, 4)
            for _ in range(num_articles):
                rate = random.choice(rates)
                count = random.randint(10, 100)
                weight = random.randint(20, 500)
                
                article_data.append({
                    'rate': rate,
                    'count': count,
                    'weight': weight
                })
                
                # Calculate expected total for this article
                from services.gst_calculator import GSTCalculator
                calc = GSTCalculator.calculate_article_gst(rate, count, weight)
                total_expected += calc['total_value']
            
            credit_after = credit_before - total_expected
            
            # Create docket
            success, message, docket = docket_service.create_docket(
                customer_id=customer_id,
                machine_id=machine_id,
                credit_before=credit_before,
                credit_after=credit_after,
                article_data=article_data,
                docket_date=docket_date
            )
            
            if success:
                dockets_created += 1
                print(f"  ✓ Created: {docket.docket_number} (Date: {docket_date}, Total: ₹{docket.grand_total:.2f})")
            else:
                print(f"  ✗ Failed: {message}")
    
    print(f"\nTotal dockets created: {dockets_created}")


def main():
    """Main function to generate sample data"""
    print("=" * 60)
    print("Sample Data Generator")
    print("India Post Franking Docket Management System")
    print("=" * 60)
    
    # Initialize database
    db = Database()
    GSTRules.set_db(db)
    
    try:
        # Create sample data
        customer_ids = create_sample_customers(db)
        machine_ids = create_sample_machines(db)
        create_sample_dockets(db, customer_ids, machine_ids)
        
        print("\n" + "=" * 60)
        print("✓ Sample data creation completed successfully!")
        print("=" * 60)
        print("\nYou can now run the application using: python main.py")
        
    except Exception as e:
        print(f"\n✗ Error creating sample data: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()


if __name__ == "__main__":
    main()
