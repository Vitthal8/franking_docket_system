# Quick Start Guide

## Getting Started in 5 Minutes

### Step 1: Install Dependencies

```bash
cd franking_docket_system
pip install -r requirements.txt
```

**Required packages:**
- customtkinter (Modern UI framework)
- reportlab (PDF generation)
- pillow (Image processing)

### Step 2: Generate Sample Data (Optional but Recommended)

```bash
python create_sample_data.py
```

This creates:
- 5 sample customers
- 3 sample franking machines
- 10-20 sample dockets over the past 5 days

### Step 3: Run the Application

```bash
python main.py
```

---

## Using the Application

### Creating Your First Docket

1. **Click "📝 New Docket"** from the sidebar

2. **Select Customer** from the dropdown
   - If no customers exist, go to "👥 Customers" first

3. **Select Machine** from the dropdown
   - If no machines exist, go to "🖨️ Machines" first

4. **Enter Credit Meters:**
   - Credit Before: Starting balance (e.g., 10000.00)
   - Credit After: Ending balance after franking
   - System calculates: Franking Amount = Before - After

5. **Add Articles:**
   - Select Rate from dropdown (automatically shows article type)
   - Enter Count (number of pieces)
   - Enter Weight in grams
   - System automatically calculates:
     - Net Value
     - GST (CGST, SGST)
     - GST Round-off
     - Total Value

6. **Add More Articles** (if needed):
   - Click "➕ Add Article Row"
   - Repeat step 5

7. **Review Totals:**
   - Total Postage
   - Total GST (including round-off)
   - Grand Total

8. **Save:**
   - Click "💾 Save Docket"
   - System validates all data
   - Docket is saved with auto-generated number
   - Option to print PDF immediately

---

## Understanding GST Rates

The system has 6 predefined postal rates:

| Rate  | Article Type        | GST Treatment |
|-------|---------------------|---------------|
| ₹2.50 | Inland Letter       | No GST        |
| ₹6.00 | Ordinary Post       | GST Included  |
| ₹22.42| Speed Post (50g)    | GST Included  |
| ₹34.22| Speed Post (200g)   | GST Included  |
| ₹55.46| Speed Post (500g)   | GST Included  |
| ₹67.26| Speed Post (1kg)    | GST Included  |

**GST Rate:** 18% (9% CGST + 9% SGST)

**Example Calculation for ₹22.42:**
```
Total Rate: ₹22.42 (GST Included)
Taxable Value: ₹22.42 ÷ 1.18 = ₹19.00
CGST (9%): ₹1.71
SGST (9%): ₹1.71
Total GST: ₹3.42
```

---

## Adding Customers

1. **Click "👥 Customers"** from sidebar
2. **Fill in the form:**
   - Customer Name (Required)
   - Address (Required)
   - Phone (Optional)
3. **Click "Add Customer"**

---

## Adding Franking Machines

1. **Click "🖨️ Machines"** from sidebar
2. **Fill in the form:**
   - Machine Code (e.g., FM001) - Required & Unique
   - Machine Name - Required
   - Location (Optional)
   - Licensee Name - Required
   - License ID - Required
3. **Click "Add Machine"**

---

## Viewing & Printing Dockets

1. **Click "📋 View Dockets"** from sidebar
2. **Browse the list** of recent dockets
3. **Click "View/Print"** on any docket
4. **PDF is generated** and opened automatically
5. **Print from PDF viewer**

PDF includes:
- Docket number and date
- Customer details
- Machine information
- Credit meter readings
- Detailed article breakdown
- GST summary (CGST, SGST, Round-off)
- Grand total
- Signature areas

---

## Daily Reports

1. **Click "📊 Reports"** from sidebar
2. **View today's summary:**
   - Total dockets created
   - Total articles
   - Total postage
   - Total GST
   - Grand total

---

## Common Workflows

### Workflow 1: New Day Setup
1. Check credit balances on machines
2. Create dockets as franking is done
3. Review daily summary at end of day

