# Testing Guide for Physical AI & Humanoid Robotics Book RAG System

## Overview

This guide provides instructions for testing the Physical AI & Humanoid Robotics book with its integrated RAG (Retrieval-Augmented Generation) chatbot system. The testing strategy includes unit tests, integration tests, and end-to-end tests.

## Testing Strategy

### 1. Unit Testing

Unit tests focus on individual components and functions within the system.

#### Backend Unit Tests

Backend unit tests are located in the  directory (if present) and test:

- API endpoint functionality
- Business logic in services
- Utility functions
- Data models and schemas

To run backend unit tests:



#### Frontend Unit Tests

Frontend unit tests (if present) test:
- React components
- Utility functions
- Redux/store logic (if applicable)

To run frontend unit tests:



### 2. Integration Testing

Integration tests verify that different components work together correctly.

#### API Integration Tests

Test the backend API endpoints with various inputs and scenarios:



These tests should cover:
- Document ingestion endpoints
- Chat query endpoints
- Health check endpoints
- Error handling scenarios

#### Database Integration Tests

Verify database operations work correctly:

- Document metadata storage and retrieval
- Chat session and message storage
- Ingestion log tracking

### 3. End-to-End Testing

End-to-end tests simulate real user interactions with the complete system.

#### Manual Testing Steps

1. **Frontend Loading**
   - Navigate to the Docusaurus site
   - Verify all pages load correctly
   - Check navigation works properly

2. **Chatbot Functionality**
   - Test chatbot component on various pages
   - Verify text selection integration works
   - Test different types of queries
   - Verify source attribution displays correctly

3. **Document Querying**
   - Ask questions about specific book modules
   - Verify responses are contextually relevant
   - Test with different types of questions

4. **Backend API Testing**
   - Test all API endpoints manually or with Postman
   - Verify proper error responses
   - Test rate limiting (if implemented)

#### Automated E2E Testing

If using a tool like Playwright or Cypress:



## Test Scenarios

### 1. Document Ingestion Testing

#### Test Cases:
- Ingest single documents
- Ingest multiple documents
- Ingest documents from directory
- Handle document validation errors
- Process different file types
- Verify chunking algorithms work correctly

#### Expected Results:
- Documents are properly chunked and stored
- Metadata is correctly recorded
- Vector embeddings are generated
- Error handling works for invalid documents

### 2. RAG Query Testing

#### Test Cases:
- Simple factual questions
- Complex multi-part questions
- Questions requiring cross-module knowledge
- Questions with no relevant content
- Invalid or empty queries

#### Expected Results:
- Relevant documents are retrieved
- Accurate answers are generated
- Sources are properly attributed
- Appropriate responses for unanswerable questions

### 3. Chatbot Integration Testing

#### Test Cases:
- Basic conversation flow
- Context preservation across turns
- Text selection integration
- Error handling during API failures
- Loading states and feedback

#### Expected Results:
- Conversations flow naturally
- Context is maintained
- Selected text is used as context
- Graceful error handling

### 4. Performance Testing

#### Test Cases:
- Response time under normal load
- Response time with large documents
- Concurrent user sessions
- Large query volumes

#### Expected Results:
- Responses within acceptable time limits
- System stability under load
- Proper resource usage

## Testing Tools and Frameworks

### Backend Testing
- **pytest**: Primary testing framework
- **pytest-asyncio**: For async tests
- **requests**: For API testing
- **coverage**: For code coverage analysis

### Frontend Testing
- **Jest**: JavaScript testing framework
- **React Testing Library**: For component testing
- **Cypress/Playwright**: For E2E testing

## Running Tests

### All Tests



### Specific Test Categories



## Test Data

### Sample Documents
Create sample documents for testing various scenarios:
- Short documents (under 1000 words)
- Long documents (over 10000 words)
- Documents with code examples
- Documents with complex formatting

### Test Queries
Prepare various types of queries:
- Factual questions
- Conceptual questions
- How-to questions
- Comparative questions

## Quality Gates

