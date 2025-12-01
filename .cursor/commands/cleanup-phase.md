# Cleanup Phase - Dọn dẹp sau khi hoàn thành Phase

## Overview
Command này giúp phân tích và dọn dẹp các file sau khi hoàn thành một phase, xác định:
- File nào cần giữ lại (essential)
- File nào có thể merge lại (consolidate)
- File nào có thể xóa bỏ (remove)

Sau đó tạo template plan để thực thi cleanup.

## Workflow

### 1. Phân tích Phase đã hoàn thành

Xác định phase cần cleanup:
- Xem các phase đã hoàn thành trong `docs/planning/`
- Kiểm tra các file được tạo trong phase đó
- Phân loại file theo mục đích và tầm quan trọng

### 2. Phân loại Files

#### 2.1. Files Cần Giữ Lại (Essential - Keep)

**Backend Core:**
- `backend/app/main.py` - FastAPI entry point
- `backend/app/config.py` - Configuration
- `backend/app/models/*.py` - Pydantic models
- `backend/app/services/*.py` - Core services (OCR, LLM, Extraction)
- `backend/app/api/*.py` - API endpoints
- `backend/app/worker/*.py` - Celery workers
- `backend/app/db/*.py` - Database clients
- `backend/app/utils/*.py` - Utility functions

**Frontend Core:**
- `frontend/pwa/src/App.tsx` - PWA main component
- `frontend/pwa/src/components/*.tsx` - Core components
- `frontend/admin/app/**/*.tsx` - Admin dashboard pages
- `frontend/admin/components/*.tsx` - Admin components
- `frontend/**/lib/*.ts` - Utility libraries
- `frontend/**/types/*.ts` - TypeScript types

**Configuration:**
- `database/database.json` - Database config
- `docker-compose.yml` - Docker services
- `backend/requirements.txt` - Python dependencies
- `frontend/**/package.json` - Node dependencies
- `.env.example` - Environment template
- `.gitignore` - Git ignore rules

**Documentation:**
- `docs/BRA.md` - Business Requirements
- `docs/SA.md` - Solution Architecture
- `docs/ollama_integration.md` - Integration guides
- `docs/README.md` - Documentation index
- `README.md` - Project README

**Tests:**
- `backend/tests/**/*.py` - Test files
- `frontend/**/__tests__/**/*.ts` - Test files

#### 2.2. Files Có thể Merge (Consolidate)

**Temporary/Scratch Files:**
- `*.tmp`, `*.bak`, `*.old` - Temporary files
- `scratch/`, `temp/`, `tmp/` - Temporary directories
- `*.log` - Log files (có thể archive)

**Duplicate Documentation:**
- Multiple versions của cùng một document
- Draft documents đã được finalize
- Old implementation plans đã hoàn thành

**Test Data:**
- `test_data/`, `fixtures/` - Test data có thể consolidate
- Sample images/files có thể archive

**Development Artifacts:**
- `*.pyc`, `__pycache__/` - Python cache (gitignore)
- `node_modules/` - Node modules (gitignore)
- `.pytest_cache/`, `.mypy_cache/` - Test cache

#### 2.3. Files Có thể Xóa (Remove)

**Build Artifacts:**
- `dist/`, `build/` - Build outputs (có thể rebuild)
- `*.egg-info/` - Python package info
- `.next/` - Next.js build cache

**IDE/Editor Files:**
- `.vscode/`, `.idea/` - IDE configs (nếu không cần share)
- `*.swp`, `*.swo` - Vim swap files
- `.DS_Store` - macOS files

**Old/Deprecated Code:**
- Files với prefix `old_`, `deprecated_`, `_backup`
- Unused utility functions
- Commented-out code blocks

**Phase-specific Temporary Files:**
- `phase_notes.md` - Notes chỉ dùng trong phase
- `experiments/` - Experimental code không cần thiết
- `prototypes/` - Prototype code đã được implement

### 3. Template Cleanup Plan

Tạo file cleanup plan với format: `docs/planning/cleanup_phase_<number>.md`