### Workflow 2: Bulk Processing
1. Collect franking details from operator
2. Create multiple dockets in sequence
3. Print all dockets together
4. Verify daily totals

### Workflow 3: Customer Statement
1. Go to "View Dockets"
2. Filter by customer (future feature)
3. Print required dockets
4. Generate customer report (future feature)

---

## Tips & Best Practices

### Data Entry
- ✅ Enter credit meters accurately
- ✅ Double-check article counts
- ✅ Verify rate selection matches article type
- ✅ Review totals before saving

### Credit Meters
- Credit Before is always ≥ Credit After
- Franking Amount should match Grand Total (±₹1 tolerance)
- System validates this automatically

### Article Weights
- Enter actual weight in grams
- Important for record keeping
- Not used in rate calculation (rate is fixed)

### Docket Numbers
- Auto-generated: MachineCode-YYYYMMDD-XXX
- Example: FM001-20260210-001
- Sequential per machine per day

### Daily Count
- Shown in sidebar
- Updates automatically after each docket
- Included in PDF printouts

---

## Troubleshooting

### "Customer/Machine not found"
**Solution:** Add customers and machines first before creating dockets

### "Credit after cannot be greater than credit before"
**Solution:** Check your credit meter readings - after must be less than before

### "Franking validation failed"
**Solution:** Mismatch between credit meters and calculated total
- Check article counts and rates
- Verify credit readings
- Small differences (< ₹1) are auto-adjusted

### "Invalid article data"
**Solution:** Ensure all fields are filled:
- Rate selected from dropdown
- Count is a positive integer
- Weight is a positive integer

### PDF doesn't open
**Solution:** 
- Check reports/ directory for generated file
- Install a PDF viewer
- Check file permissions

---

## File Locations

```
franking_docket_system/
├── database/
│   └── franking.db          # Your data (backup this!)
├── reports/
│   └── Docket_*.pdf         # Generated PDFs
├── main.py                  # Run this to start app
└── create_sample_data.py    # Generate test data
```

---

## Backup & Recovery

### Manual Backup
```bash
# Copy the database file
cp database/franking.db database/franking_backup_2026-02-10.db
```

### Automated Backup (Recommended)
Set up a daily cron job or scheduled task to backup `franking.db`

### Recovery
Replace `franking.db` with your backup file

---

## Keyboard Shortcuts

- `Tab` - Move to next field
- `Shift+Tab` - Move to previous field
- `Enter` - Often triggers default button
- `Esc` - Cancel dialogs

---

## Next Steps

1. ✅ Install and run the application
2. ✅ Create sample data or add real customers/machines
3. ✅ Create your first docket
4. ✅ Print a PDF
5. ⬜ Customize GST rates (edit config/gst_rules.py)
6. ⬜ Set up daily backups
7. ⬜ Train users on the system

---

## Getting Help

### Documentation
- `README.md` - Project overview
- `DESIGN_DECISIONS.md` - Technical architecture
- This guide - Quick start

### Support
- Check error messages carefully
- Review sample data for examples
- Contact system administrator

---

## Advanced Topics

### Customizing GST Rates

Edit `config/gst_rules.py`:

```python
RATE_RULES = {
    Decimal('2.50'): {
        'gst_applicable': False,
        'gst_included': False,
        'article_type': 'INLAND LETTER',
    },
    # Add new rates here
    Decimal('10.00'): {
        'gst_applicable': True,
        'gst_included': True,
        'article_type': 'CUSTOM TYPE',
    }
}
```

### Database Access

SQLite browser tools:
- DB Browser for SQLite (GUI)
- sqlite3 command-line tool

```bash
sqlite3 database/franking.db
.tables
SELECT * FROM dockets LIMIT 10;
```

---

## Success Criteria

You've successfully set up the system when you can:
- ✅ Add a customer
- ✅ Add a franking machine
- ✅ Create a docket with multiple articles
- ✅ Generate and print a PDF
- ✅ View daily summary

**Congratulations! You're ready to use the India Post Franking Docket Management System!** 🎉
