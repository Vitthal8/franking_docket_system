# PROJECT INDEX
## India Post Franking Docket Management System
### Complete File Navigation Guide

---

## 🗂️ START HERE

**New to the project?** Read files in this order:

1. **README.md** - Project overview and features (10 min read)
2. **QUICK_START.md** - Get running in 5 minutes
3. **PROJECT_SUMMARY.md** - Complete delivery summary (15 min read)
4. **USER_MANUAL.md** - Comprehensive user guide (30+ min read)

**For developers:**
5. **DESIGN_DECISIONS.md** - Architecture and technical decisions
6. **DELIVERY_MANIFEST.md** - Complete file listing and metrics

---

## 📋 DOCUMENTATION FILES

### Getting Started
| File | Purpose | Read Time | Priority |
|------|---------|-----------|----------|
| README.md | Project overview, features, installation | 10 min | ⭐⭐⭐ Must Read |
| QUICK_START.md | 5-minute quick start guide | 5 min | ⭐⭐⭐ Must Read |
| PROJECT_SUMMARY.md | Comprehensive delivery summary | 15 min | ⭐⭐⭐ Must Read |

### User Guides
| File | Purpose | Read Time | Priority |
|------|---------|-----------|----------|
| USER_MANUAL.md | Complete 60+ page user manual | 1 hour | ⭐⭐⭐ Must Read for Users |
| CHANGELOG.md | Version history and release notes | 10 min | ⭐⭐ Recommended |

### Technical Documentation
| File | Purpose | Read Time | Priority |
|------|---------|-----------|----------|
| DESIGN_DECISIONS.md | Architecture, design patterns, rationale | 30 min | ⭐⭐⭐ Must Read for Developers |
| DELIVERY_MANIFEST.md | Complete file listing and metrics | 15 min | ⭐⭐ Recommended |

### Legal & Licensing
| File | Purpose | Read Time | Priority |
|------|---------|-----------|----------|
| LICENSE | MIT License terms | 2 min | ⭐ Reference |
| .gitignore | Version control exclusions | 1 min | ⭐ Reference |

---

## 🐍 PYTHON SOURCE CODE

### Entry Points & Scripts (6 files)
```
main.py                    - Application launcher (50 lines)
                            Start here to run the app
                            
create_sample_data.py      - Sample data generator (250 lines)
                            Creates demo customers, machines, dockets
                            
run_tests.py               - Test suite runner (100 lines)
                            Executes all test files
                            
install.bat                - Windows installation (50 lines)
install.sh                 - Linux/Mac installation (50 lines)
run.bat                    - Windows quick launcher (10 lines)
run.sh                     - Linux/Mac quick launcher (10 lines)
```

### Configuration Package (5 files)
```
config/
├── __init__.py            - Package exports
├── database.py            - Database manager (500 lines)
│                           Schema creation, connection management
│                           
├── gst_rules.py          - GST rate configuration (400 lines)
│                           All 6 postal rates with logic
│                           
├── app_config.py         - Application settings (150 lines)
│                           Paths, defaults, feature flags
│                           
└── logger.py             - Logging configuration (150 lines)
                            Rotating file logs, console output
```

### Data Models Package (5 files)
```
models/
├── __init__.py            - Package exports
├── customer.py            - Customer model & repository (300 lines)
│                           CRUD operations for customers
│                           
├── machine.py             - Machine model & repository (300 lines)
│                           CRUD operations for machines
│                           
├── docket.py              - Docket model & repository (400 lines)
│                           CRUD operations for dockets
│                           
└── article.py             - Article model & repository (300 lines)
                            CRUD operations for articles
```

### Business Logic Services (4 files)
```
services/
├── __init__.py            - Package exports
├── docket_service.py      - Docket business logic (500 lines)
│                           Transaction management, validation
│                           
├── gst_calculator.py      - GST calculation engine (400 lines)
│                           All GST math, reverse calculations
│                           
└── pdf_generator.py       - PDF generation service (500 lines)
                            Professional India Post-style PDFs
```

### User Interface Package (5 files)
```
ui/
├── __init__.py            - Package exports
├── main_window.py         - Main application window (300 lines)
│                           Sidebar navigation, content area
│                           
├── docket_entry.py        - Docket entry form (500 lines)
│                           Dynamic article grid, real-time calc
│                           
├── customer_manager.py    - Customer management UI (150 lines)
│                           Add/view customers
│                           
└── machine_manager.py     - Machine management UI (150 lines)
                            Add/view machines
```

