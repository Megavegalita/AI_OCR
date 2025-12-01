# Code Review Checklist (Face Recognition System)

## Overview
Checklist for reviewing Face Recognition System code (enrollment, recognition, TTS, face detection, liveness) for accuracy, performance, and maintainability.

## Pre-Review Checklist

### 1. **Environment Setup**
   - [ ] Latest code pulled from target branch
   - [ ] Dependencies installed (`pip install -r requirements-dev.txt`)
   - [ ] Tests pass on clean branch (`run-tests`)
   - [ ] No linting errors (`run-linting`)

### 2. **Documentation Review**
   - [ ] Read PR description thoroughly
   - [ ] Review related tickets/issues
   - [ ] Check test plan and acceptance criteria
   - [ ] Understand system context and metrics (recognition accuracy, TTS latency, enrollment success rate)

## Code Review Checklist

### Code Quality

#### **Structure & Organization**
- [ ] Code follows project structure standards (`docs/standards/project_structure.md`)
- [ ] Logical organization and clear separation of concerns
- [ ] No unnecessary complexity or over-engineering
- [ ] Proper module and file naming
- [ ] Model code separated from I/O and configs
- [ ] Deterministic seeds isolated and configurable

#### **Style & Formatting**
- [ ] Follows PEP 8 style guide
- [ ] Consistent indentation (4 spaces)
- [ ] Line length within limits (< 100 chars)
- [ ] Proper spacing and formatting (`format-code` check)

#### **Type Hints & Documentation**
- [ ] All function parameters have type hints
- [ ] Return types are annotated
- [ ] Google-style docstrings for public functions
- [ ] Docstrings include Args, Returns, and Raises sections
- [ ] Non-trivial heuristics (quality scoring/thresholds) explained

#### **Code Clarity**
- [ ] Meaningful variable and function names
- [ ] Clear logic flow
- [ ] No magic numbers (use constants)
- [ ] Comments explain 'why', not 'what'
- [ ] Device/dtype handling explicit (cpu/mps, fp16/fp32 for Mac M4 Pro)

### Best Practices

#### **Error Handling**
- [ ] No bare `except:` clauses
- [ ] Specific exception types caught
- [ ] Proper error messages
- [ ] Logging added where appropriate
- [ ] Graceful degradation for failures
- [ ] Camera/stream failures handled (missing devices, connection errors)
- [ ] Model load failures produce clear messages (TTS, face models)
- [ ] Database connection failures handled gracefully

#### **Security**
- [ ] No hardcoded secrets or API credentials
- [ ] Input validation on all user inputs
- [ ] Parameterized queries (no SQL injection risk)
- [ ] Sanitized file paths
- [ ] Security check passed (`security-check`)
- [ ] Safe temp directories and cleanup for exported artifacts

#### **Performance**
- [ ] Efficient algorithms and data structures
- [ ] No unnecessary database queries (use connection pooling)
- [ ] Async/await used for I/O operations
- [ ] Minimal CPU-MPS sync points
- [ ] Streaming for video/camera feeds
- [ ] Proper caching for TTS audio and face embeddings
- [ ] Model lazy loading to reduce startup time
- [ ] Recognition latency < 2s requirement met

### Testing

#### **Test Coverage**
- [ ] Unit tests for new functions
- [ ] Integration tests for new features
- [ ] Edge cases and error conditions tested
- [ ] Test coverage maintained (>80%)
- [ ] MPS-optional tests can run on CPU
- [ ] Tests work on both Mac M4 Pro and other platforms

#### **Test Quality**
- [ ] Tests are independent and isolated
- [ ] Proper use of fixtures and mocking
- [ ] Clear test names describing what they test
- [ ] No flaky or slow tests
- [ ] Video clip fixtures small but representative

### External Services / Assets

#### **Weights / Models**
- [ ] Model weights versioned and documented (face models, TTS model)
- [ ] Fallback paths if weights missing
- [ ] Hash or size checks optional
- [ ] Model loading with proper device selection (MPS/CPU)

#### **Camera/Stream I/O**
- [ ] Camera device validation
- [ ] Graceful handling of stream interruptions
- [ ] Frame format conversion consistent (RGB/BGR)
- [ ] Proper cleanup of camera resources

### Project-Specific Concerns

