"""
Database Backup Utility
Automated backup and restore functionality for the franking database
"""

import sys
import os
import shutil
from datetime import datetime
import zipfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import Database


class DatabaseBackup:
    """Database backup and restore manager"""
    
    def __init__(self, db_path="database/franking.db", backup_dir="backups"):
        """
        Initialize backup manager
        
        Args:
            db_path: Path to database file
            backup_dir: Directory to store backups
        """
        self.db_path = db_path
        self.backup_dir = backup_dir
        
        # Create backup directory if it doesn't exist
        os.makedirs(backup_dir, exist_ok=True)
    
    def create_backup(self, include_metadata=True):
        """
        Create a backup of the database
        
        Args:
            include_metadata: Include backup metadata file
            
        Returns:
            Path to backup file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f"franking_backup_{timestamp}"
        backup_path = os.path.join(self.backup_dir, f"{backup_name}.db")
        
        try:
            # Copy database file
            shutil.copy2(self.db_path, backup_path)
            print(f"✓ Database backed up to: {backup_path}")
            
            if include_metadata:
                # Create metadata file
                metadata = self._create_metadata()
                metadata_path = os.path.join(self.backup_dir, f"{backup_name}.json")
                
                with open(metadata_path, 'w') as f:
                    json.dump(metadata, f, indent=2, default=str)
                
                print(f"✓ Metadata saved to: {metadata_path}")
            
            # Create compressed archive
            zip_path = os.path.join(self.backup_dir, f"{backup_name}.zip")
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(backup_path, os.path.basename(backup_path))
                if include_metadata:
                    zipf.write(metadata_path, os.path.basename(metadata_path))
            
            print(f"✓ Compressed backup: {zip_path}")
            
            # Remove uncompressed files
            os.remove(backup_path)
            if include_metadata and os.path.exists(metadata_path):
                os.remove(metadata_path)
            
            return zip_path
            
        except Exception as e:
            print(f"✗ Backup failed: {e}")
            return None
    
    def _create_metadata(self):
        """Create backup metadata"""
        db = Database(self.db_path)
        
        try:
            # Get counts
            customer_count = db.execute_query("SELECT COUNT(*) as cnt FROM customers")[0]['cnt']
            machine_count = db.execute_query("SELECT COUNT(*) as cnt FROM franking_machines")[0]['cnt']
            docket_count = db.execute_query("SELECT COUNT(*) as cnt FROM dockets")[0]['cnt']
            
            # Get date range
            date_range = db.execute_query(
                "SELECT MIN(docket_date) as min_date, MAX(docket_date) as max_date FROM dockets"
            )[0]
            
            metadata = {
                'backup_date': datetime.now().isoformat(),
                'database_path': self.db_path,
                'statistics': {
                    'customers': customer_count,
                    'machines': machine_count,
                    'dockets': docket_count,
                    'date_range': {
                        'start': date_range['min_date'],
                        'end': date_range['max_date']
                    }
                },
                'version': '1.0'
            }
            
            return metadata
            
        finally:
            db.close()
    
    def restore_backup(self, backup_file):
        """
        Restore database from backup
        
        Args:
            backup_file: Path to backup file (.zip or .db)
            
        Returns:
            Success status
        """
        try:
            # Create backup of current database before restoring
            if os.path.exists(self.db_path):
                current_backup = f"{self.db_path}.before_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                shutil.copy2(self.db_path, current_backup)
                print(f"✓ Current database backed up to: {current_backup}")
            
            # Extract if zip file
            if backup_file.endswith('.zip'):
                with zipfile.ZipFile(backup_file, 'r') as zipf:
                    # Find .db file in archive
                    db_files = [f for f in zipf.namelist() if f.endswith('.db')]
                    if not db_files:
                        print("✗ No database file found in archive")
                        return False
                    
                    # Extract to temp location
                    temp_db = zipf.extract(db_files[0], self.backup_dir)
                    
                    # Copy to database location
                    shutil.copy2(temp_db, self.db_path)
                    
                    # Cleanup
                    os.remove(temp_db)
            else:
                # Direct .db file
                shutil.copy2(backup_file, self.db_path)
            
            print(f"✓ Database restored from: {backup_file}")
            return True
            
        except Exception as e:
            print(f"✗ Restore failed: {e}")
            return False
    
    def list_backups(self):
        """List all available backups"""
        backups = []
        
        for filename in os.listdir(self.backup_dir):
            if filename.startswith('franking_backup_') and filename.endswith('.zip'):
                filepath = os.path.join(self.backup_dir, filename)
                stat = os.stat(filepath)
                
                backups.append({
                    'filename': filename,
                    'path': filepath,
                    'size': stat.st_size,
                    'created': datetime.fromtimestamp(stat.st_mtime)
                })
        
        # Sort by date (newest first)
        backups.sort(key=lambda x: x['created'], reverse=True)
        
        return backups
    
    def cleanup_old_backups(self, keep_count=10):
        """
        Remove old backups, keeping only the most recent ones
        
        Args:
            keep_count: Number of backups to keep
            
        Returns:
            Number of backups removed
        """
        backups = self.list_backups()
        
        if len(backups) <= keep_count:
            print(f"No cleanup needed. {len(backups)} backups (keeping {keep_count})")
            return 0
        
        to_remove = backups[keep_count:]
        removed = 0
        
        for backup in to_remove:
            try:
                os.remove(backup['path'])
                print(f"✓ Removed old backup: {backup['filename']}")
                removed += 1
            except Exception as e:
                print(f"✗ Failed to remove {backup['filename']}: {e}")
        
        print(f"\n✓ Cleanup complete: {removed} old backup(s) removed")
        return removed


def main():
    """Main backup utility"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Database Backup Utility')
    parser.add_argument(
        'action',
        choices=['backup', 'restore', 'list', 'cleanup'],
        help='Action to perform'
    )
    parser.add_argument(
        '--file',
        help='Backup file for restore operation'
    )
    parser.add_argument(
        '--keep',
        type=int,
        default=10,
        help='Number of backups to keep during cleanup'
    )
    
    args = parser.parse_args()
    
    backup_manager = DatabaseBackup()
    
    print("=" * 80)
    print("DATABASE BACKUP UTILITY")
    print("=" * 80)
    
    if args.action == 'backup':
        print("\nCreating backup...")
        backup_file = backup_manager.create_backup()
        if backup_file:
            print(f"\n✓ Backup created successfully!")
        else:
            print(f"\n✗ Backup failed!")
            sys.exit(1)
    
    elif args.action == 'restore':
        if not args.file:
            print("\n✗ Error: --file required for restore")
            sys.exit(1)
        
        print(f"\nRestoring from: {args.file}")
        print("⚠️  WARNING: This will overwrite the current database!")
        
        confirm = input("\nContinue? (yes/no): ")
        if confirm.lower() == 'yes':
            success = backup_manager.restore_backup(args.file)
            if success:
                print(f"\n✓ Database restored successfully!")
            else:
                print(f"\n✗ Restore failed!")
                sys.exit(1)
        else:
            print("\n✓ Restore cancelled")
    
    elif args.action == 'list':
        print("\nAvailable backups:")
        backups = backup_manager.list_backups()
        
        if not backups:
            print("  No backups found")
        else:
            for i, backup in enumerate(backups, 1):
                size_mb = backup['size'] / (1024 * 1024)
                print(f"\n  {i}. {backup['filename']}")
                print(f"     Created: {backup['created'].strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"     Size: {size_mb:.2f} MB")
    
    elif args.action == 'cleanup':
        print(f"\nCleaning up old backups (keeping {args.keep} most recent)...")
        removed = backup_manager.cleanup_old_backups(keep_count=args.keep)
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
