# Cursor Commands - AI OCR Project

Thư mục này chứa các commands nhanh (quick commands) cho dự án AI OCR Hóa đơn Việt Nam.

## Commands Index

### 🚀 Development Workflow

#### [start_new_phase.md](./start_new_phase.md)
Tạo kế hoạch chi tiết cho một phase mới trong quá trình triển khai.
- Xác định phase cần thực hiện
- Tạo phase plan template
- Tạo phase report template
- Checklist trước/during/sau phase

#### [setup-ocr-feature.md](./setup-ocr-feature.md)
Set up một feature mới cho hệ thống AI OCR.
- Define requirements
- Create feature branch
- Plan architecture
- Setup testing
- Implementation checklist

#### [cleanup-phase.md](./cleanup-phase.md) ⭐ **NEW**
Dọn dẹp các file sau khi hoàn thành phase.
- Phân tích files: Essential / Consolidate / Remove
- Tạo cleanup plan template
- Backup strategy
- Merge và remove files
- Verification checklist

### 🧪 Testing & Quality

#### [test-ocr-system.md](./test-ocr-system.md) ⭐ **NEW**
Comprehensive testing commands cho hệ thống OCR.
- Unit tests
- Integration tests
- E2E tests
- Performance tests
- Hardware-specific tests

#### [run-all-test-and-fix.md](./run-all-test-and-fix.md)
Chạy tất cả tests và fix lỗi tự động.

#### [code-review-checklist.md](./code-review-checklist.md)
Checklist cho code review.

### 🔒 Security & Compliance

#### [security-audit.md](./security-audit.md)
Security audit checklist và commands.

### 📝 Documentation & Collaboration

#### [create-pr.md](./create-pr.md)
Tạo Pull Request với template chuẩn.

#### [address-github-pr-comments.md](./address-github-pr-comments.md)
Xử lý comments trong PR.

#### [light-review-existing-diffs.md](./light-review-existing-diffs.md)
Review các thay đổi hiện có.

#### [onboard-new-developer.md](./onboard-new-developer.md)
Hướng dẫn onboarding cho developer mới.

### 📚 Quick Reference

#### [quick-reference.md](./quick-reference.md) ⭐ **NEW**
Quick reference cho các commands thường dùng.
- Docker commands
- Database commands
- Ollama commands
- Backend/Frontend commands
- API testing
- Hardware detection
- Troubleshooting

## Usage

### Trong Cursor IDE

1. Mở Command Palette: `Cmd+Shift+P` (Mac) hoặc `Ctrl+Shift+P` (Windows/Linux)
2. Gõ tên command hoặc file name
3. Chọn command từ danh sách

### Trực tiếp

Đọc file markdown tương ứng để xem hướng dẫn chi tiết:

```bash
# Ví dụ: Xem cleanup phase command
cat .cursor/commands/cleanup-phase.md

# Hoặc mở trong editor
code .cursor/commands/cleanup-phase.md
```

## Command Categories

### Phase Management
- `start_new_phase.md` - Bắt đầu phase mới
- `cleanup-phase.md` - Dọn dẹp sau phase

### Feature Development
- `setup-ocr-feature.md` - Setup feature mới
- `test-ocr-system.md` - Test hệ thống

### Daily Operations
- `quick-reference.md` - Quick commands
- `run-all-test-and-fix.md` - Run tests

### Collaboration
- `create-pr.md` - Tạo PR
- `code-review-checklist.md` - Code review
- `onboard-new-developer.md` - Onboarding

## Workflow Examples

### Starting a New Phase
1. Read `start_new_phase.md`
2. Create phase plan: `docs/planning/phase_<N>_<name>.md`
3. Follow phase plan
4. After completion: Use `cleanup-phase.md`

### Setting Up a New Feature
1. Read `setup-ocr-feature.md`
2. Create feature branch
3. Setup structure
4. Implement feature
5. Test with `test-ocr-system.md`

### After Completing a Phase
1. Read `cleanup-phase.md`
2. Analyze files created in phase
3. Create cleanup plan: `docs/planning/cleanup_phase_<N>.md`
4. Execute cleanup plan
5. Verify everything works

## Best Practices

1. **Always backup** trước khi cleanup (xem `cleanup-phase.md`)
2. **Run tests** sau mỗi thay đổi lớn
3. **Document** các quyết định quan trọng
4. **Review** code trước khi merge
5. **Use templates** từ commands để đảm bảo consistency

## Related Documentation

- **BRA:** [`docs/BRA.md`](../../docs/BRA.md)
- **SA:** [`docs/SA.md`](../../docs/SA.md)
- **Ollama Integration:** [`docs/ollama_integration.md`](../../docs/ollama_integration.md)
- **Database Config:** [`database/database.json`](../../database/database.json)
- **Development Standards:** [`standard/`](../../standard/)

## Contributing

Khi thêm command mới:
1. Tạo file `.md` trong thư mục này
2. Follow format của các commands hiện có
3. Update `README.md` này
4. Include examples và references

---

**Last Updated:** 2025-01-XX  
**Maintained by:** Development Team

