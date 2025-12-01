# Light Review Existing Diffs (CV Pipeline)

## Overview
Quick review of existing code changes (diffs) to understand context and recent modifications before making new changes.

## Purpose
- Understand what has changed recently
- Avoid conflicts with ongoing work
- Get context for related changes
- Identify patterns or issues in recent commits

## Steps

### 1. **View Recent Changes**
   ```bash
   # View recent commits
   git log --oneline -20
   
   # View diffs in branch
   git diff main...your-branch
   
   # View diff for specific commit
   git show <commit-hash>
   ```

### 2. **Review by File Type**
   ```bash
   # Python files only
   git diff main...your-branch -- '*.py'
   
   # Config files
   git diff main...your-branch -- 'config/*.yaml'
   git diff main...your-branch -- '.env*'
   
   # Test files
   git diff main...your-branch -- 'tests/**/*.py'
   
   # Detection/Tracking modules
   git diff main...your-branch -- 'src/detection/**/*.py' 'src/tracking/**/*.py'
   ```

### 3. **Focus Areas**

#### **Critical Files**
   - [ ] Detection/ensemble logic
   - [ ] Tracking/association logic
   - [ ] Quality assessment and crop selection
   - [ ] ReID/deduplication logic
   - [ ] Configuration files
   - [ ] Video I/O utilities

#### **Documentation**
   - [ ] README updates
   - [ ] Docstring changes
   - [ ] Configuration docs
   - [ ] Plan/workflow docs

#### **Tests**
   - [ ] New test files
   - [ ] Test case changes
   - [ ] Fixture updates
   - [ ] Coverage changes
   - [ ] GPU/CPU test parity or skips

### 4. **Look For Patterns**

#### **Quality Indicators**
   - [ ] Proper type hints added
   - [ ] Docstrings updated
   - [ ] Error handling improved
   - [ ] Tests added for new code
   - [ ] Input validation for paths/videos

#### **Red Flags**
   - [ ] Hardcoded API keys/secrets
   - [ ] Untested heuristics/thresholds
   - [ ] Breaking changes not documented
   - [ ] Performance regressions (FPS/utilization)

### 5. **Quick Checklist**

#### **For Modified Files**
   - [ ] Changes follow project standards
   - [ ] No obvious bugs introduced
   - [ ] Related files updated consistently
   - [ ] No duplicate code added
   - [ ] Financial calculations verified

#### **For New Files**
   - [ ] Follows project structure
   - [ ] Has proper docstrings
   - [ ] Includes tests
   - [ ] No licensing issues
   - [ ] Handles video I/O and device edge cases

## Common Context Understanding

### Understanding Detection/Tracking Changes
When reviewing detector/tracker diffs:
- [ ] Thresholds and weights justified
- [ ] Multi-scale/ensemble logic correct
- [ ] Association parameters tuned
- [ ] Determinism addressed (seeds)

### Understanding Export/Metadata Changes
When reviewing export/metadata diffs:
- [ ] Backward compatible structure
- [ ] Metadata completeness and schema
- [ ] Large file handling and cleanup

### Understanding Quality/Dedup Changes
When reviewing quality/dedup diffs:
- [ ] Scores normalized; weights documented
- [ ] Dedup thresholds validated on samples
- [ ] Clustering runtime acceptable

## Quick Review Commands

### View Specific Changes
```bash
# Changes to specific function
git log -p --all --full-history -- '**/file.py' | grep -A 10 -B 5 "function_name"

# Changes by author
git log --author="author-name" --oneline

# Changes in date range
git log --since="2 weeks ago" --until="now"

# File change statistics
git diff main...your-branch --stat

# Changes to SSI API code
git log -p --all --full-history -- 'ssi_api/**/*.py'
```

### Focused Reviews
```bash
# Only additions
git diff main...your-branch --diff-filter=A

# Only deletions
git diff main...your-branch --diff-filter=D

# Only modifications
git diff main...your-branch --diff-filter=M

# Changes to test files
git diff main...your-branch -- 'tests/**/*.py'
```

## Review Checklist

### Quick Scan (5 minutes)
- [ ] Look at diff stats (lines changed)
- [ ] Scan commit messages for context
- [ ] Check if tests updated
- [ ] Spot obvious issues
- [ ] Check for hardcoded credentials

### Medium Review (15 minutes)
- [ ] Read through key changes
- [ ] Understand purpose of changes
- [ ] Check error handling
- [ ] Verify test coverage
- [ ] Review financial calculation changes
- [ ] Check API integration changes

### Deep Review (30+ minutes)
- [ ] Understand business logic changes
- [ ] Review edge cases in market data
- [ ] Consider performance implications
- [ ] Check for security issues
- [ ] Verify Wyckoff/VSA algorithm changes
- [ ] Review data validation logic

## Common Questions to Answer

1. **What is the purpose of these changes?**
   - Check commit messages
   - Look for related issues/PRs
   - Ask original author if unclear

2. **Are there any risks?**
   - Breaking changes?
   - Performance impact on large datasets?
   - Security concerns with API credentials?
   - Accuracy impact on analysis calculations?

3. **Is testing adequate?**
   - Tests added?
   - Edge cases covered (missing data, API failures)?
   - Integration tests pass?
   - Financial calculation tests verified?

4. **Are related files consistent?**
   - Config files updated?
   - Documentation updated?
   - Database migrations included?
   - API client changes reflected in all usage?

5. **Are financial calculations correct?**
   - Volume calculations verified?
   - Spread analysis logic sound?
   - Wyckoff phase detection accurate?

## Using Diff Tools

### VS Code / Cursor
```bash
# Open in editor
git diff main...your-branch

# View specific file
code -d main..your-branch src/modules/example.py
```

### Command Line
```bash
# Side-by-side diff
git diff --color-words main...your-branch

# Unified diff with context
git diff -U 3 main...your-branch
```

## Notes Template

```markdown
# Diff Review Notes

## Files Changed
- [File 1]: [Brief summary]
- [File 2]: [Brief summary]

## Key Changes
1. [Change 1]
2. [Change 2]

## Concerns
- [Concern 1]
- [Concern 2]

## Questions
- [Question 1]
- [Question 2]

## Action Items
- [ ] [Item 1]
- [ ] [Item 2]
```
