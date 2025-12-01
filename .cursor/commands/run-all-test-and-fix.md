# Run All Tests and Fix Failures (CV Pipeline)

## Overview
Run the full test suite for the computer vision pipeline (detection, tracking, quality, cropping, dedup) and fix failures systematically.

## Steps

### 1. **Run test suite**
   - Run all unit tests (utils, scoring, bbox ops)
   - Run integration tests (short video snippets)
   - Optional: mark GPU tests separately

```bash
# Run all tests
pytest tests/ -q

# With coverage
pytest tests/ --cov=src --cov-report=term-missing

# Specific test groups
pytest tests/unit/ -q
pytest tests/integration/ -q
pytest -q -k gpu --maxfail=1
```

### 2. **Analyze failures**
   - Categorize: logic error, threshold mismatch, nondeterminism, performance timeout
   - Check GPU/CPU specific branches
   - Identify data-dependent flakiness (random seeds, TTA)

### 3. **Fix issues systematically**
   - Start with core logic (bbox math, NMS/ensemble, association)
   - Re-run nearest scope tests (file → folder → suite)
   - Add seeds for randomness where applicable

## Common Test Failure Patterns

### Detection/Ensemble Mismatch
```bash
# Issue: Weighted-NMS thresholds too strict
# Fix: Relax IoU or confidence, verify multi-scale merge order
pytest -q tests/detection/test_ensemble_detector.py::test_weighted_nms
```

### Tracking Association Errors
```bash
# Issue: ID switches in occlusions
# Fix: Increase ReID weight, adjust motion gating, tune max_age
pytest -q tests/tracking/test_association.py
```

### Quality Scoring Instability
```bash
# Issue: Laplacian variance noisy across codecs
# Fix: Normalize per-res, clamp outliers, add min-size guard
pytest -q tests/quality/test_scoring.py
```

## Fix Process

### 1. **Isolate the Failure**
```bash
# Run specific failing test
pytest tests/path/to/test.py::test_name -q

# Run with more verbose output
pytest tests/path/to/test.py::test_name -vv -s

# Run with print statements
pytest tests/path/to/test.py::test_name -s
```

### 2. **Understand the Root Cause**
   - Read the error message carefully
   - Check fixtures/video snippets and seeds
   - Review thresholds from `config/config.yaml`
   - Confirm device (cpu/gpu) branches generate same shape outputs

### 3. **Apply Fix**
   - Fix the code (not the test, unless test is wrong)
   - Verify the fix doesn't break other tests
   - Add regression test if needed

### 4. **Verify Fix**
```bash
# Re-run the specific test
pytest tests/path/to/test.py::test_name -q

# Run related tests
pytest tests/path/to/ -v

# Run full suite
pytest tests/ -v
```

## Test Categories

### Unit Tests
- BBox/mask utilities
- NMS/ensemble utilities
- Quality scoring functions
- ReID embedding utilities

### Integration Tests
- Detection on short clips
- Tracking association across occlusions
- Crop selection end-to-end
- Dedup clustering on small sets

### Performance Tests
- Throughput on sample clips (FPS)
- GPU/CPU utilization bounds
- Memory ceiling under streaming

## Debugging Tips

### For Quality/Scoring Errors
1. Print intermediate values
2. Compare with golden images/scores
3. Check data types and precision
4. Verify weighting and normalization

### For GPU/Device Issues
1. Ensure deterministic ops or set seeds
2. Validate dtype (FP16 vs FP32) paths
3. Confirm contiguous tensors before model calls
4. Check batch sizes vs GPU memory

### For Video I/O Errors
1. Verify FFmpeg availability
2. Confirm frame order and timestamps
3. Test with raw OpenCV read vs PyAV
4. Check color space (BGR/RGB)

## Pre-Commit Test Checklist

Before committing fixes:
- [ ] All tests pass locally
- [ ] No test code modified (unless fixing test bugs)
- [ ] New tests added for new functionality
- [ ] Test coverage maintained or improved
- [ ] Performance tests still pass
- [ ] Integration tests stable on CPU-only

## Continuous Integration

After fixing tests:
```bash
# Clean cache
clean-cache

# Run all tests one more time
pytest tests/ -q

# Check coverage
pytest tests/ --cov=src --cov-report=term

# Commit fixes
git add .
git commit -m "fix: resolve test failures in [component]"
```