#### **Face Recognition Pipeline**
- [ ] Face detection accuracy acceptable (precision/recall)
- [ ] Recognition accuracy acceptable (TAR > 99%, FAR < 0.1%)
- [ ] Liveness detection rationale documented
- [ ] Mask recognition accuracy > 95%
- [ ] Vector similarity search thresholds justified (cosine similarity)
- [ ] TTS quality acceptable (natural Vietnamese speech)

#### **Config Management**
- [ ] Config updates backward compatible
- [ ] Sensible defaults for batch sizes/thresholds
- [ ] Device selection (cpu/mps) respected for Mac M4 Pro
- [ ] Fallback to CPU if MPS unavailable

#### **Async/Resource Management**
- [ ] Async operations properly awaited
- [ ] Database connections pooled and closed
- [ ] Model memory managed (lazy loading, cleanup)
- [ ] No obvious memory leaks
- [ ] Proper cleanup of camera/stream resources

## Reviewer Actions

### 1. **Initial Review**
   ```bash
   # Check out the branch
   git fetch origin
   git checkout feature-branch-name
   
   # Run automated checks
   code-quality-check
   run-tests
   security-check
   ```

### 2. **Provide Feedback**
   - Use inline comments for specific issues
   - Add PR-level comments for broader concerns
   - Mark as Request Changes for blocking issues
   - Approve when satisfied

### 3. **Code-Approved Checklist**
   - [ ] All automated checks pass
   - [ ] Manual review completed
   - [ ] Tests added/updated as needed
   - [ ] Documentation updated
   - [ ] No blocking issues remain
   - [ ] Determinism/seeds addressed where needed
   - [ ] Config updated and documented
   - [ ] LGTM (Looks Good To Me) from reviewer

## Common Issues to Watch For

### Security Red Flags
- [ ] SQL injection risks
- [ ] Path traversal vulnerabilities
- [ ] Exposed secrets or API credentials
- [ ] Inadequate input validation
- [ ] Unsafe temp file handling

### Performance Red Flags
- [ ] N+1 query problems (database queries in loops)
- [ ] Inefficient loops or algorithms
- [ ] Excessive CPU-MPS synchronization
- [ ] Frame copies / conversions repeated
- [ ] Not caching TTS audio for repeated phrases
- [ ] Not using async/await for I/O operations
- [ ] Unbounded memory growth (model loading, cache)

### Python-Specific Red Flags
- [ ] Mutable default arguments
- [ ] Improper exception handling
- [ ] Missing `__init__.py` files
- [ ] Circular imports
- [ ] Resource leaks (database connections, API sessions)

### Face Recognition Heuristic Red Flags
- [ ] Magic thresholds without justification (similarity scores, confidence)
- [ ] No tests for face detection/recognition utilities
- [ ] Device-specific branches (MPS/CPU) not covered by tests
- [ ] TTS caching strategy not implemented
- [ ] No error handling for model inference failures

## Domain-Specific Review Points

### Face Detection
- [ ] Detection confidence thresholds reasonable
- [ ] Face size and quality checks implemented
- [ ] Multiple faces handling correct

### Face Recognition
- [ ] Similarity threshold justified (cosine similarity)
- [ ] Vector search in Qdrant optimized
- [ ] Metadata retrieval efficient

### Liveness Detection
- [ ] Anti-spoofing thresholds reasonable
- [ ] Liveness check integrated properly in pipeline
- [ ] False positive/negative rates acceptable

### TTS Integration
- [ ] TTS caching implemented for common phrases
- [ ] Audio format consistent (WAV, 24kHz)
- [ ] Error handling for TTS generation failures
- [ ] MPS/CPU fallback working correctly

## Post-Review

### **After Approval**
- [ ] Merge conflicts resolved if any
- [ ] Final CI/CD checks pass
- [ ] Ready for merge

### **After Merge**
- [ ] Close related tickets
- [ ] Update documentation if needed
- [ ] Monitor for issues in production
 - [ ] Verify pipeline accuracy on new videos

## API Integration Verification

When reviewing API code:
1. Verify authentication handling (if implemented)
2. Check rate limiting implementation
3. Verify error handling and status codes
4. Check request/response validation (Pydantic models)
5. Verify caching strategy (TTS audio, face embeddings)
6. Test timeout handling
7. Verify CORS configuration for frontend

## Database Integration Verification

When reviewing database code:
1. Verify connection pooling
2. Check transaction handling
3. Verify query optimization (indexes)
4. Check error handling for connection failures
5. Verify data validation before insert/update
6. Test vector search performance in Qdrant
