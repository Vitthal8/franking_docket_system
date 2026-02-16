"""
Data Export Utility
Export dockets and reports to CSV and Excel formats
"""

import sys
import os
import csv
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import Database
from services.docket_service import DocketService


class DataExporter:
    """Data export manager for various formats"""
    
    def __init__(self, output_dir="exports"):
        """
        Initialize exporter
        
        Args:
            output_dir: Directory to save exported files
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        self.db = Database()
        self.docket_service = DocketService(self.db)
    
    def export_dockets_to_csv(self, start_date=None, end_date=None, filename=None):
        """
        Export dockets to CSV file
        
        Args:
            start_date: Start date (default: 30 days ago)
            end_date: End date (default: today)
            filename: Custom filename (default: auto-generated)
            
        Returns:
            Path to exported file
        """
        # Set default dates
        if end_date is None:
            end_date = date.today()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        # Get dockets
        dockets = self.docket_service.docket_repo.get_date_range(start_date, end_date)
        
        # Load details for each docket
        for docket in dockets:
            docket.customer = self.docket_service.customer_repo.get_by_id(docket.customer_id)
            docket.machine = self.docket_service.machine_repo.get_by_id(docket.machine_id)
            docket.articles = self.docket_service.article_repo.get_by_docket(docket.docket_id)
        
        # Generate filename
        if filename is None:
            filename = f"dockets_{start_date.strftime('%Y%m%d')}_to_{end_date.strftime('%Y%m%d')}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Write CSV
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Headers
            writer.writerow([
                'Docket Number', 'Date', 'Customer Name', 'Customer Address',
                'Machine Code', 'Machine Name', 'Credit Before', 'Credit After',
                'Franking Amount', 'Total Articles', 'Total Postage',
                'Total GST', 'GST Round-off', 'Grand Total'
            ])
            
            # Data rows
            for docket in dockets:
                writer.writerow([
                    docket.docket_number,
                    docket.docket_date.strftime('%Y-%m-%d'),
                    docket.customer.customer_name if docket.customer else '',
                    docket.customer.customer_address if docket.customer else '',
                    docket.machine.machine_code if docket.machine else '',
                    docket.machine.machine_name if docket.machine else '',
                    f"{docket.credit_before:.2f}",
                    f"{docket.credit_after:.2f}",
                    f"{docket.total_franking_amount:.2f}",
                    docket.total_articles,
                    f"{docket.total_postage:.2f}",
                    f"{docket.total_gst:.2f}",
                    f"{docket.gst_round_off:.2f}",
                    f"{docket.grand_total:.2f}"
                ])
        
        print(f"✓ Exported {len(dockets)} dockets to: {filepath}")
        return filepath
    
    def export_articles_to_csv(self, start_date=None, end_date=None, filename=None):
        """
        Export article details to CSV
        
        Args:
            start_date: Start date
            end_date: End date
            filename: Custom filename
            
        Returns:
            Path to exported file
        """
        # Set default dates
        if end_date is None:
            end_date = date.today()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        # Get dockets
        dockets = self.docket_service.docket_repo.get_date_range(start_date, end_date)
        
        # Generate filename
        if filename is None:
            filename = f"articles_{start_date.strftime('%Y%m%d')}_to_{end_date.strftime('%Y%m%d')}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Write CSV
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Headers
            writer.writerow([
                'Docket Number', 'Date', 'Article Type', 'Rate', 'Count', 'Weight (g)',
                'Net Value', 'Net Postage', 'GST Applicable', 'Taxable Value',
                'CGST', 'SGST', 'GST Round-off', 'Total GST', 'Total Value'
            ])
            
            # Data rows
            total_articles = 0
            for docket in dockets:
                articles = self.docket_service.article_repo.get_by_docket(docket.docket_id)
                
                for article in articles:
                    writer.writerow([
                        docket.docket_number,
                        docket.docket_date.strftime('%Y-%m-%d'),
                        article.article_type,
                        f"{article.article_rate:.2f}",
                        article.article_count,
                        article.weight_grams,
                        f"{article.net_value:.2f}",
                        f"{article.net_postage:.2f}",
                        'Yes' if article.gst_applicable else 'No',
                        f"{article.taxable_value:.2f}",
                        f"{article.cgst:.2f}",
                        f"{article.sgst:.2f}",
                        f"{article.gst_round_off:.2f}",
                        f"{article.total_gst:.2f}",
                        f"{article.total_value:.2f}"
                    ])
                    total_articles += 1
        
        print(f"✓ Exported {total_articles} article line items to: {filepath}")
        return filepath
    
    def export_customer_summary(self, filename=None):
        """
        Export customer-wise summary
        
        Args:
            filename: Custom filename
            
        Returns:
            Path to exported file
        """
        # Get all customers
        customers = self.docket_service.customer_repo.get_all()
        
        # Generate filename
        if filename is None:
            filename = f"customer_summary_{datetime.now().strftime('%Y%m%d')}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Write CSV
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Headers
            writer.writerow([
                'Customer Name', 'Address', 'Phone', 'Email',
                'Total Dockets', 'Total Articles', 'Total Amount'
            ])
            
            # Data rows
            for customer in customers:
                # Get customer's dockets
                dockets = self.docket_service.docket_repo.get_by_customer(customer.customer_id)
                
                total_dockets = len(dockets)
                total_articles = sum(d.total_articles for d in dockets)
                total_amount = sum(d.grand_total for d in dockets)
                
                writer.writerow([
                    customer.customer_name,
                    customer.customer_address,
                    customer.phone_number or '',
                    customer.email or '',
                    total_dockets,
                    total_articles,
                    f"{total_amount:.2f}"
                ])
        
        print(f"✓ Exported customer summary for {len(customers)} customers to: {filepath}")
        return filepath
    
    def export_daily_summary(self, start_date=None, end_date=None, filename=None):
        """
        Export daily summary statistics
        
        Args:
            start_date: Start date
            end_date: End date
            filename: Custom filename
            
        Returns:
            Path to exported file
        """
        # Set default dates
        if end_date is None:
            end_date = date.today()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        # Generate filename
        if filename is None:
            filename = f"daily_summary_{start_date.strftime('%Y%m%d')}_to_{end_date.strftime('%Y%m%d')}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Write CSV
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Headers
            writer.writerow([
                'Date', 'Total Dockets', 'Total Articles',
                'Total Postage', 'Total GST', 'Grand Total'
            ])
            
            # Iterate through date range
            current_date = start_date
            while current_date <= end_date:
                summary = self.docket_service.get_daily_summary(current_date)
                
                writer.writerow([
                    current_date.strftime('%Y-%m-%d'),
                    summary['total_dockets'],
                    summary['total_articles'],
                    f"{summary['total_postage']:.2f}",
                    f"{summary['total_gst']:.2f}",
                    f"{summary['grand_total']:.2f}"
                ])
                
                current_date += timedelta(days=1)
        
        days = (end_date - start_date).days + 1
        print(f"✓ Exported daily summary for {days} days to: {filepath}")
        return filepath
    
    def close(self):
        """Close database connection"""
        self.db.close()


def main():
    """Main export utility"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Data Export Utility')
    parser.add_argument(
        'export_type',
        choices=['dockets', 'articles', 'customers', 'daily'],
        help='Type of data to export'
    )
    parser.add_argument(
        '--start-date',
        help='Start date (YYYY-MM-DD)'
    )
    parser.add_argument(
        '--end-date',
        help='End date (YYYY-MM-DD)'
    )
    parser.add_argument(
        '--output',
        help='Output filename'
    )
    
    args = parser.parse_args()
    
    # Parse dates
    start_date = None
    end_date = None
    
    if args.start_date:
        start_date = datetime.strptime(args.start_date, '%Y-%m-%d').date()
    if args.end_date:
        end_date = datetime.strptime(args.end_date, '%Y-%m-%d').date()
    
    print("=" * 80)
    print("DATA EXPORT UTILITY")
    print("=" * 80)
    
    exporter = DataExporter()
    
    try:
        if args.export_type == 'dockets':
            print(f"\nExporting dockets...")
            if start_date:
                print(f"Date range: {start_date} to {end_date or date.today()}")
            exporter.export_dockets_to_csv(start_date, end_date, args.output)
        
        elif args.export_type == 'articles':
            print(f"\nExporting article details...")
            if start_date:
                print(f"Date range: {start_date} to {end_date or date.today()}")
            exporter.export_articles_to_csv(start_date, end_date, args.output)
        
        elif args.export_type == 'customers':
            print(f"\nExporting customer summary...")
            exporter.export_customer_summary(args.output)
        
        elif args.export_type == 'daily':
            print(f"\nExporting daily summary...")
            if start_date:
                print(f"Date range: {start_date} to {end_date or date.today()}")
            exporter.export_daily_summary(start_date, end_date, args.output)
        
        print("\n✓ Export completed successfully!")
        
    except Exception as e:
        print(f"\n✗ Export failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        exporter.close()
    
    print("=" * 80)


if __name__ == "__main__":
    main()
