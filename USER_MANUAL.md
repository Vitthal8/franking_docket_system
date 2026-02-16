# India Post Franking Docket Management System
## User Manual

---

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [First Time Setup](#first-time-setup)
4. [User Interface Overview](#user-interface-overview)
5. [Creating Dockets](#creating-dockets)
6. [Managing Customers](#managing-customers)
7. [Managing Machines](#managing-machines)
8. [Viewing and Printing Dockets](#viewing-and-printing-dockets)
9. [Reports and Exports](#reports-and-exports)
10. [Backup and Restore](#backup-and-restore)
11. [Troubleshooting](#troubleshooting)
12. [Keyboard Shortcuts](#keyboard-shortcuts)
13. [Best Practices](#best-practices)
14. [FAQ](#faq)

---

## 1. Introduction

### What is the Franking Docket System?

The India Post Franking Docket Management System is a comprehensive desktop application designed for printing and mailing companies that use India Post Franking Machines. It automates the creation, tracking, and management of franking dockets with built-in GST calculations.

### Key Features

- ✅ **Automated Docket Generation** - Unique docket numbers per machine and date
- ✅ **GST Calculation** - Automatic calculation based on postal rates
- ✅ **Multi-Customer Support** - Manage unlimited customers
- ✅ **Multi-Machine Support** - Track multiple franking machines
- ✅ **Professional PDFs** - India Post-style docket printouts
- ✅ **Daily Reports** - Track daily franking activity
- ✅ **Data Export** - Export to CSV for analysis
- ✅ **Backup & Restore** - Protect your data

### System Requirements

- **Operating System:** Windows 10/11, macOS 10.14+, or Linux
- **Python:** Version 3.8 or higher
- **RAM:** 4 GB minimum (8 GB recommended)
- **Storage:** 500 MB free space
- **Display:** 1280x720 minimum resolution

---

## 2. Installation

### Windows Installation

1. **Download** the application folder
2. **Open Command Prompt** in the application directory
3. **Run** `install.bat`
4. **Wait** for installation to complete
5. **Run** the application using `run.bat`

```batch
# Quick install
install.bat

# Run application
run.bat
```

### Linux/Mac Installation

1. **Download** the application folder
2. **Open Terminal** in the application directory
3. **Make script executable:** `chmod +x install.sh`
4. **Run** `./install.sh`
5. **Run** the application using `./run.sh`

```bash
# Quick install
chmod +x install.sh
./install.sh

# Run application
./run.sh
```

### Manual Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

---

## 3. First Time Setup

### Step 1: Generate Sample Data (Optional)

For testing and learning, generate sample data:

```bash
python create_sample_data.py
```

This creates:
- 5 sample customers
- 3 sample franking machines
- 10-20 sample dockets

### Step 2: Add Your First Customer

1. Click **"👥 Customers"** in the sidebar
2. Fill in the customer form:
   - **Customer Name** (Required)
   - **Address** (Required)
   - **Phone** (Optional)
   - **Email** (Optional)
3. Click **"Add Customer"**

### Step 3: Add Your First Machine

1. Click **"🖨️ Machines"** in the sidebar
2. Fill in the machine form:
   - **Machine Code** (e.g., FM001) - Required & Unique
   - **Machine Name** - Required
   - **Location** - Optional
   - **Licensee Name** - Required
   - **License ID** - Required
3. Click **"Add Machine"**

### Step 4: Create Your First Docket

1. Click **"📝 New Docket"** in the sidebar
2. Select customer and machine
3. Enter credit meter readings
4. Add article details
5. Click **"💾 Save Docket"**
6. Print the PDF

---

## 4. User Interface Overview

### Main Window Layout

```
┌─────────────┬──────────────────────────────────┐
│             │                                  │
│  Sidebar    │    Main Content Area             │
│             │                                  │
│  - New      │    (Dynamic based on selection)  │
│  - View     │                                  │
│  - Customers│                                  │
│  - Machines │                                  │
│  - Reports  │                                  │
│             │                                  │
│  Today: 15  │                                  │
│             │                                  │
│  Exit       │                                  │
└─────────────┴──────────────────────────────────┘
```

### Sidebar Navigation

- **📝 New Docket** - Create a new franking docket
- **📋 View Dockets** - Browse and print existing dockets
- **👥 Customers** - Manage customer database
- **🖨️ Machines** - Manage franking machines
- **📊 Reports** - View daily summaries
- **❌ Exit** - Close the application

### Daily Docket Counter

The sidebar shows the number of dockets created today. This updates automatically after each docket is saved.

---

## 5. Creating Dockets

### Understanding the Docket Form

The docket entry form has several sections:

1. **Customer & Machine Selection**
2. **Credit Meters**
3. **Article Grid**
4. **Totals Display**
5. **Action Buttons**

### Step-by-Step Docket Creation

#### 1. Select Customer & Machine

- Choose from dropdown lists
- If no customers/machines exist, add them first

#### 2. Enter Credit Meters

**Credit Before Franking:**
- The starting balance on the franking machine
- Example: 10,000.00

**Credit After Franking:**
- The ending balance after franking
- Must be less than "Credit Before"
- Example: 9,775.80

**Franking Amount:**
- Automatically calculated
- Formula: Before - After
- Example: 10,000.00 - 9,775.80 = 224.20

#### 3. Add Articles

For each article type:

1. **Select Rate** from dropdown
   - Shows article type and rate
   - Example: "₹22.42 - SPEED POST (50g)"

2. **Enter Count**
   - Number of pieces
   - Must be a positive integer
   - Example: 10

3. **Enter Weight**
   - Weight in grams
   - For record keeping
   - Example: 50

4. **Review Calculations**
   - System automatically calculates:
     - Net Value
     - Total GST
     - Total Value

#### 4. Add More Article Rows

- Click **"➕ Add Article Row"** to add more
- Each docket can have unlimited article types
- Click **"❌"** to remove a row

#### 5. Review Totals

Check the automatically calculated totals:

- **Total Postage** - Sum of all net postage
- **Total GST** - Sum of all GST (including round-off)
- **Grand Total** - Total Postage + Total GST

#### 6. Save and Print

1. Click **"💾 Save Docket"**
2. System validates all data
3. Docket is saved with unique number
4. Option to print PDF immediately

### Example Docket

**Customer:** ABC Enterprises  
**Machine:** FM001  
**Date:** 2026-02-10

**Credit Meters:**
- Before: ₹10,000.00
- After: ₹9,775.80
- Franking: ₹224.20

**Articles:**
1. Speed Post (50g) - ₹22.42 × 10 = ₹224.20

**Totals:**
- Total Postage: ₹190.00
- Total GST: ₹34.20
- Grand Total: ₹224.20

---

## 6. Managing Customers

### Adding a Customer

1. Click **"👥 Customers"**
2. Fill in the form:
   - Customer Name (Required)
   - Address (Required) - Full postal address
   - Phone (Optional) - Contact number
   - Email (Optional)
   - GST Number (Optional)
3. Click **"Add Customer"**

### Viewing Customers

The customer list shows:
- Customer name
- Phone number
- Current status (Active/Inactive)

### Editing Customers

Currently, customers can be added and viewed. Editing capability can be added by clicking on a customer row (feature can be extended).

### Best Practices

- ✅ Use full, official customer names
- ✅ Include complete address with PIN code
- ✅ Verify contact information
- ✅ Keep GST numbers updated

---

## 7. Managing Machines

### Adding a Machine

1. Click **"🖨️ Machines"**
2. Fill in the form:
   - **Machine Code** - Unique identifier (e.g., FM001)
   - **Machine Name** - Descriptive name
   - **Location** - Physical location
   - **Licensee Name** - Name on license
   - **License ID** - Official license number
3. Click **"Add Machine"**

### Machine Code Format

Use a consistent format for machine codes:
- FM001, FM002, FM003 (Recommended)
- FRANK-MUMBAI-01
- MB-FM-001

### Tracking Machine Information

Each machine stores:
- Current credit balance
- Last docket number
- License information
- Location details

---

## 8. Viewing and Printing Dockets

### Viewing Dockets List

1. Click **"📋 View Dockets"**
2. Browse the list of recent dockets
3. Information shown:
   - Docket number
   - Date
   - Customer name
   - Machine code
   - Total articles
   - Grand total amount

### Printing a Docket

1. Find the docket in the list
2. Click **"View/Print"** button
3. PDF is automatically generated
4. PDF opens in your default viewer
5. Print from the PDF viewer

### PDF Contents

Each docket PDF includes:

**Header:**
- India Post branding
- Docket title

**Docket Information:**
- Unique docket number
- Date
- Total dockets created today

**Party Details:**
- Customer name and complete address
- Machine code, name, and location
- Licensee information
- License ID number

**Credit Meters:**
- Credit before franking
- Credit after franking
- Total franking amount

**Article Details Table:**
- Article type and rate
- Quantity and weight
- Net value and postage
- GST breakdown (CGST, SGST, Round-off)
- Line-wise totals

**Summary:**
- Total postage (taxable value)
- CGST @ 9%
- SGST @ 9%
- GST round-off
- Grand total

**Footer:**
- Signature lines
- Generation timestamp

---

## 9. Reports and Exports

### Daily Summary Report

1. Click **"📊 Reports"**
2. View today's statistics:
   - Total dockets created
   - Total articles
   - Total postage
   - Total GST
   - Grand total

### Exporting Data

Use the command-line export utility:

```bash
# Export dockets to CSV
python utils/data_exporter.py dockets --start-date 2026-01-01 --end-date 2026-01-31

# Export article details
python utils/data_exporter.py articles --start-date 2026-01-01

# Export customer summary
python utils/data_exporter.py customers

# Export daily summary
python utils/data_exporter.py daily --start-date 2026-01-01 --end-date 2026-01-31
```

### Export Formats

All exports are in CSV format, which can be opened in:
- Microsoft Excel
- Google Sheets
- LibreOffice Calc
- Any text editor

---

## 10. Backup and Restore

### Creating a Backup

```bash
# Create backup
python utils/backup_manager.py backup
```

This creates a compressed backup in the `backups/` directory.

### Listing Backups

```bash
# List all available backups
python utils/backup_manager.py list
```

### Restoring from Backup

```bash
# Restore from a specific backup
python utils/backup_manager.py restore --file backups/franking_backup_20260210_143000.zip
```

⚠️ **Warning:** Restoring will overwrite the current database!

### Automatic Backup

Set up automatic daily backups using:

**Windows Task Scheduler:**
- Task: Run `python utils/backup_manager.py backup`
- Frequency: Daily at 11:00 PM

**Linux/Mac Cron:**
```bash
# Edit crontab
crontab -e

# Add line (runs daily at 11 PM)
0 23 * * * cd /path/to/franking_docket_system && python utils/backup_manager.py backup
```

### Backup Cleanup

```bash
# Keep only the 10 most recent backups
python utils/backup_manager.py cleanup --keep 10
```

---

## 11. Troubleshooting

### Common Issues

#### Issue: Application won't start

**Symptoms:**
- Error message when running `python main.py`
- Import errors

**Solutions:**
1. Verify Python installation: `python --version`
2. Activate virtual environment
3. Reinstall dependencies: `pip install -r requirements.txt`
4. Check for error messages in console

#### Issue: "Customer/Machine not found"

**Symptoms:**
- Error when creating docket
- Empty dropdown lists

**Solution:**
- Add customers and machines before creating dockets
- Check that customers/machines are active

#### Issue: "Credit after cannot be greater than credit before"

**Symptoms:**
- Validation error when saving docket

**Solution:**
- Verify credit meter readings
- Credit After must be less than Credit Before
- Check for typos in decimal points

#### Issue: "Franking validation failed"

**Symptoms:**
- Large mismatch between franking amount and calculated total

**Solutions:**
1. Double-check article counts
2. Verify selected rates match physical articles
3. Ensure credit meter readings are correct
4. Small differences (<₹1) are auto-adjusted

#### Issue: PDF doesn't open

**Symptoms:**
- PDF generation successful but file doesn't open

**Solutions:**
1. Install a PDF viewer (Adobe Reader, Foxit, etc.)
2. Check `reports/` directory for the file
3. Open manually from file explorer
4. Check file permissions

#### Issue: Database locked error

**Symptoms:**
- "Database is locked" error message

**Solutions:**
1. Close all other instances of the application
2. Only one instance can run at a time
3. Restart the application
4. Check if backup is running

---

## 12. Keyboard Shortcuts

### General Navigation

- **Tab** - Move to next field
- **Shift + Tab** - Move to previous field
- **Enter** - Activate button/Submit form
- **Esc** - Cancel/Close dialog

### Form Entry

- **Ctrl + S** - Save (when available)
- **Ctrl + N** - New entry (when available)
- **Ctrl + P** - Print (when available)

### Navigation

- **Alt + 1** - New Docket
- **Alt + 2** - View Dockets
- **Alt + 3** - Customers
- **Alt + 4** - Machines
- **Alt + 5** - Reports

*Note: Keyboard shortcuts availability may vary by operating system*

---

## 13. Best Practices

### Data Entry

✅ **DO:**
- Verify customer and machine selection before saving
- Double-check credit meter readings
- Review calculated totals before saving
- Print dockets immediately after creation
- Keep consistent naming conventions

❌ **DON'T:**
- Create dockets with incorrect credit meters
- Mix up different machines' credit readings
- Save dockets without reviewing totals
- Delete dockets unless absolutely necessary

### Daily Workflow

**Morning:**
1. Check daily docket count from previous day
2. Verify all dockets were printed
3. Review any errors or issues

**During Operations:**
1. Create dockets as franking is performed
2. Verify franking amount matches machine display
3. Print dockets for customer records

**End of Day:**
1. Review daily summary report
2. Verify all dockets are accounted for
3. Create daily backup
4. Export data if needed for accounting

### Backup Strategy

**Daily:**
- Automatic backup before closing

**Weekly:**
- Manual backup to external drive

**Monthly:**
- Archive old backups
- Clean up reports directory

### Data Maintenance

**Monthly:**
- Review customer information for accuracy
- Update machine license information
- Archive old PDF reports
- Clean up exports directory

**Quarterly:**
- Export data for accounting
- Verify GST calculations
- Review and update customer addresses

---

## 14. FAQ

### General Questions

**Q: Can multiple users access the system simultaneously?**  
A: Currently, the system is designed for single-user desktop use. For multi-user, consider the future web-based version.

**Q: How do I update postal rates?**  
A: Edit the `config/gst_rules.py` file and restart the application. Consult the technical documentation for details.

**Q: Can I use this on multiple computers?**  
A: Yes, but you'll need to copy the database file between computers or use network storage.

**Q: Is there a mobile app?**  
A: Not currently. The application is designed for desktop use.

### Docket Questions

**Q: Can I edit a docket after saving?**  
A: Currently, dockets cannot be edited after saving (for audit compliance). Create a new docket for corrections.

**Q: What if I enter wrong credit meters?**  
A: The system validates franking amount. If validation fails, correct the meters before saving.

**Q: Can I delete a docket?**  
A: Yes, but this should be avoided for audit purposes. Dockets are part of the official record.

**Q: How are docket numbers generated?**  
A: Format: `MachineCode-YYYYMMDD-XXX`  
Example: FM001-20260210-001 (First docket on Feb 10, 2026 for machine FM001)

### GST Questions

**Q: How is GST calculated?**  
A: For rates with GST included:
- Taxable Value = Rate ÷ (1 + 0.18)
- CGST = Taxable × 9%
- SGST = Taxable × 9%

**Q: What is GST round-off?**  
A: Small adjustment to ensure total matches exact franking amount. Typically 0-5 paisa.

**Q: Why do some rates have no GST?**  
A: Inland Letters (₹2.50) are exempt from GST per postal regulations.

### Technical Questions

**Q: Where is my data stored?**  
A: In `database/franking.db` (SQLite database file)

**Q: Can I move to a different database?**  
A: Yes, the system can be configured to use PostgreSQL or MySQL for enterprise use.

**Q: How do I upgrade to a newer version?**  
A: Install the new version, copy your `database/franking.db` file to the new installation.

**Q: Is my data secure?**  
A: Data is stored locally. For network environments, implement appropriate security measures.

### Support Questions

**Q: Where do I get help?**  
A: Refer to:
1. This user manual
2. `QUICK_START.md` for basic setup
3. `DESIGN_DECISIONS.md` for technical details
4. Contact your system administrator

**Q: Can I request new features?**  
A: Yes! The system is designed to be extensible. Contact the development team with feature requests.

---

## Appendix A: GST Rate Reference

| Rate (₹) | Article Type         | GST  | CGST | SGST |
|----------|---------------------|------|------|------|
| 2.50     | INLAND LETTER       | No   | -    | -    |
| 6.00     | ORDINARY POST       | Yes  | 9%   | 9%   |
| 22.42    | SPEED POST (50g)    | Yes  | 9%   | 9%   |
| 34.22    | SPEED POST (200g)   | Yes  | 9%   | 9%   |
| 55.46    | SPEED POST (500g)   | Yes  | 9%   | 9%   |
| 67.26    | SPEED POST (1kg)    | Yes  | 9%   | 9%   |

---

## Appendix B: File Locations

```
franking_docket_system/
├── database/
│   └── franking.db              # Main database
├── reports/
│   └── Docket_*.pdf             # Generated PDFs
├── backups/
│   └── franking_backup_*.zip    # Database backups
├── exports/
│   └── *.csv                    # Exported data files
└── logs/
    └── application.log          # Application logs
```

---

## Appendix C: Support Contacts

**Technical Support:**  
Email: support@yourcompany.com

**Documentation:**  
Located in project folder

**Updates:**  
Check with system administrator

---

*Document Version: 1.0*  
*Last Updated: February 2026*  
*Copyright © 2026 Franking Solutions*
