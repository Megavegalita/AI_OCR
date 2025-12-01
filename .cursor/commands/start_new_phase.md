# Start New Phase

## Overview
Tạo kế hoạch chi tiết cho một phase mới trong quá trình triển khai hệ thống **AI OCR Hóa đơn Việt Nam**, dựa trên `docs/BRA.md` và `docs/SA.md`.

## Workflow

### 1. Xác định Phase
- Xem `docs/BRA.md` để hiểu requirements
- Xem `docs/SA.md` để hiểu architecture
- Kiểm tra các phase đã hoàn thành trong `docs/planning/`
- Xác định phase cần bắt đầu dựa trên dependencies

### 2. Tạo Phase Plan
Tạo file trong `docs/planning/` với format: `phase_<number>_<name>.md`

Ví dụ:
- `phase_1_setup_infrastructure.md`
- `phase_2_backend_core_services.md`
- `phase_3_enrollment_pwa.md`

### 3. Template Phase Plan

```markdown
# Phase <Number>: <Phase Name>

## Tổng quan
- **Thời gian dự kiến**: <Tuần X-Y>
- **Mục tiêu**: <Mô tả ngắn gọn mục tiêu phase>
- **Phụ thuộc**: <Các phase phải hoàn thành trước>

## Tóm tắt Kết quả Đã Thực hiện

### Phase Trước (nếu có)
- [ ] Phase <N-1> đã hoàn thành
- [ ] Các deliverables đã được tạo ra:
  - [ ] <Deliverable 1>
  - [ ] <Deliverable 2>
- [ ] Các vấn đề còn tồn đọng:
  - [ ] <Issue 1>
  - [ ] <Issue 2>

### Kết quả Hiện tại
- [ ] Các component đã sẵn sàng:
  - [ ] <Component 1>
  - [ ] <Component 2>
- [ ] Các dependencies đã được setup:
  - [ ] <Dependency 1>
  - [ ] <Dependency 2>

## Kế hoạch Chi tiết

### <Task 1>: <Task Name>

#### Yêu cầu Chức năng
- **Mô tả**: <Mô tả chi tiết chức năng cần implement>
- **Input**: <Input requirements>
- **Output**: <Output requirements>
- **API/Interface**: <API endpoints hoặc interfaces>
- **Dependencies**: <Các dependencies cần thiết>

#### Yêu cầu Chất lượng
- **Performance**: 
  - <Metric 1>: <Target value>
  - <Metric 2>: <Target value>
- **Accuracy**: 
  - <Metric 1>: <Target value>
- **Reliability**: 
  - <Requirement 1>
- **Security**: 
  - <Requirement 1>
- **Usability**: 
  - <Requirement 1>

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: <Test name>
  - **Input**: <Test input>
  - **Expected Output**: <Expected result>
  - **Priority**: High/Medium/Low
  
- [ ] **Test Case 2**: <Test name>
  - **Input**: <Test input>
  - **Expected Output**: <Expected result>
  - **Priority**: High/Medium/Low

##### Integration Tests
- [ ] **Integration Test 1**: <Test name>
  - **Scenario**: <Test scenario>
  - **Steps**: 
    1. <Step 1>
    2. <Step 2>
  - **Expected Result**: <Expected result>
  - **Priority**: High/Medium/Low

##### E2E Tests
- [ ] **E2E Test 1**: <Test name>
  - **User Story**: <User story>
  - **Steps**: 
    1. <Step 1>
    2. <Step 2>
  - **Expected Result**: <Expected result>
  - **Priority**: High/Medium/Low

##### Performance Tests
- [ ] **Performance Test 1**: <Test name>
  - **Metric**: <Metric to measure>
  - **Target**: <Target value>
  - **Method**: <How to test>

##### Security Tests
- [ ] **Security Test 1**: <Test name>
  - **Vulnerability**: <Vulnerability to test>
  - **Method**: <How to test>
  - **Expected Result**: <Should be secure>

### <Task 2>: <Task Name>
[Lặp lại cấu trúc trên]

## Deliverables

### Code
- [ ] `<file_path>`: <Mô tả file>
- [ ] `<file_path>`: <Mô tả file>

### Documentation
- [ ] `<doc_path>`: <Mô tả documentation>
- [ ] `<doc_path>`: <Mô tả documentation>

### Tests
- [ ] `<test_file>`: <Mô tả test file>
- [ ] `<test_file>`: <Mô tả test file>

### Configuration
- [ ] `<config_file>`: <Mô tả config>
- [ ] `<config_file>`: <Mô tả config>

## Timeline

| Task | Estimated Time | Dependencies | Status |
|------|---------------|--------------|--------|
| Task 1 | X days | - | Not Started |
| Task 2 | Y days | Task 1 | Not Started |

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| <Risk 1> | High/Medium/Low | High/Medium/Low | <Mitigation strategy> |
| <Risk 2> | High/Medium/Low | High/Medium/Low | <Mitigation strategy> |

## Success Criteria

- [ ] Tất cả functional requirements đã được implement
- [ ] Tất cả quality requirements đã đạt được
- [ ] Tất cả test cases đã pass
- [ ] Code review đã được approve
- [ ] Documentation đã được cập nhật
- [ ] Không có blocking issues

## Notes

<Any additional notes or considerations>
```

