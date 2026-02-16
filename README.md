# India Post Franking Docket Management System

## Overview
A production-ready desktop application for managing India Post Franking Dockets with integrated GST calculations, customer management, and professional PDF reporting.

## Features
- ✅ Multi-customer & multi-machine management
- ✅ Automatic docket numbering with daily tracking
- ✅ Dynamic article entry with real-time GST calculations
- ✅ Credit meter tracking (before/after franking)
- ✅ Rate-specific GST rules (configurable)
- ✅ Professional PDF docket generation
- ✅ Daily summary reports
- ✅ Modern customTkinter UI
- ✅ SQLite database with proper relationships
- ✅ Modular architecture for easy maintenance and scaling

## Technology Stack
- **Python 3.8+**
- **customTkinter** - Modern UI framework
- **SQLite** - Embedded database
- **ReportLab** - PDF generation
- **Pillow** - Image processing

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd franking_docket_system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## Project Structure
```
franking_docket_system/
├── main.py                 # Application entry point
├── config/
│   ├── __init__.py
│   ├── database.py        # Database configuration
│   └── gst_rules.py       # GST rate rules and logic
├── models/
│   ├── __init__.py
│   ├── customer.py        # Customer model
│   ├── machine.py         # Franking machine model
│   ├── docket.py          # Docket model
│   └── article.py         # Article model
├── ui/
│   ├── __init__.py
│   ├── main_window.py     # Main application window
│   ├── docket_entry.py    # Docket entry form
│   ├── customer_manager.py # Customer management
│   └── machine_manager.py  # Machine management
├── services/
│   ├── __init__.py
│   ├── docket_service.py  # Docket business logic
│   ├── gst_calculator.py  # GST calculation engine
│   └── pdf_generator.py   # PDF report generation
├── utils/
│   ├── __init__.py
│   └── validators.py      # Input validation utilities
├── database/
│   └── franking.db        # SQLite database (auto-created)
├── reports/               # Generated PDF reports
├── assets/                # Images, icons, fonts
└── requirements.txt       # Python dependencies
```

## Database Schema

### Tables
1. **customers** - Customer master data
2. **franking_machines** - Machine details and license info
3. **dockets** - Main docket records
4. **docket_articles** - Article line items
5. **daily_summary** - Daily aggregated statistics

## GST Rules (India Post Specific)

| Rate (₹) | GST Treatment | Article Type |
|----------|---------------|--------------|
| 2.50     | No GST        | Inland Letter |
| 6.00     | GST Included  | Ordinary Post |
| 22.42    | GST Included  | Speed Post (50g) |
| 34.22    | GST Included  | Speed Post (200g) |
| 55.46    | GST Included  | Speed Post (500g) |
| 67.26    | GST Included  | Speed Post (1kg) |

**GST Rate:** 18% (9% CGST + 9% SGST)

## Usage Guide

### 1. First Time Setup
- Add customers via Customer Manager
- Add franking machines via Machine Manager
- Configure default settings

### 2. Creating a Docket
1. Select customer from dropdown
2. Select franking machine
3. Enter credit meter readings (before/after)
4. Add article rows (rate, count, weight, type)
5. Review auto-calculated totals
6. Save docket
7. Print PDF

### 3. Reports
- View daily docket count
- Generate summary reports
- Reprint existing dockets

## Design Decisions

### 1. Architecture
- **Layered Architecture**: Separation of UI, business logic, and data access
- **Service Layer**: Encapsulates complex business rules
- **Model Layer**: ORM-like patterns for database entities

### 2. GST Calculation Logic
- Configuration-driven rules (easy to update)
- Reverse calculation for inclusive GST rates
- Proper rounding as per Indian GST standards
- Round-off tracking in separate column

### 3. Database Design
- Normalized schema to 3NF
- Foreign key relationships for data integrity
- Indexes on frequently queried columns
- Soft delete support for audit trails

### 4. UI/UX
- Clean, modern interface with customTkinter
- Real-time calculations
- Form validation with helpful error messages
- Keyboard shortcuts for power users

### 5. PDF Generation
- Professional India Post template
- Clear GST breakup
- QR code for docket verification (future)
- Printer-friendly layout

## Future Enhancements
- [ ] Multi-user support with authentication
- [ ] Cloud sync for multi-location operations
- [ ] Advanced reporting and analytics
- [ ] Email docket delivery
- [ ] API for integration with accounting systems
- [ ] Web-based version
- [ ] Barcode/QR scanning for articles

## License
Proprietary - Internal Use Only

## Support
For support and queries, contact: support@yourcompany.com
