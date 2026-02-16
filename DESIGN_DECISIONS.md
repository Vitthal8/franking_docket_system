# Design Decisions & Architecture

## System Architecture

### 1. Layered Architecture

The application follows a clean layered architecture to ensure maintainability and scalability:

```
┌─────────────────────────────────────┐
│   Presentation Layer (UI)           │
│   - customTkinter Components        │
│   - User Input Validation           │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   Business Logic Layer (Services)   │
│   - DocketService                   │
│   - GSTCalculator                   │
│   - PDFGenerator                    │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   Data Access Layer (Models)        │
│   - Repositories                    │
│   - Domain Models                   │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   Data Layer (Database)             │
│   - SQLite Database                 │
│   - Schema Management               │
└─────────────────────────────────────┘
```

**Benefits:**
- Clear separation of concerns
- Easy to test individual layers
- Simple to modify business rules without touching UI
- Straightforward migration to web architecture

---

## 2. Database Design

### Schema Decisions

**Normalization to 3NF:**
- Eliminates data redundancy
- Ensures data integrity through foreign keys
- Optimizes for consistency over read performance (acceptable for desktop app)

**Key Tables:**

1. **customers** - Customer master data
   - Soft delete support (is_active flag)
   - Audit columns (created_at, updated_at)

2. **franking_machines** - Machine registry
   - Unique machine codes
   - Tracks credit balance and last docket number
   - License information for compliance

3. **dockets** - Main transaction records
   - Unique docket numbers per machine/date
   - Denormalized totals for performance (calculated and stored)
   - Links to customer and machine

4. **docket_articles** - Line items
   - Full GST breakdown per article
   - Cascade delete on docket deletion
   - Separate fields for each GST component

5. **daily_summary** - Aggregated daily statistics
   - Pre-calculated for reporting performance
   - Updated via triggers or service layer

**Why SQLite:**
- Zero-configuration embedded database
- Perfect for desktop applications
- ACID compliance
- Portable single-file database
- Easy backup (copy file)
- Future: Can migrate to PostgreSQL with minimal code changes

---

## 3. GST Calculation Logic

### Rate-Based Rules System

**Design Pattern:** Strategy Pattern + Configuration

```python
class GSTRules:
    RATE_RULES = {
        Decimal('2.50'): {'gst_applicable': False, ...},
        Decimal('6.00'): {'gst_applicable': True, 'gst_included': True, ...},
        ...
    }
```

**Why Configuration-Driven:**
1. **Easy Updates:** GST rates/rules can change - just update config
2. **No Code Changes:** Business users can modify rates
3. **Testable:** Each rule independently verifiable
4. **Maintainable:** Central location for all rate logic

### Reverse GST Calculation

For rates with **GST Included** (e.g., ₹6.00, ₹22.42):

```
Formula: Taxable Value = Rate / (1 + GST%/100)

Example: ₹22.42 with 18% GST
Taxable = 22.42 / 1.18 = ₹19.00
GST = 22.42 - 19.00 = ₹3.42
CGST = ₹1.71, SGST = ₹1.71
```

### Rounding Strategy

