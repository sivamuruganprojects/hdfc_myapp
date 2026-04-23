# Design Document

## Overview

The statement download functionality fix addresses a critical routing issue where the URL `/retail-app/my-accounts/download-statements;selectedAccount={account_id}` returns "resource not found". The system already has robust PDF generation capabilities and a working API endpoint, but the frontend routing doesn't handle semicolon-separated parameters correctly. This design implements proper URL parameter parsing, account validation, and seamless integration with existing PDF generation infrastructure.

## Architecture

The fix follows a layered architecture approach:

1. **Routing Layer**: Enhanced FastAPI routes that handle semicolon-separated URL parameters
2. **Validation Layer**: Account ownership and permission validation
3. **Service Layer**: Existing PDF generation service (no changes needed)
4. **Data Layer**: Existing database models and queries (no changes needed)

The solution leverages the existing `/api/transactions/download-statement-pdf` endpoint which already has comprehensive PDF generation logic, focusing only on fixing the routing and parameter parsing issues.

## Components and Interfaces

### URL Parameter Parser

**Purpose**: Extract and validate account parameters from semicolon-separated URLs
**Location**: New utility function in routing layer
**Interface**:
```python
def parse_semicolon_params(url_path: str) -> dict[str, str]
    """Parse semicolon-separated parameters from URL path"""
    # Returns: {"selectedAccount": "account_id", ...}
```

### Enhanced Route Handler

**Purpose**: Handle the problematic URL pattern with proper parameter extraction
**Location**: Modified route in `routes.py` or `backend/app/main.py`
**Interface**:
```python
@router.get("/retail-app/my-accounts/download-statements")
async def serve_retail_statements(request: Request) -> FileResponse
    """Enhanced handler that extracts semicolon parameters"""
```

### Account Validation Service

**Purpose**: Validate account access and ownership (enhancement to existing logic)
**Location**: Enhancement to existing API endpoint
**Interface**:
```python
def validate_account_access(customer_id: str, account_id: str, db: Session) -> bool
    """Validate user can access the specified account"""
```

## Data Models

The existing data models are sufficient and require no changes:

- **User**: Contains customer authentication and profile data
- **Account**: Links customers to their bank accounts with ownership validation
- **Transaction**: Provides transaction history for PDF generation

The relationship `Account.customer_id -> User.customer_id` provides the necessary ownership validation.

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Analysis

Before defining properties, I need to analyze which acceptance criteria are testable:

### Correctness Properties

Based on the prework analysis and property reflection, the following properties validate the system's correctness:

**Property 1: URL Parameter Parsing Correctness**
*For any* URL containing semicolon-separated parameters, parsing should correctly extract all parameter key-value pairs and handle malformed input gracefully
**Validates: Requirements 1.3, 6.1, 6.2, 6.3, 6.4, 6.5**

**Property 2: Account Validation Security**
*For any* account ID and user combination, the validation system should correctly verify account existence, ownership, and return appropriate responses for valid and invalid cases
**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**

**Property 3: PDF Generation Completeness**
*For any* valid account and date range, PDF generation should include all transactions within the range, calculate accurate balances, and return proper download headers
**Validates: Requirements 3.1, 3.2, 3.5, 3.6**

**Property 4: Error Handling Consistency**
*For any* error condition (malformed input, generation failure, etc.), the system should return appropriate error responses with user-friendly messages and log details for debugging
**Validates: Requirements 4.1, 4.3, 4.5**

**Property 5: URL Routing Compatibility**
*For any* statement download URL (with or without parameters), the routing system should serve the correct page and maintain compatibility with existing frontend code
**Validates: Requirements 1.1, 1.2, 5.2**

## Error Handling

The system implements comprehensive error handling at multiple levels:

### URL Parameter Errors
- Malformed semicolon parameters → Clear format explanation
- Missing account parameter → Graceful fallback to account selection page
- Invalid account ID format → Validation error with format requirements

### Account Validation Errors  
- Non-existent account → "Account not found" with account ID
- Unauthorized access → "Access denied" without revealing account details
- Database connectivity → Generic service error (security)

### PDF Generation Errors
- No transactions found → Generate PDF with "no transactions" message
- PDF creation failure → Technical error with reference ID for support
- File system errors → Service unavailable with retry suggestion

### Response Format
All errors follow consistent JSON structure:
```json
{
  "error": "user_friendly_message",
  "code": "ERROR_CODE",
  "details": "technical_details_for_logging"
}
```

## Testing Strategy

The testing approach combines unit tests for specific scenarios with property-based tests for comprehensive coverage:

### Unit Testing Focus
- Specific URL format examples (with/without parameters)
- Edge cases: empty transaction periods, malformed account IDs
- Integration points: route → API → PDF generation flow
- Error scenarios: database failures, invalid permissions

### Property-Based Testing Focus
- URL parameter parsing across all valid semicolon formats (100+ iterations)
- Account validation across all user-account combinations (100+ iterations)  
- PDF generation across all transaction sets and date ranges (100+ iterations)
- Error handling across all failure modes (100+ iterations)

### Property Test Configuration
- Minimum 100 iterations per property test due to randomization
- Each test tagged with: **Feature: statement-download-fix, Property {number}: {description}**
- Property tests validate universal correctness across input space
- Unit tests validate specific examples and integration behavior

### Test Library Selection
For Python/FastAPI: Use **Hypothesis** for property-based testing
- Excellent FastAPI integration for HTTP endpoint testing
- Rich generators for URLs, account IDs, date ranges
- Automatic shrinking for minimal failing examples
- Built-in support for database fixtures and mocking