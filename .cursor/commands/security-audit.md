# Security Audit (Computer Vision Pipeline)

## Overview
Security audit checklist for a local/offline computer vision pipeline (video I/O, model weights, GPU execution), focusing on safe file handling, dependency risks, and runtime safeguards.

## Pre-Audit Setup

### 1. **Install Security Tools**
   ```bash
   # Install security scanning tools (if not already installed)
   pip install bandit safety detect-secrets pip-audit ruff
   
   # Verify installation
   which bandit
   which safety
   which detect-secrets
   ```

### 2. **Run Initial Scans**
   ```bash
   # Bandit security scan
   bandit -r src -f json -o bandit-report.json || true
   
   # Dependency vulnerability check
   pip-audit || true
   
   # Detect secrets in codebase
   detect-secrets scan src/ docs/plan/ || true
   ```

## Security Audit Checklist

### 1. **Secrets & Credentials** 🚨 CRITICAL

#### Checklist
   - [ ] No hardcoded tokens/keys in code
   - [ ] No credentials in git history
   - [ ] Environment variables used for sensitive data
   - [ ] Secrets stored securely (not in codebase)
   - [ ] No plaintext credentials in config files
   - [ ] Model registry/weights URLs (if any) not exposed unnecessarily

#### Commands
   ```bash
   # Search for hardcoded secrets
   grep -r "password\|secret\|api_key\|token\|AWS\|GCP\|AZURE" src/ --exclude-dir=__pycache__
   
   # Check git history for secrets
   git log --all -S "API_KEY" -- .
   git log --all -S "password" -- .
   
   # Use detect-secrets
   detect-secrets scan src/ docs/plan/
   
   # Check for API keys in environment files
   grep -r "API_KEY\|SECRET" .env* 2>/dev/null || echo "No .env files found"
   ```

#### Fix
   - Move secrets to environment variables
   - Use `.env` file (not committed, add to .gitignore)
   - Use secret management services
   - Never log API credentials or tokens

### 2. **Input Validation (Paths/Video)** 🚨 CRITICAL

#### Checklist
   - [ ] All user inputs validated
   - [ ] Video paths validated
   - [ ] Command injection prevented
   - [ ] Path traversal prevented
   - [ ] Type checking on all inputs
   - [ ] Resolution/FPS constraints checked

#### Areas to Check
   ```bash
   # Search for shell commands
   grep -r "os.system\|subprocess.call" src/
   
   # Search for file operations
   grep -r "open\|Path" src/
   
   # Check file operations
   grep -r "open\|Path\(" src/
   ```

#### Best Practices
   ```python
   # ✅ Good: Path validation
   from pathlib import Path
   def validate_video_path(p: str) -> Path:
       path = Path(p).resolve()
       if not path.exists() or path.suffix.lower() not in {'.mp4', '.avi', '.mov'}:
           raise ValueError('Invalid video path')
       return path
   ```

### 3. **SSI API Security** 🚨 CRITICAL

#### Checklist
   - [ ] API credentials stored securely
   - [ ] Authentication tokens not exposed in logs
   - [ ] Rate limiting respected
   - [ ] HTTPS/TLS used for all API calls
   - [ ] Certificate validation enabled
   - [ ] Timeout settings configured
   - [ ] Error handling doesn't expose credentials
   - [ ] API responses validated

#### Review API Integration
   ```bash
   # Check SSI API client code
   find ssi_api/ -name "*.py" -exec grep -l "requests\|httpx\|api_key" {} \;
   
   # Check for hardcoded endpoints
   grep -r "https://api.ssi" ssi_api/
   ```

#### Best Practices
   ```python
   # ✅ Good: Secure API client
   import os
   from requests import Session
   
   class SSIAPIClient:
       def __init__(self):
           self.api_key = os.getenv("SSI_API_KEY")
           self.api_secret = os.getenv("SSI_API_SECRET")
           self.session = Session()
           self.timeout = 30
       
       def authenticate(self):
           # Don't log credentials
           response = self.session.post(
               url,
               json={"api_key": self.api_key},
               timeout=self.timeout,
               verify=True  # SSL verification
           )
           return response.json()
   
   # ❌ Bad: Hardcoded credentials
   api_key = "sk_live_abc123..."
   ```

### 4. **Database Security** 🔴 HIGH

#### Checklist
   - [ ] SQL injection protection
   - [ ] Connection pooling secure
   - [ ] Database credentials encrypted
   - [ ] Least privilege access
   - [ ] Prepared statements used
   - [ ] No dynamic SQL from user input
   - [ ] Financial data integrity maintained
   - [ ] Transaction isolation proper