**Indian GST Compliance:**
- Use Decimal type for precision
- ROUND_HALF_UP (banker's rounding)
- Round to 2 decimal places
- Track round-off separately for transparency

```python
def _round_amount(amount: Decimal) -> Decimal:
    return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
```

**Round-off Field:**
- Captures difference between calculated and actual GST
- Ensures total matches credit meter franking amount
- Transparent in reports

---

## 4. Business Logic Layer

### DocketService - Transaction Orchestration

**Responsibilities:**
1. Coordinate docket creation across multiple repositories
2. Enforce business rules and validations
3. Manage database transactions
4. Calculate and aggregate totals
5. Update related entities (daily summary)

**Why Service Layer:**
- Keeps controllers (UI) thin
- Reusable logic across different UIs (desktop, web, API)
- Centralized transaction management
- Clear testing boundaries

### Transaction Management

```python
def create_docket(...):
    db.begin_transaction()
    try:
        # Create docket
        # Create articles
        # Update summary
        db.commit()
    except:
        db.rollback()
        raise
```

**Benefits:**
- Atomicity: All-or-nothing operations
- Consistency: Data integrity maintained
- Isolation: No partial states visible
- Durability: Committed data persists

---

## 5. UI Design (customTkinter)

### Why customTkinter

1. **Modern Look:** Native-feeling modern UI
2. **Cross-Platform:** Works on Windows, macOS, Linux
3. **Python-Native:** No external dependencies beyond pip
4. **Lightweight:** Fast startup, low memory
5. **Customizable:** Easy theming and styling

### Component Architecture

**MainWindow** - Application shell
- Sidebar navigation
- Content area (pluggable views)
- Global state management

**DocketEntryForm** - Complex form with dynamic rows
- Event-driven calculations
- Real-time validation
- Dynamic row addition/removal

**Repository Pattern in UI:**
- UI components receive repositories
- No direct database access from UI
- Clean dependency injection

### Dynamic Article Grid

**Challenge:** Variable number of article rows per docket

**Solution:** Dynamic row management
```python
self.article_rows = []  # Track row widgets

def add_article_row():
    # Create widgets
    # Store references
    # Bind events
    self.article_rows.append(row_data)

def remove_article_row(row):
    # Destroy widgets
    # Remove from list
```

**Benefits:**
- Unlimited articles per docket
- Clean UI state management
- Efficient calculations (only changed rows)

---

## 6. PDF Generation

### ReportLab Choice

**Why ReportLab:**
- Mature, stable library
- Precise layout control
- Professional output
- Table support
- Rich formatting

### PDF Structure

1. **Header** - India Post branding, title
2. **Docket Info** - Number, date, daily count
3. **Parties** - Customer and machine details (side-by-side)
4. **Credit Meters** - Before/After/Franking amount
5. **Articles Table** - Detailed breakdown with all GST fields
6. **GST Summary** - Aggregate CGST, SGST, round-off
7. **Totals** - Grand total and article count
8. **Footer** - Signatures, generation timestamp

### Styling Decisions

- **Colors:** India Post theme (blues, greens)
- **Fonts:** Helvetica (universal, professional)
- **Layout:** A4 portrait (Indian standard)
- **Margins:** Adequate for binding/filing
- **Tables:** Alternating row colors for readability
- **Headers:** Bold with background colors

---

## 7. Validation Strategy

### Multi-Level Validation

1. **Model Level** (Domain)
   ```python
   def validate(self) -> tuple[bool, str]:
       if not self.customer_name:
           return False, "Name required"
   ```

2. **Service Level** (Business Rules)
   ```python
   # Credit meter validation
   # Franking amount matching
   # Article data completeness
   ```

3. **UI Level** (User Experience)
   ```python
   # Real-time feedback
   # Format hints
   # Error highlighting
   ```

**Benefits:**
- Defense in depth
- Clear error messages
- Early failure detection
- Better UX

---

## 8. Modularity & Extensibility

### Configuration-Based Design

**GST Rules:**
- External configuration file
- Easy to modify without code changes
- Version control for rule changes

**Database Schema:**
- Migration-ready design
- Soft deletes for audit
- Extensible with new fields

### Future-Ready Features

1. **Multi-User Support:**
   - Add users table
   - Authentication layer
   - Role-based access control

2. **Web Migration:**
   - Services are framework-agnostic
   - RESTful API layer can wrap services
   - React/Vue frontend can use same business logic

3. **Cloud Database:**
   - Repository pattern allows easy DB swapping
   - Change from SQLite to PostgreSQL
   - Minimal code changes

4. **Advanced Features:**
   - QR codes on dockets (add library)
   - Email delivery (add SMTP service)
   - Barcode scanning (add scanner library)
   - Advanced analytics (add reporting service)

---

## 9. Error Handling

### Exception Strategy

```python
try:
    # Operation
    success, message, result = service.create(...)
except ValidationError:
    # User-friendly message
except DatabaseError:
    # Rollback, log, inform user
except Exception:
    # Catch-all, safe state
```

**Principles:**
- Never crash the application
- Always provide user feedback
- Log errors for debugging
- Maintain data integrity

---

## 10. Performance Considerations

### Database Indexes

```sql
CREATE INDEX idx_dockets_date ON dockets(docket_date);
CREATE INDEX idx_dockets_customer ON dockets(customer_id);
```

**Why:**
- Fast date-based queries
- Quick customer history lookups
- Efficient reporting

### Calculation Optimization

- **Decimal Type:** Precise but slower than float
- **Trade-off:** Accuracy > Speed for financial data
- **Caching:** Store calculated totals in docket table
- **Lazy Loading:** Don't load articles for list views

### UI Performance

- **Scrollable Frames:** Handle large data sets
- **Lazy Rendering:** Only render visible items
- **Debounced Calculations:** Wait for user input pause
- **Background Tasks:** PDF generation can be async

---

## 11. Security & Compliance

### Data Security

- **Local Storage:** SQLite file (single-user security)
- **Future:** Encryption at rest
- **Backup:** Regular automated backups

### GST Compliance

- **Accurate Calculations:** Verified against GST rules
- **Audit Trail:** Timestamps on all records
- **Immutable Records:** Dockets shouldn't be edited (create new)
- **Round-off Transparency:** Shown separately in reports

### License Tracking

- **Machine Licenses:** Stored and displayed
- **Compliance Info:** Available in PDF reports
- **Renewal Tracking:** (Future feature)

---

## 12. Testing Strategy

### Unit Tests (Recommended)

```python
# Test GST calculations
def test_gst_calculation_inclusive():
    result = GSTRules.calculate_gst_breakdown(22.42, 10)
    assert result['total_gst'] == expected_gst

# Test validations
def test_credit_meter_validation():
    is_valid, msg = Validators.validate_credit_meters(100, 150)
    assert not is_valid
```

### Integration Tests

- Test full docket creation flow
- Verify database transactions
- Check PDF generation

### Manual Testing Checklist

- Create docket with all rate types
- Test article addition/removal
- Verify GST calculations
- Check PDF output
- Test customer/machine CRUD
- Verify daily counts

---

## 13. Documentation

### Code Documentation

- **Docstrings:** Every class and method
- **Type Hints:** Function signatures
- **Comments:** Complex logic explanation
- **README:** User-facing documentation

### User Documentation

- **Quick Start Guide:** Get started in 5 minutes
- **User Manual:** Comprehensive feature guide
- **Troubleshooting:** Common issues and solutions
- **GST Guide:** Understand rate rules

---

## Summary

This application is designed with:

✅ **Maintainability** - Clean architecture, separation of concerns
✅ **Scalability** - Ready to grow to multi-user, web-based
✅ **Reliability** - Transaction management, error handling
✅ **Compliance** - Accurate GST calculations, audit trails
✅ **Usability** - Modern UI, intuitive workflow
✅ **Testability** - Layered design, dependency injection
✅ **Performance** - Indexed queries, efficient calculations
✅ **Extensibility** - Configuration-based, modular design

**Production-Ready Features:**
- Professional PDF output
- Comprehensive validation
- Error recovery
- Data integrity
- Audit logging
- User-friendly UI