## 4. Tạo Phase Plan

### Bước 1: Xác định Phase
```bash
# Xem BRA và SA
cat docs/BRA.md
cat docs/SA.md

# Xem các phase đã hoàn thành
ls docs/planning/phase_*.md

# Xác định phase tiếp theo (ví dụ):
# Phase 1: Setup & Infrastructure (Docker, Database, Ollama)
# Phase 2: Backend Core Services (OCR, LLM, Extraction)
# Phase 3: Celery Workers & Task Queue
# Phase 4: PWA Frontend (Invoice Capture)
# Phase 5: Admin Dashboard (Review & Approval)
# Phase 6: Hardware Optimization
# Phase 7: Integration & Testing
# Phase 8: Deployment & Monitoring
```

### Bước 2: Tạo Phase Plan File
```bash
# Tạo file phase plan
touch docs/planning/phase_<number>_<name>.md

# Ví dụ:
# docs/planning/phase_1_setup_infrastructure.md
# docs/planning/phase_2_backend_core_services.md
```

### Bước 3: Điền thông tin
1. Copy template ở trên
2. Điền thông tin từ `implementation_plan.md`
3. Chi tiết hóa các requirements
4. Tạo test cases cụ thể
5. Xác định deliverables

## 5. Sau khi Hoàn thành Phase

### Tạo Phase Report
Tạo file report trong `docs/planning/` với format: `phase_<number>_<name>_report.md`

### Template Phase Report

```markdown
# Phase <Number> Report: <Phase Name>

## Tổng quan
- **Thời gian thực tế**: <Start date> - <End date>
- **Thời gian dự kiến**: <Planned duration>
- **Status**: ✅ Completed / ⚠️ Partial / ❌ Failed

## Kết quả Thực hiện

### Tasks Completed
- [x] **Task 1**: <Task name>
  - **Status**: ✅ Completed
  - **Time spent**: <X days>
  - **Issues**: <Any issues encountered>
  
- [x] **Task 2**: <Task name>
  - **Status**: ✅ Completed
  - **Time spent**: <Y days>
  - **Issues**: <Any issues encountered>

### Tasks Not Completed
- [ ] **Task 3**: <Task name>
  - **Status**: ⚠️ Partial / ❌ Not Started
  - **Reason**: <Reason>
  - **Next Steps**: <What needs to be done>

## Deliverables

### Code
- ✅ `<file_path>`: <Mô tả> - <Status>
- ✅ `<file_path>`: <Mô tả> - <Status>

### Documentation
- ✅ `<doc_path>`: <Mô tả> - <Status>
- ✅ `<doc_path>`: <Mô tả> - <Status>

### Tests
- ✅ `<test_file>`: <Coverage>% - <Status>
- ✅ `<test_file>`: <Coverage>% - <Status>

## Test Results

### Unit Tests
- **Total**: <X> tests
- **Passed**: <Y> tests
- **Failed**: <Z> tests
- **Coverage**: <Coverage>%

### Integration Tests
- **Total**: <X> tests
- **Passed**: <Y> tests
- **Failed**: <Z> tests

### E2E Tests
- **Total**: <X> tests
- **Passed**: <Y> tests
- **Failed**: <Z> tests

### Performance Tests
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| <Metric 1> | <Target> | <Actual> | ✅/❌ |
| <Metric 2> | <Target> | <Actual> | ✅/❌ |

### Security Tests
- ✅ All security tests passed
- ⚠️ <Security issue found>
- ❌ <Security vulnerability>

## Quality Metrics

### Code Quality
- **Linting**: ✅ Passed / ❌ Failed
- **Type Checking**: ✅ Passed / ❌ Failed
- **Code Review**: ✅ Approved / ⚠️ Pending

### Performance
- **Latency**: <Actual> (Target: <Target>)
- **Throughput**: <Actual> (Target: <Target>)
- **Memory Usage**: <Actual> (Target: <Target>)

### Accuracy
- **Recognition Accuracy**: <Actual>% (Target: >99%)
- **Liveness Detection**: <Actual>% (Target: >99%)
- **TTS Quality**: <Rating> (Target: <Target>)

## Issues & Resolutions

### Critical Issues
1. **Issue**: <Issue description>
   - **Impact**: <Impact>
   - **Resolution**: <How it was resolved>
   - **Status**: ✅ Resolved / ⚠️ Workaround / ❌ Open

### Known Issues
1. **Issue**: <Issue description>
   - **Impact**: <Impact>
   - **Workaround**: <Workaround if any>
   - **Next Steps**: <What needs to be done>

## Lessons Learned

### What Went Well
- <Point 1>
- <Point 2>

### What Could Be Improved
- <Point 1>
- <Point 2>

### Recommendations for Next Phase
- <Recommendation 1>
- <Recommendation 2>

## Next Steps

### Immediate Next Steps
- [ ] <Next step 1>
- [ ] <Next step 2>

### Dependencies for Next Phase
- [ ] <Dependency 1>
- [ ] <Dependency 2>

## Artifacts

### Code Repository
- **Branch**: `feature/phase-<number>-<name>`
- **Commits**: <Number> commits
- **Files Changed**: <Number> files

### Documentation Links
- Phase Plan: `docs/planning/phase_<number>_<name>.md`
- API Documentation: <Link>
- User Guide: <Link>

### Demo/Video
- <Link to demo or video if available>

## Sign-off

- **Developer**: <Name> - <Date>
- **Reviewer**: <Name> - <Date>
- **Approved**: ✅ Yes / ❌ No
```