#### Review Code
   ```bash
   # Check database connection handling
   # Look in: config/database.json and src/modules/database/
   
   # Check for SQL injection risks
   grep -r "%.format\|f'\|%s.*%" src/
   ```

### 5. **Financial Data Security** 🔴 HIGH

#### Checklist
   - [ ] Market data access controlled
   - [ ] No unauthorized data modification
   - [ ] Data validation for calculations
   - [ ] Audit logging for data changes
   - [ ] Backup and recovery procedures
   - [ ] Data encryption at rest (if sensitive)

#### Review Data Handling
   ```bash
   # Check data processing code
   grep -r "market_data\|ohlcv\|volume" src/
   
   # Check for data modification
   grep -r "UPDATE\|INSERT\|DELETE" src/
   ```

### 6. **Error Handling & Logging** 🟡 MEDIUM

#### Checklist
   - [ ] No sensitive data in error messages
   - [ ] No stack traces exposed to users
   - [ ] Proper exception handling
   - [ ] Logging doesn't expose secrets
   - [ ] Error messages don't reveal system internals
   - [ ] SSI API errors don't expose credentials
   - [ ] Financial calculation errors logged appropriately

#### Review
   ```python
   # ✅ Good: Sanitized error message
   logger.error("SSI API connection failed")
   
   # ❌ Bad: Exposes internals
   logger.error(f"SSI API failed: {api_key} {endpoint}")
   
   # ✅ Good: Safe exception handling
   try:
       result = fetch_market_data(symbol)
   except SSIAPIError as e:
       logger.error(f"API request failed for {symbol}: {e.status_code}")
       raise DataFetchError("Unable to fetch market data")
   ```

### 7. **Network Security** 🟡 MEDIUM

#### Checklist
   - [ ] HTTPS/TLS used for all external connections
   - [ ] Certificate validation enabled
   - [ ] Timeout settings configured
   - [ ] Connection pooling secure
   - [ ] No unencrypted data transmission
   - [ ] SSI API calls use HTTPS

#### Review API Connections
   ```bash
   # Check SSI API connection handling
   grep -r "https://\|http://" ssi_api/
   grep -r "urllib\|requests\|httpx" ssi_api/
   ```

#### Best Practices
   ```python
   # ✅ Good: Secure HTTP client
   import requests
   
   response = requests.get(
       url,
       timeout=30,
       verify=True,  # SSL verification
       headers={"Authorization": f"Bearer {token}"}
   )
   
   # ❌ Bad: No SSL verification
   response = requests.get(url, verify=False)
   ```

### 8. **File Operations** 🟡 MEDIUM

#### Checklist
   - [ ] File uploads validated and sanitized
   - [ ] File size limits enforced
   - [ ] File type validation
   - [ ] Path traversal prevented
   - [ ] Temporary files cleaned up
   - [ ] CSV/Excel file validation for market data imports

#### Check
   ```python
   # ✅ Good: Validated file upload
   ALLOWED_EXTENSIONS = {'.csv', '.xlsx', '.json'}
   if not Path(uploaded_file).suffix.lower() in ALLOWED_EXTENSIONS:
       raise ValueError("Invalid file type")
   
   # ✅ Good: Path sanitization
   safe_path = Path('/safe/dir') / secure_filename(uploaded_filename)
   ```

### 9. **Configuration Security** 🟡 MEDIUM

#### Checklist
   - [ ] No secrets in config files
   - [ ] Config files not in public repo (if contains secrets)
   - [ ] Environment-specific configs
   - [ ] Default configs secure
   - [ ] .env file in .gitignore

#### Review
   ```bash
   # Check config files
   cat config/database.json | grep -i password
   # Should not contain plaintext passwords
   
   # Check for hardcoded secrets
   grep -r "password\|secret\|key" config/ --exclude-dir=__pycache__
   
   # Verify .gitignore includes .env
   grep -q "^\.env$" .gitignore && echo ".env in .gitignore" || echo "WARNING: .env not in .gitignore"
   ```

### 10. **Dependencies** 🔴 HIGH

#### Checklist
   - [ ] All dependencies up to date
   - [ ] No known vulnerabilities (CVE)
   - [ ] Minimal dependency footprint
   - [ ] Trusted sources only
   - [ ] Financial libraries verified (pandas, numpy)