```markdown
# Cleanup Plan: Phase <Number> - <Phase Name>

**Date:** YYYY-MM-DD  
**Phase Completed:** Phase <Number>  
**Status:** ⏳ Planning / 🔄 In Progress / ✅ Completed

## Tổng quan

Sau khi hoàn thành Phase <Number>, cần dọn dẹp các file không cần thiết để:
- Giảm kích thước repository
- Cải thiện code organization
- Loại bỏ duplicate code
- Archive các artifacts không cần thiết

## Phân tích Files

### Files Cần Giữ Lại (Essential)

#### Backend
- [ ] `backend/app/main.py` - ✅ Keep (FastAPI entry point)
- [ ] `backend/app/services/ocr_service.py` - ✅ Keep (Core OCR service)
- [ ] `backend/app/services/llm_service.py` - ✅ Keep (LLM integration)
- [ ] `backend/app/worker/tasks.py` - ✅ Keep (Background tasks)

#### Frontend
- [ ] `frontend/pwa/src/App.tsx` - ✅ Keep (PWA main)
- [ ] `frontend/admin/app/page.tsx` - ✅ Keep (Admin dashboard)

#### Configuration
- [ ] `database/database.json` - ✅ Keep (Database config)
- [ ] `docker-compose.yml` - ✅ Keep (Docker services)

#### Documentation
- [ ] `docs/BRA.md` - ✅ Keep (Business requirements)
- [ ] `docs/SA.md` - ✅ Keep (Architecture)

**Tổng số files cần giữ:** X files

### Files Có thể Merge (Consolidate)

#### Temporary Files
- [ ] `scratch/test_ocr.py` - 🔄 Merge vào `backend/tests/test_ocr_service.py`
- [ ] `temp/experiment_llm.py` - 🔄 Merge logic vào `backend/app/services/llm_service.py`
- [ ] `docs/drafts/old_architecture.md` - 🔄 Archive hoặc merge vào `docs/SA.md`

#### Duplicate Code
- [ ] `backend/app/utils/image_utils.py` và `backend/app/utils/image_processing.py` - 🔄 Merge thành một file
- [ ] `frontend/pwa/src/lib/api.ts` và `frontend/pwa/src/lib/api-client.ts` - 🔄 Merge thành một file

#### Test Data
- [ ] `test_data/sample_invoices/` - 🔄 Archive vào `test_data/archive/`
- [ ] `fixtures/invoice_samples.json` - ✅ Keep (cần cho tests)

**Tổng số files cần merge:** X files

### Files Có thể Xóa (Remove)

#### Build Artifacts
- [ ] `dist/` - ❌ Remove (có thể rebuild)
- [ ] `build/` - ❌ Remove (có thể rebuild)
- [ ] `.next/` - ❌ Remove (Next.js cache)

#### Old/Deprecated Code
- [ ] `backend/app/services/old_ocr_service.py` - ❌ Remove (đã được thay thế)
- [ ] `frontend/admin/components/OldInvoiceList.tsx` - ❌ Remove (deprecated)
- [ ] `docs/planning/phase_1_old_plan.md` - ❌ Remove (đã có phase report)

#### Temporary/Scratch Files
- [ ] `*.tmp` files - ❌ Remove
- [ ] `*.bak` files - ❌ Remove
- [ ] `scratch/` directory - ❌ Remove (sau khi merge)

#### IDE/Editor Files
- [ ] `.vscode/settings.json` - ⚠️ Review (có thể giữ nếu team dùng)
- [ ] `.DS_Store` - ❌ Remove (thêm vào .gitignore)

**Tổng số files cần xóa:** X files

## Kế hoạch Thực thi

### Bước 1: Backup (Trước khi cleanup)
- [ ] Tạo backup branch: `git checkout -b backup/pre-cleanup-phase-<number>`
- [ ] Commit current state: `git add . && git commit -m "Backup before cleanup"`
- [ ] Push backup branch: `git push origin backup/pre-cleanup-phase-<number>`

### Bước 2: Merge Files
- [ ] Review các files cần merge
- [ ] Merge logic vào files chính
- [ ] Update imports/references
- [ ] Run tests để đảm bảo không break
- [ ] Commit: `git commit -m "Merge duplicate/temporary files"`

### Bước 3: Remove Files
- [ ] Xóa build artifacts
- [ ] Xóa old/deprecated code
- [ ] Xóa temporary files
- [ ] Update .gitignore nếu cần
- [ ] Commit: `git commit -m "Remove unnecessary files"`

### Bước 4: Archive (Nếu cần)
- [ ] Tạo `archive/` directory nếu cần giữ lại files
- [ ] Move files vào archive
- [ ] Document trong `archive/README.md`
- [ ] Commit: `git commit -m "Archive old files"`

### Bước 5: Verification
- [ ] Run all tests: `pytest` và `npm test`
- [ ] Check linting: `ruff check .` và `npm run lint`
- [ ] Verify build: `docker-compose build`
- [ ] Check git status: `git status`
- [ ] Review changes: `git diff`

### Bước 6: Documentation
- [ ] Update `docs/README.md` nếu có thay đổi structure
- [ ] Update `README.md` nếu cần
- [ ] Document cleanup trong phase report

## Timeline

| Task | Estimated Time | Dependencies | Status |
|------|---------------|--------------|--------|
| Backup | 5 min | - | ⏳ Pending |
| Merge Files | 30-60 min | Backup | ⏳ Pending |
| Remove Files | 15-30 min | Merge | ⏳ Pending |
| Archive | 10-20 min | Remove | ⏳ Pending |
| Verification | 20-30 min | Archive | ⏳ Pending |
| Documentation | 15-30 min | Verification | ⏳ Pending |

**Total Estimated Time:** 1.5 - 3 hours

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Xóa nhầm file quan trọng | High | Low | Backup trước, review kỹ |
| Merge code gây conflict | Medium | Medium | Test kỹ sau khi merge |
| Break existing functionality | High | Low | Run tests trước khi commit |
| Mất thông tin quan trọng | High | Low | Archive thay vì xóa |

## Success Criteria

- [ ] Tất cả essential files được giữ lại
- [ ] Duplicate files đã được merge
- [ ] Unnecessary files đã được xóa
- [ ] Tất cả tests pass
- [ ] Build thành công
- [ ] Repository size giảm đáng kể
- [ ] Code organization được cải thiện
- [ ] Documentation đã được cập nhật

## Post-Cleanup Checklist

- [ ] Code review cleanup changes
- [ ] Update phase report với cleanup results
- [ ] Share cleanup results với team
- [ ] Update project documentation
- [ ] Tag release nếu cần

## Commands

### Tạo Cleanup Plan
```bash
# Tạo cleanup plan file
cat > docs/planning/cleanup_phase_<number>.md << 'EOF'
# Cleanup Plan: Phase <Number>
[Paste template và điền thông tin]
EOF
```

### Backup trước khi cleanup
```bash
# Tạo backup branch
git checkout -b backup/pre-cleanup-phase-<number>
git add .
git commit -m "Backup before cleanup phase <number>"
git push origin backup/pre-cleanup-phase-<number>