### Utilities Package (5 files)
```
utils/
├── __init__.py            - Package exports
├── validators.py          - Input validation (200 lines)
│                           Email, phone, GST, credit meters
│                           
├── backup_manager.py      - Backup & restore (300 lines)
│                           Create/restore/list/cleanup backups
│                           
├── data_exporter.py       - Data export utility (400 lines)
│                           Export to CSV (dockets, articles, etc.)
│                           
└── database_manager.py    - Database management (300 lines)
                            Initialize, check, vacuum, stats
```

### Test Suite (3 files)
```
tests/
├── __init__.py            - Package exports
├── test_gst_calculations.py - GST calculation tests (500 lines)
│                              13 comprehensive test cases
│                              
└── test_database.py       - Database operation tests (400 lines)
                            CRUD, transactions, integrity
```

---

## 📦 DEPENDENCY FILES

| File | Purpose | Lines |
|------|---------|-------|
| requirements.txt | Python package dependencies | 4 |
| .gitignore | Version control exclusions | 50 |

### Required Packages
```
customtkinter==5.2.1    - Modern UI framework
pillow==10.1.0          - Image processing
reportlab==4.0.7        - PDF generation
python-dateutil==2.8.2  - Date utilities
```

---

## 🗄️ AUTO-CREATED DIRECTORIES

These directories are created automatically on first run:

```
database/                  - SQLite database files
  └── franking.db         - Main database (auto-created)

reports/                   - Generated PDF dockets
  └── Docket_*.pdf        - Individual PDFs

backups/                   - Database backups
  └── franking_backup_*.zip - Compressed backups

exports/                   - CSV export files
  └── *.csv               - Exported data

logs/                      - Application logs
  └── application.log     - Rotating log file
```

---

## 🎯 QUICK REFERENCE BY TASK

### "I want to..."

#### Install the Application
→ Windows: `install.bat`  
→ Linux/Mac: `install.sh`  
→ Manual: See QUICK_START.md

#### Run the Application
→ Windows: `run.bat` or `python main.py`  
→ Linux/Mac: `./run.sh` or `python3 main.py`

#### Understand How It Works
→ Read: DESIGN_DECISIONS.md  
→ Code: Start with `main.py`, then `ui/main_window.py`

#### Learn GST Calculations
→ Read: USER_MANUAL.md (GST section)  
→ Code: `config/gst_rules.py` and `services/gst_calculator.py`

#### Create Sample Data
→ Run: `python create_sample_data.py`  
→ Code: `create_sample_data.py`

#### Run Tests
→ Run: `python run_tests.py`  
→ Code: `tests/test_*.py`

#### Backup Database
→ Run: `python utils/backup_manager.py backup`  
→ Code: `utils/backup_manager.py`

#### Export Data
→ Run: `python utils/data_exporter.py dockets`  
→ Code: `utils/data_exporter.py`

#### Check Database
→ Run: `python utils/database_manager.py check`  
→ Code: `utils/database_manager.py`

#### Customize GST Rates
→ Edit: `config/gst_rules.py`  
→ Guide: DESIGN_DECISIONS.md (GST section)

#### Modify UI
→ Edit: `ui/*.py`  
→ Guide: customTkinter documentation

#### Generate PDF
→ Code: `services/pdf_generator.py`  
→ Library: ReportLab documentation

#### Troubleshoot
→ Read: USER_MANUAL.md (Troubleshooting section)  
→ Check: `logs/application.log`

---

## 📊 CODE STATISTICS

### Total Code Metrics
- **Total Python Files:** 30
- **Total Lines of Code:** ~5,000
- **Total Documentation:** ~200 pages
- **Test Coverage:** Core functions covered

### Package Breakdown
| Package | Files | Lines | Purpose |
|---------|-------|-------|---------|
| config/ | 5 | 1,200 | Configuration & setup |
| models/ | 5 | 1,600 | Data models & repositories |
| services/ | 4 | 1,400 | Business logic |
| ui/ | 5 | 1,100 | User interface |
| utils/ | 5 | 1,200 | Utilities & tools |
| tests/ | 3 | 900 | Test suites |
| Root | 6 | 500 | Entry points & scripts |

---

## 🔍 FIND IT FAST

### By Feature

**Docket Creation:**
- UI: `ui/docket_entry.py`
- Logic: `services/docket_service.py`
- Model: `models/docket.py`, `models/article.py`

