"""
Customer data model
"""

from typing import Optional, List
from datetime import datetime


class Customer:
    """Customer entity representing postal service clients"""
    
    def __init__(
        self,
        customer_id: Optional[int] = None,
        customer_name: str = "",
        customer_address: str = "",
        contact_person: str = "",
        phone_number: str = "",
        email: str = "",
        gst_number: str = "",
        is_active: bool = True,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.customer_address = customer_address
        self.contact_person = contact_person
        self.phone_number = phone_number
        self.email = email
        self.gst_number = gst_number
        self.is_active = is_active
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
    
    @classmethod
    def from_db_row(cls, row):
        """Create Customer instance from database row"""
        if row is None:
            return None
        
        return cls(
            customer_id=row['customer_id'],
            customer_name=row['customer_name'],
            customer_address=row['customer_address'],
            contact_person=row['contact_person'],
            phone_number=row['phone_number'],
            email=row['email'],
            gst_number=row['gst_number'],
            is_active=bool(row['is_active']),
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )
    
    def to_dict(self):
        """Convert customer to dictionary"""
        return {
            'customer_id': self.customer_id,
            'customer_name': self.customer_name,
            'customer_address': self.customer_address,
            'contact_person': self.contact_person,
            'phone_number': self.phone_number,
            'email': self.email,
            'gst_number': self.gst_number,
            'is_active': self.is_active,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    def validate(self) -> tuple[bool, str]:
        """
        Validate customer data
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.customer_name.strip():
            return False, "Customer name is required"
        
        if not self.customer_address.strip():
            return False, "Customer address is required"
        
        if len(self.customer_name) > 200:
            return False, "Customer name too long (max 200 characters)"
        
        if self.phone_number and len(self.phone_number) > 15:
            return False, "Phone number too long (max 15 characters)"
        
        return True, ""
    
    def __str__(self):
        """String representation"""
        return f"{self.customer_name} ({self.customer_id})"
    
    def __repr__(self):
        """Debug representation"""
        return f"Customer(id={self.customer_id}, name='{self.customer_name}')"


class CustomerRepository:
    """Repository for Customer database operations"""
    
    def __init__(self, db):
        """
        Initialize repository with database connection
        
        Args:
            db: Database instance
        """
        self.db = db
    
    def create(self, customer: Customer) -> int:
        """
        Insert new customer into database
        
        Args:
            customer: Customer instance
            
        Returns:
            Newly created customer ID
        """
        is_valid, error = customer.validate()
        if not is_valid:
            raise ValueError(error)
        
        query = """
            INSERT INTO customers (
                customer_name, customer_address, contact_person,
                phone_number, email, gst_number, is_active
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        customer_id = self.db.insert(
            query,
            (
                customer.customer_name,
                customer.customer_address,
                customer.contact_person,
                customer.phone_number,
                customer.email,
                customer.gst_number,
                int(customer.is_active)
            )
        )
        
        customer.customer_id = customer_id
        return customer_id
    
    def update(self, customer: Customer) -> bool:
        """
        Update existing customer
        
        Args:
            customer: Customer instance with updated data
            
        Returns:
            True if update successful
        """
        is_valid, error = customer.validate()
        if not is_valid:
            raise ValueError(error)
        
        query = """
            UPDATE customers SET
                customer_name = ?,
                customer_address = ?,
                contact_person = ?,
                phone_number = ?,
                email = ?,
                gst_number = ?,
                is_active = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE customer_id = ?
        """
        
        rows = self.db.execute_update(
            query,
            (
                customer.customer_name,
                customer.customer_address,
                customer.contact_person,
                customer.phone_number,
                customer.email,
                customer.gst_number,
                int(customer.is_active),
                customer.customer_id
            )
        )
        
        return rows > 0
    
    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        """
        Get customer by ID
        
        Args:
            customer_id: Customer ID
            
        Returns:
            Customer instance or None
        """
        query = "SELECT * FROM customers WHERE customer_id = ?"
        rows = self.db.execute_query(query, (customer_id,))
        
        return Customer.from_db_row(rows[0]) if rows else None
    
    def get_all(self, active_only: bool = True) -> List[Customer]:
        """
        Get all customers
        
        Args:
            active_only: If True, return only active customers
            
        Returns:
            List of Customer instances
        """
        if active_only:
            query = "SELECT * FROM customers WHERE is_active = 1 ORDER BY customer_name"
        else:
            query = "SELECT * FROM customers ORDER BY customer_name"
        
        rows = self.db.execute_query(query)
        return [Customer.from_db_row(row) for row in rows]
    
    def search(self, search_term: str) -> List[Customer]:
        """
        Search customers by name or contact person
        
        Args:
            search_term: Search string
            
        Returns:
            List of matching customers
        """
        query = """
            SELECT * FROM customers 
            WHERE (customer_name LIKE ? OR contact_person LIKE ?)
            AND is_active = 1
            ORDER BY customer_name
        """
        
        search_pattern = f"%{search_term}%"
        rows = self.db.execute_query(query, (search_pattern, search_pattern))
        
        return [Customer.from_db_row(row) for row in rows]
    
    def delete(self, customer_id: int, soft: bool = True) -> bool:
        """
        Delete customer (soft or hard delete)
        
        Args:
            customer_id: Customer ID
            soft: If True, mark as inactive; if False, delete from database
            
        Returns:
            True if delete successful
        """
        if soft:
            query = "UPDATE customers SET is_active = 0 WHERE customer_id = ?"
        else:
            query = "DELETE FROM customers WHERE customer_id = ?"
        
        rows = self.db.execute_update(query, (customer_id,))
        return rows > 0
