# Implementation Plan: Statement Download Fix

## Overview

This implementation plan fixes the broken statement download functionality by addressing URL routing issues with semicolon-separated parameters and enhancing account validation. The solution leverages existing PDF generation infrastructure while adding proper parameter parsing and security validation.

## Tasks

- [x] 1. Create URL parameter parsing utility
  - Implement function to parse semicolon-separated URL parameters
  - Handle malformed parameter formats gracefully
  - Extract selectedAccount parameter from URLs like `;selectedAccount=account_id`
  - _Requirements: 1.3, 6.1, 6.2, 6.3, 6.4, 6.5_

- [ ]* 1.1 Write property test for URL parameter parsing
  - **Property 1: URL Parameter Parsing Correctness**
  - **Validates: Requirements 1.3, 6.1, 6.2, 6.3, 6.4, 6.5**

- [x] 2. Fix routing for semicolon-separated URLs
  - [x] 2.1 Enhance route handler in routes.py to extract semicolon parameters
    - Modify `/retail-app/my-accounts/download-statements` route
    - Use URL parameter parser to extract selectedAccount
    - Pass account parameter to template or redirect to API
    - _Requirements: 1.1, 1.2_
  
  - [x] 2.2 Update backend route handler in backend/app/main.py
    - Ensure backend route also handles semicolon parameters
    - Maintain compatibility with existing frontend JavaScript
    - _Requirements: 1.1, 1.2, 1.4_

- [ ]* 2.3 Write unit tests for route handling
  - Test URL with semicolon parameters serves correct page
  - Test URL without parameters serves account selection page
  - _Requirements: 1.1, 1.2_

- [x] 3. Enhance account validation in API endpoint
  - [x] 3.1 Add account ownership validation to download endpoint
    - Verify account exists in database before processing
    - Verify requesting user owns the specified account
    - Return appropriate error messages for validation failures
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [ ]* 3.2 Write property test for account validation
    - **Property 2: Account Validation Security**
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**

- [x] 4. Checkpoint - Ensure routing and validation tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Enhance error handling in download endpoint
  - [x] 5.1 Improve error messages for malformed requests
    - Add clear error messages for missing/invalid account parameters
    - Implement consistent error response format
    - Add logging for debugging while keeping user messages friendly
    - _Requirements: 4.1, 4.3, 4.5_
  
  - [ ]* 5.2 Write property test for error handling
    - **Property 4: Error Handling Consistency**
    - **Validates: Requirements 4.1, 4.3, 4.5**

- [x] 6. Verify PDF generation integration
  - [x] 6.1 Test existing PDF generation with enhanced validation
    - Ensure PDF generation works with new account validation
    - Verify transaction filtering and balance calculations remain accurate
    - Test default date range behavior (12 months)
    - _Requirements: 3.1, 3.2, 3.3, 3.6_
  
  - [ ]* 6.2 Write property test for PDF generation
    - **Property 3: PDF Generation Completeness**
    - **Validates: Requirements 3.1, 3.2, 3.5, 3.6**
  
  - [ ]* 6.3 Write unit test for no transactions scenario
    - Test PDF generation when no transactions exist for date range
    - _Requirements: 4.2_

- [x] 7. Integration testing and frontend compatibility
  - [x] 7.1 Test end-to-end download flow
    - Verify frontend JavaScript can call the fixed endpoint
    - Test download triggers browser file download mechanism
    - Ensure existing loading indicators work properly
    - _Requirements: 5.2, 5.3, 5.4_
  
  - [ ]* 7.2 Write integration tests for download flow
    - Test complete flow from URL routing to PDF download
    - Test error scenarios return appropriate responses
    - _Requirements: 5.2_

- [x] 8. Final checkpoint - Ensure all functionality works
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Existing PDF generation infrastructure requires no changes
- Focus on URL parameter parsing and account validation enhancements
- Property tests validate universal correctness across input combinations
- Unit tests validate specific examples and integration points