**GST Calculation:**
- Rules: `config/gst_rules.py`
- Calculator: `services/gst_calculator.py`
- Tests: `tests/test_gst_calculations.py`

**PDF Generation:**
- Generator: `services/pdf_generator.py`
- Configuration: `config/app_config.py`

**Customer Management:**
- UI: `ui/customer_manager.py`
- Model: `models/customer.py`

**Machine Management:**
- UI: `ui/machine_manager.py`
- Model: `models/machine.py`

**Database:**
- Schema: `config/database.py`
- Tests: `tests/test_database.py`
- Management: `utils/database_manager.py`

**Backup:**
- Utility: `utils/backup_manager.py`

**Export:**
- Utility: `utils/data_exporter.py`

---

## 📖 READING PATHS

### Path 1: Quick Start (20 minutes)
1. README.md
2. QUICK_START.md
3. Install and run
4. Create sample data
5. Create first docket

### Path 2: User Training (2 hours)
1. QUICK_START.md
2. USER_MANUAL.md (sections 1-8)
3. Practice with sample data
4. USER_MANUAL.md (sections 9-14)
5. Create real dockets

### Path 3: Developer Onboarding (4 hours)
1. README.md
2. PROJECT_SUMMARY.md
3. DESIGN_DECISIONS.md
4. Code review: main.py → ui/ → services/ → models/
5. Run and study tests
6. Make a small modification

### Path 4: Administrator Setup (1 hour)
1. QUICK_START.md
2. USER_MANUAL.md (Backup section)
3. Install application
4. Set up automated backups
5. Practice restore
6. Review database management

---

## 🎓 LEARNING RESOURCES

### Tutorials by Topic

**GST Calculations:**
1. Read: USER_MANUAL.md (Appendix A)
2. Study: `config/gst_rules.py`
3. Run: `tests/test_gst_calculations.py`
4. Experiment: Modify rates in gst_rules.py

**Database Operations:**
1. Study: `config/database.py`
2. Study: `models/*.py`
3. Run: `tests/test_database.py`
4. Practice: Use database_manager.py tools

**UI Development:**
1. Study: `ui/main_window.py`
2. Study: `ui/docket_entry.py`
3. Reference: customTkinter documentation
4. Experiment: Add a new field

**PDF Generation:**
1. Study: `services/pdf_generator.py`
2. Reference: ReportLab documentation
3. Modify: Change colors or layout
4. Test: Generate sample PDFs

---

## 🆘 TROUBLESHOOTING GUIDE

**Problem: Can't find something**
→ Use this index
→ Check DELIVERY_MANIFEST.md
→ Search in documentation files

**Problem: Don't understand the code**
→ Read DESIGN_DECISIONS.md
→ Check docstrings in the file
→ Review related test files
→ Check USER_MANUAL.md for context

**Problem: Application won't run**
→ See USER_MANUAL.md (Troubleshooting)
→ Check logs/application.log
→ Verify installation: `python -m pip list`

**Problem: Need to modify something**
→ Find it in this index
→ Read the relevant code file
→ Check DESIGN_DECISIONS.md for context
→ Make changes carefully
→ Run tests to verify

---

## ✅ QUALITY CHECKLIST

Before deployment, verify:

- [ ] All files present (check DELIVERY_MANIFEST.md)
- [ ] Dependencies installed (requirements.txt)
- [ ] Tests passing (run_tests.py)
- [ ] Sample data works (create_sample_data.py)
- [ ] Application runs (main.py)
- [ ] PDFs generate correctly
- [ ] Backups work
- [ ] Documentation reviewed

---

## 📞 SUPPORT RESOURCES

**For Users:**
→ USER_MANUAL.md
→ QUICK_START.md
→ FAQ in USER_MANUAL.md

**For Developers:**
→ DESIGN_DECISIONS.md
→ Code comments and docstrings
→ Test files for examples

**For Administrators:**
→ Backup procedures in USER_MANUAL.md
→ Database tools: utils/database_manager.py
→ Export tools: utils/data_exporter.py

---

## 🎉 YOU HAVE EVERYTHING!

**This index is your map to:**
- 40+ files
- 5,000+ lines of code
- 200+ pages of documentation
- Complete working system

**Start your journey:**
1. Pick your role (User/Developer/Admin)
2. Follow the recommended reading path
3. Install and run the application
4. Explore the features
5. Customize as needed

**Happy Franking! 📮**

---

*Index Version: 1.0*  
*Last Updated: February 11, 2026*  
*Covers: All files in version 1.0.0*
