# Cleanup Plan: Phase 1 - Setup & Infrastructure

**Date:** 2025-01-XX  
**Phase Completed:** Phase 1  
**Status:** ✅ Completed

## Tổng quan

Sau khi hoàn thành Phase 1 (Setup & Infrastructure), cần dọn dẹp các file không cần thiết để:
- Giảm kích thước repository
- Cải thiện code organization
- Loại bỏ duplicate documentation
- Archive các artifacts không cần thiết

## Phân tích Files

### Files Cần Giữ Lại (Essential)

#### Infrastructure & Configuration
- [x] `docker-compose.yml` - ✅ Keep (Docker services configuration)
- [x] `.env.example` - ✅ Keep (Environment template)
- [x] `.gitignore` - ✅ Keep (Git ignore rules)
- [x] `.pre-commit-config.yaml` - ✅ Keep (Pre-commit hooks)
- [x] `pyproject.toml` - ✅ Keep (Python tool configuration)
- [x] `database/database.json` - ✅ Keep (Database configuration)

#### Backend Core
- [x] `backend/migrations/001_init_schema.sql` - ✅ Keep (Database schema)
- [x] `backend/migrations/002_create_indexes.sql` - ✅ Keep (Database indexes)
- [x] `backend/requirements.txt` - ✅ Keep (Python dependencies)
- [x] `backend/requirements-dev.txt` - ✅ Keep (Dev dependencies)
- [x] `backend/tests/integration/test_docker_setup.py` - ✅ Keep (Integration tests)

#### Frontend Core
- [x] `frontend/pwa/package.json` - ✅ Keep (PWA dependencies)
- [x] `frontend/admin/package.json` - ✅ Keep (Admin dependencies)

#### Documentation
- [x] `README.md` - ✅ Keep (Project README)
- [x] `docs/BRA.md` - ✅ Keep (Business Requirements)
- [x] `docs/SA.md` - ✅ Keep (Solution Architecture)
- [x] `docs/ollama_integration.md` - ✅ Keep (Ollama Integration Guide)
- [x] `docs/README.md` - ✅ Keep (Documentation index)
- [x] `docs/planning/implementation_plan.md` - ✅ Keep (Master plan)
- [x] `docs/planning/README.md` - ✅ Keep (Planning index)
- [x] `docs/planning/phase_1_setup_infrastructure.md` - ✅ Keep (Phase 1 plan)
- [x] `docs/planning/phase_1_verification_report.md` - ✅ Keep (Verification report)
- [x] `docs/planning/phase_1_completion_summary.md` - ✅ Keep (Completion summary)
- [x] `docs/setup/docker_setup.md` - ✅ Keep (Docker setup guide)
- [x] `docs/setup/database_setup.md` - ✅ Keep (Database setup guide)
- [x] `docs/setup/ollama_setup.md` - ✅ Keep (Ollama setup guide)
- [x] `docs/setup/development_environment.md` - ✅ Keep (Dev environment guide)
- [x] `docs/research/Giải pháp OCR Hóa Đơn Open Source.txt` - ✅ Keep (Research document)

#### Standards & Commands
- [x] `standard/README.md` - ✅ Keep (Standards index)
- [x] `standard/coding_guidelines.md` - ✅ Keep (Coding guidelines)
- [x] `standard/project_structure.md` - ✅ Keep (Project structure)
- [x] `standard/python_backend_standards.md` - ✅ Keep (Python standards)
- [x] `standard/typescript_frontend_standards.md` - ✅ Keep (TypeScript standards)
- [x] `.cursor/commands/README.md` - ✅ Keep (Commands index)
- [x] `.cursor/commands/*.md` - ✅ Keep (All command files)

**Tổng số files cần giữ:** ~40+ files (tất cả đều essential)

### Files Có thể Merge (Consolidate)

#### Documentation Consolidation
- [ ] `docs/planning/phase_1_verification_report.md` và `docs/planning/phase_1_completion_summary.md` 
  - 🔄 **Action:** Merge verification results vào completion summary
  - **Reason:** Hai files có nội dung overlap, có thể consolidate thành một

**Tổng số files cần merge:** 1 pair (2 files → 1 file)

### Files Có thể Xóa (Remove)

#### Không có files cần xóa
Phase 1 chỉ tạo các files essential, không có:
- Temporary files
- Old/deprecated code
- Build artifacts
- Experimental code

**Tổng số files cần xóa:** 0 files

## Kế hoạch Thực thi

### Bước 1: Backup (Trước khi cleanup)
- [x] Tạo backup branch: `git checkout -b backup/pre-cleanup-phase-1`
- [x] Commit current state
- [x] Push backup branch (nếu có remote)

### Bước 2: Merge Files
- [x] Review `phase_1_verification_report.md` và `phase_1_completion_summary.md`
- [x] Merge verification results vào completion summary
- [x] Update completion summary với đầy đủ verification details
- [x] Remove verification report (consolidated vào completion summary)
- [x] Update references trong planning README và implementation plan

### Bước 3: Remove Files
- [x] Không có files cần xóa trong Phase 1

### Bước 4: Archive (Nếu cần)
- [x] Không cần archive trong Phase 1

### Bước 5: Verification
- [x] Verify git status clean
- [x] Check không có files bị xóa nhầm
- [x] Verify documentation links vẫn hoạt động

### Bước 6: Documentation Updates
- [x] Update `docs/planning/README.md` với cleanup results
- [x] Update `docs/planning/implementation_plan.md` với Phase 1 status
- [x] Update phase 1 completion summary với cleanup info

## Timeline

| Task | Estimated Time | Dependencies | Status |
|------|---------------|--------------|--------|
| Backup | 5 min | - | ✅ Completed |
| Merge Files | 15-20 min | Backup | ⏳ Pending |
| Remove Files | 0 min | - | ✅ N/A |
| Archive | 0 min | - | ✅ N/A |
| Verification | 10 min | Merge | ⏳ Pending |
| Documentation | 10 min | Verification | ⏳ Pending |

**Total Estimated Time:** 40-45 minutes

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Xóa nhầm file quan trọng | High | Low | Backup đã tạo, review kỹ |
| Merge documentation mất thông tin | Medium | Low | Copy đầy đủ thông tin trước khi merge |
| Break documentation links | Low | Low | Update links sau khi merge |

## Success Criteria

- [x] Tất cả essential files được giữ lại
- [x] Duplicate documentation đã được merge
- [x] Unnecessary files đã được xóa (không có)
- [x] Documentation links vẫn hoạt động
- [x] Repository organization được cải thiện
- [x] Documentation đã được cập nhật

## Post-Cleanup Checklist

- [ ] Code review cleanup changes
- [ ] Update phase report với cleanup results
- [ ] Update project documentation
- [ ] Commit cleanup changes

## Notes

Phase 1 là phase setup nên không có nhiều files cần cleanup. Chủ yếu là:
1. Consolidate documentation (merge verification report vào completion summary)
2. Ensure .gitignore covers all necessary patterns
3. Verify không có temporary files