### Code Coverage
- Minimum 80% code coverage for backend
- Minimum 70% code coverage for frontend

### Performance Benchmarks
- API response time < 2 seconds
- Frontend page load time < 3 seconds
- Chat response time < 5 seconds

### Error Rates
- API error rate < 1%
- Failed document ingestion < 0.1%
- Invalid responses < 0.5%

## Continuous Testing

### Pre-commit Hooks
Configure pre-commit hooks to run tests before commits:

Collecting pre-commit
  Using cached pre_commit-4.5.1-py2.py3-none-any.whl.metadata (1.2 kB)
Collecting cfgv>=2.0.0 (from pre-commit)
  Downloading cfgv-3.5.0-py2.py3-none-any.whl.metadata (8.9 kB)
Collecting identify>=1.0.0 (from pre-commit)
  Using cached identify-2.6.15-py2.py3-none-any.whl.metadata (4.4 kB)
Collecting nodeenv>=0.11.1 (from pre-commit)
  Using cached nodeenv-1.10.0-py2.py3-none-any.whl.metadata (24 kB)
Requirement already satisfied: pyyaml>=5.1 in c:\users\saad communication\appdata\local\programs\python\python313\lib\site-packages (from pre-commit) (6.0.3)
Collecting virtualenv>=20.10.0 (from pre-commit)
  Using cached virtualenv-20.35.4-py3-none-any.whl.metadata (4.6 kB)
Collecting distlib<1,>=0.3.7 (from virtualenv>=20.10.0->pre-commit)
  Using cached distlib-0.4.0-py2.py3-none-any.whl.metadata (5.2 kB)
Requirement already satisfied: filelock<4,>=3.12.2 in c:\users\saad communication\appdata\local\programs\python\python313\lib\site-packages (from virtualenv>=20.10.0->pre-commit) (3.20.1)
Requirement already satisfied: platformdirs<5,>=3.9.1 in c:\users\saad communication\appdata\local\programs\python\python313\lib\site-packages (from virtualenv>=20.10.0->pre-commit) (4.5.1)
Using cached pre_commit-4.5.1-py2.py3-none-any.whl (226 kB)
Using cached cfgv-3.5.0-py2.py3-none-any.whl (7.4 kB)
Using cached identify-2.6.15-py2.py3-none-any.whl (99 kB)
Using cached nodeenv-1.10.0-py2.py3-none-any.whl (23 kB)
Downloading virtualenv-20.35.4-py3-none-any.whl (6.0 MB)
   ---------------------------------------- 6.0/6.0 MB 287.5 kB/s eta 0:00:00
Using cached distlib-0.4.0-py2.py3-none-any.whl (469 kB)
Installing collected packages: distlib, virtualenv, nodeenv, identify, cfgv, pre-commit
Successfully installed cfgv-3.5.0 distlib-0.4.0 identify-2.6.15 nodeenv-1.10.0 pre-commit-4.5.1 virtualenv-20.35.4
pre-commit installed at .git\hooks\pre-commit

### CI Pipeline
The GitHub Actions workflow should run tests on every push:



## Troubleshooting Tests

### Common Issues
1. **Environment Setup**: Ensure all environment variables are set
2. **Database Connection**: Verify database is accessible for tests
3. **API Keys**: Check that API keys are valid and have sufficient quota
4. **Network Issues**: Ensure external services are accessible

### Debugging Tips
- Use  to see print statements
- Run tests individually to isolate issues
- Check logs for detailed error information
- Use test fixtures to set up consistent test data

## Test Maintenance

### Adding New Tests
1. Follow existing test patterns
2. Use descriptive test names
3. Include proper assertions
4. Test both positive and negative cases

### Updating Tests
- Update tests when functionality changes
- Remove obsolete tests
- Refactor tests for clarity and efficiency

## Reporting

### Test Results
- Store test results in a consistent format
- Track test results over time
- Alert on test failures
- Generate test reports for stakeholders

### Metrics
- Test execution time
- Test pass/fail rates
- Code coverage percentages
- Performance metrics