# Quay lại main branch
git checkout main
```

### Phân tích files trong phase
```bash
# List tất cả files được tạo trong phase
git log --name-only --oneline --since="<phase-start-date>" --until="<phase-end-date>" | grep -E '\.(py|ts|tsx|json|md)$' | sort -u

# Check file sizes
find . -type f -name "*.py" -o -name "*.ts" -o -name "*.tsx" | xargs ls -lh | sort -k5 -h

# Find duplicate code (cần cài đặt jscpd)
npx jscpd . --min-lines 10 --min-tokens 50
```

### Merge files
```bash
# Review files cần merge
diff backend/app/utils/image_utils.py backend/app/utils/image_processing.py

# Merge và test
# (Manual process - review và merge code)
pytest backend/tests/
```

### Remove files
```bash
# Xóa build artifacts
rm -rf dist/ build/ .next/

# Xóa old files
find . -name "old_*.py" -o -name "*_backup.*" | xargs rm -f

# Xóa temporary files
find . -name "*.tmp" -o -name "*.bak" | xargs rm -f
```

### Verification
```bash
# Run tests
cd backend && pytest -q
cd ../frontend && npm test

# Check linting
cd backend && ruff check .
cd ../frontend && npm run lint

# Build
docker-compose build

# Check git status
git status
git diff --stat
```

## Examples

### Example 1: Cleanup sau Phase 1 (Setup Infrastructure)

**Files cần giữ:**
- Docker compose files
- Database config
- Project structure

**Files có thể merge:**
- Multiple docker-compose files → merge thành một
- Test setup scripts → consolidate

**Files có thể xóa:**
- Old setup scripts
- Temporary test files
- Build artifacts từ testing

### Example 2: Cleanup sau Phase 2 (Backend Core Services)

**Files cần giữ:**
- All service files
- API endpoints
- Database clients
- Tests

**Files có thể merge:**
- Duplicate utility functions
- Similar test fixtures

**Files có thể xóa:**
- Prototype code
- Experimental implementations
- Old service versions

## References

- Phase Planning: `.cursor/commands/start_new_phase.md`
- Code Review: `.cursor/commands/code-review-checklist.md`
- Project Structure: `standard/project_structure.md`