#### Commands
   ```bash
   # Check for vulnerabilities
   check-dependencies
   safety check
   pip-audit
   
   # List outdated packages
   pip list --outdated
   
   # Check for security advisories
   pip-audit --desc
   ```

### 11. **Data Processing Security** 🟡 MEDIUM

#### Checklist
   - [ ] Market data validation before processing
   - [ ] Large dataset processing doesn't exhaust memory
   - [ ] Resource cleanup after processing
   - [ ] No buffer overflows
   - [ ] Input data sanitization

#### Review Data Processing Code
   ```bash
   # Check data processing
   grep -r "pd.read_csv\|pd.DataFrame\|np.array" src/
   
   # Look for resource cleanup
   grep -r "close\|release\|cleanup" src/
   ```

## Automated Security Scans

### 1. **Run Security Checks**
   ```bash
   # Comprehensive security audit
   security-audit
   
   # Or manually run each:
   security-check          # Bandit scan
   check-dependencies      # Safety check
   detect-secrets scan src/ ssi_api/  # Secret detection
   pip-audit               # Dependency audit
   
   # Additional scans
   bandit -r src/ ssi_api/ -f json -o bandit-report.json
   safety check --json
   pip-audit --json
   ```

### 2. **Review Results**
   - Check `bandit-report.json`
   - Review severity levels (HIGH, MEDIUM, LOW)
   - Address HIGH severity issues first
   - Document false positives

### 3. **Common Findings and Fixes**

#### Finding: Hard-coded API key
```python
# ❌ Bad
api_key = "sk_live_abc123"

# ✅ Good
import os
api_key = os.environ.get("SSI_API_KEY")
```

#### Finding: SQL injection risk
```python
# ❌ Bad: String formatting
cursor.execute(f"SELECT * FROM market_data WHERE symbol = '{symbol}'")

# ✅ Good: Parameterized query
cursor.execute("SELECT * FROM market_data WHERE symbol = %s", (symbol,))
```

#### Finding: No SSL verification
```python
# ❌ Bad
requests.get(url, verify=False)

# ✅ Good
requests.get(url, verify=True, timeout=30)
```

## Post-Audit Actions

### 1. **Document Findings**
   - [ ] Create security audit report
   - [ ] Categorize findings (Critical, High, Medium, Low)
   - [ ] Assign remediation tasks
   - [ ] Set due dates

### 2. **Fix Issues**
   - [ ] Address Critical issues immediately
   - [ ] Fix High priority within 1 week
   - [ ] Address Medium within 1 month
   - [ ] Plan Low priority fixes

### 3. **Update Policies**
   - [ ] Update security guidelines
   - [ ] Add security requirements to PR template
   - [ ] Establish security review process
   - [ ] Schedule regular audits

### 4. **Prevent Future Issues**
   - [ ] Add security checks to pre-commit hooks
   - [ ] Include security scan in CI/CD
   - [ ] Set up dependency monitoring
   - [ ] Conduct regular training

## Security Best Practices

### Development
- Never commit secrets to git
- Always validate user input and market data
- Use parameterized queries
- Sanitize file paths
- Implement proper error handling
- Use secure defaults
- Verify SSL certificates

### SSI API Integration
- Store credentials in environment variables
- Implement rate limiting
- Use HTTPS for all API calls
- Validate API responses
- Don't log credentials or tokens
- Handle API errors gracefully

### Financial Data
- Validate all financial inputs
- Protect data integrity
- Implement audit logging
- Secure data storage
- Control data access

### Deployment
- Use environment variables for secrets
- Enable HTTPS/TLS
- Implement rate limiting
- Set up monitoring and alerts
- Regular security updates

### Maintenance
- Regular dependency updates
- Monitor security advisories
- Periodic security audits
- Keep documentation updated

## Reporting

### Security Audit Report Template
```markdown
# Security Audit Report

**Date**: [date]
**Auditor**: [name]
**Scope**: [what was audited]

## Executive Summary
[Brief overview of findings]

## Critical Findings
[High priority issues - SSI API, credentials, financial data]

## Recommendations
[Suggested fixes]

## Timeline
[Implementation schedule]

## Sign-off
[Stakeholder approval]
```

## Resources

### Tools
- Bandit: Static analysis for Python
- Safety: Dependency vulnerability scanner
- Detect Secrets: Find secrets in code
- pip-audit: Python dependency auditing

### References
- OWASP Top 10: https://owasp.org/
- Python Security: https://python-security.readthedocs.io/
- CVE Database: https://cve.mitre.org/
- SSI API Security: https://openapi.ssi.com.vn/
