"""
Database Initialization and Migration Tool
Handles database setup, migrations, and version management
"""

import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import Database


class DatabaseMigration:
    """Database migration and initialization manager"""
    
    def __init__(self, db_path="database/franking.db"):
        """
        Initialize migration manager
        
        Args:
            db_path: Path to database file
        """
        self.db_path = db_path
        self.db = None
    
    def initialize_database(self):
        """Initialize a fresh database with schema"""
        print("Initializing database...")
        
        # Check if database already exists
        if os.path.exists(self.db_path):
            print(f"⚠️  Database already exists at: {self.db_path}")
            confirm = input("Do you want to reinitialize (THIS WILL DELETE ALL DATA)? (yes/no): ")
            if confirm.lower() != 'yes':
                print("✓ Initialization cancelled")
                return False
            
            # Backup existing database
            backup_path = f"{self.db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            os.rename(self.db_path, backup_path)
            print(f"✓ Existing database backed up to: {backup_path}")
        
        # Create new database
        self.db = Database(self.db_path)
        print("✓ Database schema created")
        
        # Initialize version tracking
        self._initialize_version_tracking()
        
        print("✓ Database initialized successfully")
        return True
    
    def _initialize_version_tracking(self):
        """Create version tracking table"""
        try:
            self.db.execute_update('''
                CREATE TABLE IF NOT EXISTS schema_version (
                    version_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version_number INTEGER NOT NULL,
                    description TEXT,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Insert initial version
            self.db.insert(
                "INSERT INTO schema_version (version_number, description) VALUES (?, ?)",
                (1, "Initial schema creation")
            )
            
            print("✓ Version tracking initialized (v1)")
        except Exception as e:
            print(f"✗ Version tracking initialization failed: {e}")
    
    def get_current_version(self):
        """Get current database schema version"""
        if not os.path.exists(self.db_path):
            return 0
        
        if self.db is None:
            self.db = Database(self.db_path)
        
        try:
            result = self.db.execute_query(
                "SELECT MAX(version_number) as version FROM schema_version"
            )
            return result[0]['version'] if result and result[0]['version'] else 0
        except:
            return 0
    
    def check_database_integrity(self):
        """Check database integrity"""
        print("\nChecking database integrity...")
        
        if self.db is None:
            self.db = Database(self.db_path)
        
        checks_passed = 0
        checks_failed = 0
        
        # Check 1: All required tables exist
        print("\n1. Checking required tables...")
        required_tables = [
            'customers', 'franking_machines', 'dockets',
            'docket_articles', 'daily_summary'
        ]
        
        tables = self.db.execute_query(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        table_names = [t['name'] for t in tables]
        
        for table in required_tables:
            if table in table_names:
                print(f"  ✓ {table}")
                checks_passed += 1
            else:
                print(f"  ✗ {table} - MISSING")
                checks_failed += 1
        
        # Check 2: Verify foreign key constraints
        print("\n2. Checking foreign key constraints...")
        try:
            # Enable foreign keys (they should be enabled)
            self.db.execute_update("PRAGMA foreign_keys = ON")
            
            # Check if enabled
            result = self.db.execute_query("PRAGMA foreign_keys")
            if result[0][0] == 1:
                print("  ✓ Foreign keys enabled")
                checks_passed += 1
            else:
                print("  ✗ Foreign keys disabled")
                checks_failed += 1
        except Exception as e:
            print(f"  ✗ Foreign key check failed: {e}")
            checks_failed += 1
        
        # Check 3: Verify indexes
        print("\n3. Checking indexes...")
        expected_indexes = [
            'idx_dockets_date',
            'idx_dockets_customer',
            'idx_dockets_machine',
            'idx_articles_docket'
        ]
        
        indexes = self.db.execute_query(
            "SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'"
        )
        index_names = [idx['name'] for idx in indexes]
        
        for idx in expected_indexes:
            if idx in index_names:
                print(f"  ✓ {idx}")
                checks_passed += 1
            else:
                print(f"  ⚠️  {idx} - Missing (performance may be affected)")
        
        # Summary
        print("\n" + "=" * 60)
        print("INTEGRITY CHECK SUMMARY")
        print("=" * 60)
        print(f"Checks Passed: {checks_passed}")
        print(f"Checks Failed: {checks_failed}")
        
        if checks_failed == 0:
            print("\n✓ Database integrity verified")
            return True
        else:
            print(f"\n⚠️  {checks_failed} integrity issue(s) found")
            return False
    
    def get_database_statistics(self):
        """Get database statistics"""
        print("\nDatabase Statistics:")
        print("=" * 60)
        
        if self.db is None:
            self.db = Database(self.db_path)
        
        # Table counts
        tables = {
            'Customers': 'customers',
            'Machines': 'franking_machines',
            'Dockets': 'dockets',
            'Articles': 'docket_articles'
        }
        
        for name, table in tables.items():
            try:
                result = self.db.execute_query(f"SELECT COUNT(*) as count FROM {table}")
                count = result[0]['count']
                print(f"{name:20s}: {count:,}")
            except Exception as e:
                print(f"{name:20s}: Error - {e}")
        
        # Date range
        try:
            result = self.db.execute_query(
                "SELECT MIN(docket_date) as min_date, MAX(docket_date) as max_date FROM dockets"
            )
            if result and result[0]['min_date']:
                print(f"\nDate Range:")
                print(f"  First Docket: {result[0]['min_date']}")
                print(f"  Last Docket: {result[0]['max_date']}")
        except:
            pass
        
        # Database file size
        if os.path.exists(self.db_path):
            size_bytes = os.path.getsize(self.db_path)
            size_mb = size_bytes / (1024 * 1024)
            print(f"\nDatabase Size: {size_mb:.2f} MB")
        
        print("=" * 60)
    
    def vacuum_database(self):
        """Optimize database by vacuuming"""
        print("\nVacuuming database (this may take a moment)...")
        
        if self.db is None:
            self.db = Database(self.db_path)
        
        try:
            self.db.execute_update("VACUUM")
            print("✓ Database vacuumed successfully")
            
            # Show new size
            if os.path.exists(self.db_path):
                size_bytes = os.path.getsize(self.db_path)
                size_mb = size_bytes / (1024 * 1024)
                print(f"✓ New database size: {size_mb:.2f} MB")
        except Exception as e:
            print(f"✗ Vacuum failed: {e}")
    
    def close(self):
        """Close database connection"""
        if self.db:
            self.db.close()


def main():
    """Main migration tool"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Database Migration Tool')
    parser.add_argument(
        'action',
        choices=['init', 'check', 'stats', 'vacuum', 'version'],
        help='Action to perform'
    )
    parser.add_argument(
        '--db-path',
        default='database/franking.db',
        help='Database file path'
    )
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("DATABASE MIGRATION TOOL")
    print("=" * 80)
    
    migrator = DatabaseMigration(args.db_path)
    
    try:
        if args.action == 'init':
            migrator.initialize_database()
        
        elif args.action == 'check':
            migrator.check_database_integrity()
        
        elif args.action == 'stats':
            migrator.get_database_statistics()
        
        elif args.action == 'vacuum':
            migrator.vacuum_database()
        
        elif args.action == 'version':
            version = migrator.get_current_version()
            print(f"\nCurrent Schema Version: {version}")
            if version == 0:
                print("⚠️  Database not initialized or version tracking missing")
            else:
                print(f"✓ Database is at version {version}")
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        migrator.close()
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