## 6. Checklist

### Trước khi Bắt đầu Phase
- [ ] Đã đọc và hiểu `implementation_plan.md`
- [ ] Đã xác định phase cần thực hiện
- [ ] Đã kiểm tra dependencies (các phase trước đã hoàn thành)
- [ ] Đã tạo phase plan file trong `docs/planning/`
- [ ] Đã điền đầy đủ thông tin vào phase plan
- [ ] Đã review phase plan với team (nếu có)

### Trong quá trình Thực hiện
- [ ] Đang follow phase plan
- [ ] Đang ghi lại issues và resolutions
- [ ] Đang update status của tasks
- [ ] Đang viết tests theo test cases
- [ ] Đang document code và APIs

### Sau khi Hoàn thành Phase
- [ ] Đã hoàn thành tất cả tasks trong phase plan
- [ ] Đã viết tất cả tests và tất cả pass
- [ ] Đã đạt được quality requirements
- [ ] Đã tạo phase report
- [ ] Đã update `implementation_plan.md` với status
- [ ] Đã commit code và documentation
- [ ] Đã chuẩn bị cho phase tiếp theo

## Examples

### Phase 1: Setup & Infrastructure
File: `docs/planning/phase_1_setup_infrastructure.md`

Key sections:
- Tóm tắt: Không có phase trước
- Tasks: Setup Python venv, Docker, Next.js, TTS testing, Face models testing, Core ML conversion
- Test Cases: Environment setup tests, TTS benchmark tests, Model loading tests
- Deliverables: Project structure, Docker compose, Test results

### Phase 2: Backend Core Services
File: `docs/planning/phase_2_backend_core_services.md`

Key sections:
- Tóm tắt: Phase 1 đã hoàn thành, môi trường đã setup
- Tasks: FastAPI structure, TTS service, Face detection, Face recognition, Liveness, Database integration
- Test Cases: Unit tests cho services, Integration tests cho APIs, Performance tests
- Deliverables: Backend services, API endpoints, Database clients, Tests

## Commands

### Tạo Phase Plan
```bash
# Tạo phase plan cho phase 1
cat > docs/planning/phase_1_setup_infrastructure.md << 'EOF'
# Phase 1: Setup & Infrastructure
[Paste template và điền thông tin]
EOF
```

### Tạo Phase Report
```bash
# Tạo phase report sau khi hoàn thành
cat > docs/planning/phase_1_setup_infrastructure_report.md << 'EOF'
# Phase 1 Report: Setup & Infrastructure
[Paste template và điền kết quả]
EOF
```

## References

- **BRA (Business Requirements):** `docs/BRA.md`
- **SA (Solution Architecture):** `docs/SA.md`
- **Ollama Integration:** `docs/ollama_integration.md`
- **Database Config:** `database/database.json`
- **Development Standards:** `standard/`
- **Code Review Checklist:** `.cursor/commands/code-review-checklist.md`
- **Cleanup Phase:** `.cursor/commands/cleanup-phase.md`

