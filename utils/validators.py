"""
Input validation utilities
"""

import re
from typing import Tuple


class Validators:
    """Common input validation functions"""
    
    @staticmethod
    def validate_float(value: str, allow_negative: bool = False) -> Tuple[bool, str]:
        """
        Validate float input
        
        Args:
            value: Input string
            allow_negative: Whether to allow negative values
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            float_value = float(value)
            
            if not allow_negative and float_value < 0:
                return False, "Value cannot be negative"
            
            return True, ""
        except ValueError:
            return False, "Invalid number format"
    
    @staticmethod
    def validate_int(value: str, allow_negative: bool = False) -> Tuple[bool, str]:
        """
        Validate integer input
        
        Args:
            value: Input string
            allow_negative: Whether to allow negative values
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            int_value = int(value)
            
            if not allow_negative and int_value < 0:
                return False, "Value cannot be negative"
            
            return True, ""
        except ValueError:
            return False, "Invalid integer format"
    
    @staticmethod
    def validate_phone(phone: str) -> Tuple[bool, str]:
        """
        Validate phone number (Indian format)
        
        Args:
            phone: Phone number string
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not phone.strip():
            return True, ""  # Optional field
        
        # Remove spaces and special characters
        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        
        # Check if it's all digits
        if not cleaned.isdigit():
            return False, "Phone number should contain only digits"
        
        # Check length (10 digits for Indian mobile)
        if len(cleaned) not in [10, 11, 12]:
            return False, "Phone number should be 10-12 digits"
        
        return True, ""
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """
        Validate email address
        
        Args:
            email: Email string
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not email.strip():
            return True, ""  # Optional field
        
        # Basic email regex
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if re.match(pattern, email):
            return True, ""
        else:
            return False, "Invalid email format"
    
    @staticmethod
    def validate_gst(gst_number: str) -> Tuple[bool, str]:
        """
        Validate GST number (Indian format)
        
        Args:
            gst_number: GST number string
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not gst_number.strip():
            return True, ""  # Optional field
        
        # GST format: 22AAAAA0000A1Z5
        # 2 digits (state code) + 10 chars (PAN) + 1 digit + 1 char + 1 char + 1 digit
        pattern = r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$'
        
        if re.match(pattern, gst_number.upper()):
            return True, ""
        else:
            return False, "Invalid GST format (e.g., 22AAAAA0000A1Z5)"
    
    @staticmethod
    def validate_required(value: str, field_name: str = "Field") -> Tuple[bool, str]:
        """
        Validate required field
        
        Args:
            value: Input value
            field_name: Name of field for error message
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if value.strip():
            return True, ""
        else:
            return False, f"{field_name} is required"
    
    @staticmethod
    def validate_length(value: str, max_length: int, field_name: str = "Field") -> Tuple[bool, str]:
        """
        Validate string length
        
        Args:
            value: Input value
            max_length: Maximum allowed length
            field_name: Name of field for error message
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if len(value) <= max_length:
            return True, ""
        else:
            return False, f"{field_name} too long (max {max_length} characters)"
    
    @staticmethod
    def validate_credit_meters(credit_before: float, credit_after: float) -> Tuple[bool, str]:
        """
        Validate credit meter readings
        
        Args:
            credit_before: Credit before franking
            credit_after: Credit after franking
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if credit_before < 0:
            return False, "Credit before cannot be negative"
        
        if credit_after < 0:
            return False, "Credit after cannot be negative"
        
        if credit_after > credit_before:
            return False, "Credit after cannot be greater than credit before"
        
        franking_amount = credit_before - credit_after
        
        if franking_amount <= 0:
            return False, "Franking amount must be greater than zero"
        
        return True, ""
