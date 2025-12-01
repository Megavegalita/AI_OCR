# Kế hoạch Tổng thể Triển khai (Master Implementation Plan)
## Hệ thống AI OCR Hóa đơn Việt Nam

**Version:** 1.0  
**Date:** 2025-01-XX  
**Status:** Active  
**Author:** Development Team

---

## 1. Tổng quan Dự án

### 1.1. Mục tiêu Tổng thể

Xây dựng hệ thống tự động hóa xử lý hóa đơn Việt Nam với các mục tiêu:
- **Tự động hóa:** Giảm 90% thời gian nhập liệu thủ công
- **Độ chính xác:** OCR >95%, Extraction >90%
- **Hiệu năng:** Xử lý <10s/hóa đơn (GPU), <30s/hóa đơn (CPU)
- **Khả năng mở rộng:** 1000+ hóa đơn/ngày
- **Đa nền tảng:** Hỗ trợ GPU, Neural Engine, CPU

### 1.2. Phạm vi Dự án

**Trong phạm vi:**
- Hóa đơn điện tử và giấy của Việt Nam
- Định dạng: JPEG, PNG, PDF
- Trích xuất: Header, Body (line items), Footer
- Tích hợp API với hệ thống kế toán/ERP

**Ngoài phạm vi:**
- Hóa đơn nước ngoài
- Hóa đơn viết tay
- Tích hợp trực tiếp với hệ thống thuế

### 1.3. Tài liệu Tham khảo

- **BRA:** [`../BRA.md`](../BRA.md) - Business Requirements Analysis
- **SA:** [`../SA.md`](../SA.md) - Solution Architecture
- **Ollama Integration:** [`../ollama_integration.md`](../ollama_integration.md)
- **Database Config:** [`../../database/database.json`](../../database/database.json)

---

## 2. Các Phase Chính

### Phase Overview

| Phase | Tên Phase | Thời gian | Dependencies | Status |
|-------|-----------|-----------|--------------|--------|
| **Phase 1** | Setup & Infrastructure | 1-2 tuần | - | ✅ Completed |
| **Phase 2** | Backend Core Services | 2-3 tuần | Phase 1 | ✅ Completed |
| **Phase 3** | Celery Workers & Task Queue | 1-2 tuần | Phase 2 | ⏳ Pending |
| **Phase 4** | PWA Frontend (Invoice Capture) | 2-3 tuần | Phase 2 | ⏳ Pending |
| **Phase 5** | Admin Dashboard (Review & Approval) | 2-3 tuần | Phase 3 | ⏳ Pending |
| **Phase 6** | Hardware Optimization | 1-2 tuần | Phase 2, 3 | ⏳ Pending |
| **Phase 7** | Integration & Testing | 2-3 tuần | Phase 4, 5, 6 | ⏳ Pending |
| **Phase 8** | Deployment & Monitoring | 1-2 tuần | Phase 7 | ⏳ Pending |

**Tổng thời gian dự kiến:** 12-20 tuần (~3-5 tháng)

---

## 3. Chi tiết từng Phase

### Phase 1: Setup & Infrastructure

**Thời gian:** 1-2 tuần  
**Dependencies:** Không  
**Priority:** Critical

#### Mục tiêu
- Setup môi trường phát triển
- Cấu hình Docker và các services cơ bản
- Setup database và storage
- Cài đặt và cấu hình Ollama

#### Deliverables
- [ ] Docker Compose configuration
- [ ] PostgreSQL database schema
- [ ] MinIO object storage setup
- [ ] Redis message queue setup
- [ ] Ollama service với model Qwen2.5-7B-Instruct
- [ ] Database migration scripts
- [ ] Environment configuration files
- [ ] Development documentation

#### Key Tasks
1. **Docker Setup**
   - Tạo docker-compose.yml
   - Cấu hình PostgreSQL, Redis, MinIO
   - Setup Ollama container
   - Health checks và monitoring

2. **Database Setup**
   - Thiết kế schema (invoices, line_items, processing_logs)
   - Tạo migration scripts
   - Setup connection pooling
   - Test database connectivity

3. **Ollama Setup**
   - Pull Qwen2.5-7B-Instruct model
   - Test Ollama API
   - Cấu hình model parameters
   - Document integration

4. **Development Environment**
   - Python virtual environment
   - Node.js setup cho frontend
   - Code quality tools (black, ruff, mypy)
   - Git hooks và pre-commit

#### Success Criteria
- [ ] Tất cả Docker services chạy thành công
- [ ] Database connection hoạt động
- [ ] Ollama API accessible và model loaded
- [ ] Development environment sẵn sàng

#### Phase Plan File
- `phase_1_setup_infrastructure.md` - Phase plan
- `phase_1_completion_summary.md` - Completion summary với verification results
- `cleanup_phase_1.md` - Cleanup plan

---

### Phase 2: Backend Core Services

**Thời gian:** 2-3 tuần  
**Dependencies:** Phase 1  
**Priority:** Critical

#### Mục tiêu
- Implement OCR service với PaddleOCR
- Implement LLM service với Ollama
- Implement Information Extraction service
- Implement Validation service
- Tạo FastAPI application structure

#### Deliverables
- [ ] OCR Service (PaddleOCR integration)
- [ ] LLM Service (Ollama integration)
- [ ] Extraction Service (Information extraction)
- [ ] Validation Service (Data validation & normalization)
- [ ] FastAPI application structure
- [ ] API endpoints (invoices, health, system)
- [ ] Pydantic models
- [ ] Unit tests cho services

#### Key Tasks
1. **OCR Service**
   - Integrate PaddleOCR
   - Configure Vietnamese OCR models
   - Implement text detection và recognition
   - Implement table structure analysis (PP-Structure)
   - Error handling và logging

2. **LLM Service**
   - Integrate Ollama client
   - Design prompt templates
   - Implement JSON extraction
   - Error handling và retry logic
   - Caching strategy

3. **Extraction Service**
   - Parse OCR text
   - Extract structured information
   - Map fields to schema
   - Handle edge cases

4. **Validation Service**
   - Date normalization
   - Number formatting
   - Tax ID validation
   - Math validation (totals)
   - Confidence scoring

5. **FastAPI Application**
   - Application structure
   - API endpoints
   - Request/Response models
   - Error handling middleware
   - Authentication (JWT)

#### Success Criteria
- [ ] OCR accuracy >95% trên test dataset
- [ ] LLM extraction accuracy >90%
- [ ] All API endpoints hoạt động
- [ ] Unit tests coverage >80%

#### Phase Plan File
- `phase_2_backend_core_services.md` - Phase plan
- `phase_2_completion_summary.md` - Completion summary với test results
- `cleanup_phase_2.md` - Cleanup plan

---

### Phase 3: Celery Workers & Task Queue

**Thời gian:** 1-2 tuần  
**Dependencies:** Phase 2  
**Priority:** High

#### Mục tiêu
- Setup Celery workers
- Implement background tasks cho OCR và AI extraction
- Implement task queue management
- Setup result backend
- Implement retry và error handling

#### Deliverables
- [ ] Celery application configuration
- [ ] OCR processing task
- [ ] AI extraction task
- [ ] Task queue management
- [ ] Result backend setup
- [ ] Retry và error handling
- [ ] Worker monitoring
- [ ] Integration tests

#### Key Tasks
1. **Celery Setup**
   - Celery app configuration
   - Redis broker setup
   - Result backend configuration
   - Worker configuration

2. **OCR Task**
   - Background OCR processing
   - Image download từ MinIO
   - OCR execution
   - Result storage

3. **AI Extraction Task**
   - Load OCR text từ database
   - Call LLM service
   - Parse và validate results
   - Update invoice status

4. **Task Management**
   - Task prioritization
   - Queue management
   - Retry logic
   - Error handling và logging

5. **Monitoring**
   - Task status tracking
   - Queue monitoring
   - Worker health checks
   - Performance metrics

#### Success Criteria
- [ ] Tasks được queue và process thành công
- [ ] Retry logic hoạt động đúng
- [ ] Queue không bị backlog
- [ ] Worker monitoring hoạt động

#### Phase Plan File
`phase_3_celery_workers_task_queue.md`

---

### Phase 4: PWA Frontend (Invoice Capture)

**Thời gian:** 2-3 tuần  
**Dependencies:** Phase 2  
**Priority:** High

#### Mục tiêu
- Build Progressive Web App cho mobile
- Implement camera capture với jscanify
- Implement client-side image preprocessing
- Implement upload functionality
- Implement offline support

#### Deliverables
- [ ] PWA application structure
- [ ] Camera capture component
- [ ] Document scanner (jscanify integration)
- [ ] Image preprocessing (crop, deskew, enhance)
- [ ] Upload functionality
- [ ] Offline support (Service Worker)
- [ ] PWA manifest và icons
- [ ] Unit tests và E2E tests

#### Key Tasks
1. **PWA Setup**
   - React + Vite setup
   - PWA plugin configuration
   - Service Worker setup
   - Manifest file

2. **Camera Capture**
   - Camera access API
   - Video stream handling
   - Capture functionality
   - Image preview

3. **Document Scanner**
   - jscanify integration
   - Document detection
   - Perspective correction
   - Image enhancement

4. **Image Processing**
   - Client-side preprocessing
   - Image compression
   - Format conversion
   - Quality optimization

5. **Upload Functionality**
   - API integration
   - Progress tracking
   - Error handling
   - Retry logic

6. **Offline Support**
   - Service Worker implementation
   - Offline queue
   - Sync khi online lại

#### Success Criteria
- [ ] PWA installable trên mobile
- [ ] Camera capture hoạt động tốt
- [ ] Document detection chính xác
- [ ] Upload thành công >95%
- [ ] Offline mode hoạt động

#### Phase Plan File
`phase_4_pwa_frontend_invoice_capture.md`

---

### Phase 5: Admin Dashboard (Review & Approval)

**Thời gian:** 2-3 tuần  
**Dependencies:** Phase 3  
**Priority:** High

#### Mục tiêu
- Build Admin Dashboard với Next.js
- Implement invoice list và filtering
- Implement invoice detail view (side-by-side)
- Implement review và approval workflow
- Implement export functionality

#### Deliverables
- [ ] Next.js Admin Dashboard
- [ ] Invoice list component với filters
- [ ] Invoice detail view (image + form)
- [ ] Review và approval workflow
- [ ] Export functionality (Excel, CSV, JSON)
- [ ] User management (nếu cần)
- [ ] Search và filter functionality
- [ ] Unit tests và E2E tests

#### Key Tasks
1. **Dashboard Setup**
   - Next.js App Router setup
   - Refine framework integration
   - UI components (Shadcn UI)
   - Layout và navigation

2. **Invoice List**
   - List component với pagination
   - Filtering (status, date, MST)
   - Sorting
   - Search functionality

3. **Invoice Detail**
   - Side-by-side layout (Image + Form)
   - Image viewer với zoom/pan
   - Form với editable fields
   - Confidence highlighting
   - Validation indicators

4. **Review Workflow**
   - Review interface
   - Edit functionality
   - Approval workflow
   - Rejection với comments
   - Status updates

5. **Export Functionality**
   - Excel export
   - CSV export
   - JSON export
   - Batch export
   - Custom format support

6. **User Management**
   - Authentication
   - Authorization (RBAC)
   - User roles
   - Activity logging

#### Success Criteria
- [ ] Dashboard load time <2s
- [ ] Invoice list hiển thị đúng
- [ ] Review workflow hoạt động mượt
- [ ] Export thành công
- [ ] User management hoạt động

#### Phase Plan File
`phase_5_admin_dashboard_review_approval.md`

---

### Phase 6: Hardware Optimization

**Thời gian:** 1-2 tuần  
**Dependencies:** Phase 2, 3  
**Priority:** Medium

#### Mục tiêu
- Implement hardware detection
- Optimize cho NVIDIA GPU
- Optimize cho Apple M4 Pro Neural Engine
- Implement CPU fallback
- Performance benchmarking

#### Deliverables
- [ ] Hardware detection service
- [ ] GPU optimization (CUDA)
- [ ] Neural Engine optimization (MPS)
- [ ] CPU fallback mechanism
- [ ] Performance benchmarks
- [ ] Configuration management
- [ ] Documentation

#### Key Tasks
1. **Hardware Detection**
   - Auto-detect available hardware
   - GPU detection (NVIDIA)
   - Neural Engine detection (Apple)
   - CPU fallback detection
   - Device selection logic

2. **GPU Optimization**
   - CUDA setup
   - PaddleOCR GPU configuration
   - Ollama GPU configuration
   - Memory management
   - Batch processing

3. **Neural Engine Optimization**
   - MPS (Metal Performance Shaders) setup
   - PaddleOCR MPS configuration
   - llama.cpp Metal acceleration
   - Memory optimization

4. **CPU Fallback**
   - CPU-only configuration
   - Quantized models
   - Multi-threading optimization
   - Performance tuning

5. **Performance Benchmarking**
   - Latency benchmarks
   - Throughput benchmarks
   - Resource usage monitoring
   - Comparison reports

#### Success Criteria
- [ ] Hardware auto-detection hoạt động
- [ ] GPU performance <10s/hóa đơn
- [ ] Neural Engine performance <15s/hóa đơn
- [ ] CPU fallback <30s/hóa đơn
- [ ] Benchmarks documented

#### Phase Plan File
`phase_6_hardware_optimization.md`

---

### Phase 7: Integration & Testing

**Thời gian:** 2-3 tuần  
**Dependencies:** Phase 4, 5, 6  
**Priority:** Critical

#### Mục tiêu
- Integration testing toàn hệ thống
- End-to-end testing
- Performance testing
- Security testing
- Bug fixing và optimization

#### Deliverables
- [ ] Integration test suite
- [ ] E2E test suite
- [ ] Performance test results
- [ ] Security audit report
- [ ] Bug fixes
- [ ] Performance optimizations
- [ ] Test documentation

#### Key Tasks
1. **Integration Testing**
   - API integration tests
   - Worker integration tests
   - Database integration tests
   - Frontend-Backend integration
   - Third-party service integration

2. **End-to-End Testing**
   - Full invoice processing flow
   - Upload → OCR → Extraction → Review → Approval
   - Error scenarios
   - Edge cases
   - User workflows

3. **Performance Testing**
   - Load testing
   - Stress testing
   - Latency testing
   - Throughput testing
   - Resource usage testing

4. **Security Testing**
   - Authentication testing
   - Authorization testing
   - Input validation testing
   - SQL injection testing
   - XSS testing
   - File upload security

5. **Bug Fixing**
   - Identify và fix bugs
   - Performance optimization
   - Code refactoring
   - Documentation updates

#### Success Criteria
- [ ] Tất cả integration tests pass
- [ ] E2E tests pass
- [ ] Performance targets đạt được
- [ ] Security audit passed
- [ ] Critical bugs fixed

#### Phase Plan File
`phase_7_integration_testing.md`

---

### Phase 8: Deployment & Monitoring

**Thời gian:** 1-2 tuần  
**Dependencies:** Phase 7  
**Priority:** Critical

#### Mục tiêu
- Production deployment
- Monitoring và logging setup
- Backup và disaster recovery
- Documentation
- Training và handover

#### Deliverables
- [ ] Production deployment
- [ ] Monitoring setup (Prometheus, Grafana)
- [ ] Logging setup (ELK hoặc Loki)
- [ ] Backup strategy
- [ ] Disaster recovery plan
- [ ] Production documentation
- [ ] User training materials
- [ ] Handover documentation

#### Key Tasks
1. **Production Deployment**
   - Production Docker setup
   - Environment configuration
   - SSL/TLS setup
   - Domain và DNS
   - Load balancing (nếu cần)

2. **Monitoring**
   - Application monitoring
   - Infrastructure monitoring
   - Performance monitoring
   - Error tracking
   - Alerting setup

3. **Logging**
   - Centralized logging
   - Log aggregation
   - Log retention
   - Log analysis

4. **Backup & Recovery**
   - Database backup strategy
   - Object storage backup
   - Backup automation
   - Recovery procedures
   - Disaster recovery testing

5. **Documentation**
   - Production deployment guide
   - Operations manual
   - Troubleshooting guide
   - API documentation
   - User guide

6. **Training & Handover**
   - User training
   - Admin training
   - Technical handover
   - Support documentation

#### Success Criteria
- [ ] Production deployment thành công
- [ ] Monitoring hoạt động
- [ ] Backup strategy implemented
- [ ] Documentation complete
- [ ] Training completed

#### Phase Plan File
`phase_8_deployment_monitoring.md`

---

## 4. Timeline Tổng thể

### Gantt Chart Overview

```
Week 1-2:   Phase 1 - Setup & Infrastructure
Week 3-5:   Phase 2 - Backend Core Services
Week 6-7:   Phase 3 - Celery Workers & Task Queue
Week 8-10:  Phase 4 - PWA Frontend (parallel với Phase 3)
Week 11-13: Phase 5 - Admin Dashboard
Week 14-15: Phase 6 - Hardware Optimization
Week 16-18: Phase 7 - Integration & Testing
Week 19-20: Phase 8 - Deployment & Monitoring
```

### Critical Path

```
Phase 1 → Phase 2 → Phase 3 → Phase 7 → Phase 8
         ↓
      Phase 4 ────┘
         ↓
      Phase 5 ────┘
         ↓
      Phase 6 ────┘
```

### Parallel Work Opportunities

- **Phase 4** có thể bắt đầu sau Phase 2 (không cần Phase 3)
- **Phase 6** có thể làm song song với Phase 4 và 5
- **Testing** có thể bắt đầu sớm trong mỗi phase

---

## 5. Milestones

### Milestone 1: Infrastructure Ready (End of Phase 1)
- ✅ Docker services running
- ✅ Database setup complete
- ✅ Ollama configured
- ✅ Development environment ready

### Milestone 2: Core Services Complete (End of Phase 2)
- ✅ OCR service working
- ✅ LLM service working
- ✅ Extraction service working
- ✅ API endpoints functional

### Milestone 3: Processing Pipeline Complete (End of Phase 3)
- ✅ Background processing working
- ✅ Task queue operational
- ✅ End-to-end processing flow

### Milestone 4: Frontend Complete (End of Phase 4 & 5)
- ✅ PWA functional
- ✅ Admin dashboard functional
- ✅ User workflows complete

### Milestone 5: Optimized System (End of Phase 6)
- ✅ Hardware optimization complete
- ✅ Performance targets met

### Milestone 6: Production Ready (End of Phase 7)
- ✅ All tests passing
- ✅ Performance validated
- ✅ Security validated

### Milestone 7: Deployed (End of Phase 8)
- ✅ Production deployment
- ✅ Monitoring active
- ✅ System operational

---

## 6. Risk Management

### High-Risk Items

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| OCR accuracy không đạt mục tiêu | High | Medium | Fine-tune với dataset Việt Nam, backup plan với alternative OCR |
| LLM extraction không chính xác | High | Medium | Prompt engineering, validation rules, human review workflow |
| Performance không đạt target | High | Low | Hardware optimization, caching, batch processing |
| Integration issues | Medium | Medium | Early integration testing, API versioning |
| Hardware compatibility | Medium | Low | Auto-detection, fallback mechanisms |

### Mitigation Strategies

1. **Early Prototyping:** Test OCR và LLM sớm trong Phase 1
2. **Incremental Development:** Phát triển từng phần và test ngay
3. **Continuous Testing:** Test liên tục trong mỗi phase
4. **Backup Plans:** Có alternative solutions cho critical components
5. **Regular Reviews:** Review tiến độ hàng tuần

---

## 7. Success Criteria Tổng thể

### Functional Requirements
- [ ] Upload invoice qua PWA
- [ ] OCR processing với accuracy >95%
- [ ] AI extraction với accuracy >90%
- [ ] Review và approval workflow
- [ ] Export functionality
- [ ] Hardware optimization

### Non-Functional Requirements
- [ ] API response time <2s
- [ ] End-to-end processing <10s (GPU), <30s (CPU)
- [ ] System uptime >99.5%
- [ ] Support 1000+ invoices/day
- [ ] Security compliance

### Quality Requirements
- [ ] Code coverage >80%
- [ ] All tests passing
- [ ] Documentation complete
- [ ] Performance benchmarks met
- [ ] Security audit passed

---

## 8. Resource Requirements

### Team Composition
- **Backend Developer:** 1-2 người
- **Frontend Developer:** 1-2 người
- **DevOps Engineer:** 0.5-1 người (part-time)
- **QA Engineer:** 0.5-1 người (part-time)
- **Project Manager:** 0.5 người (part-time)

### Infrastructure
- **Development:** Local machines với Docker
- **Staging:** Cloud server hoặc on-premise
- **Production:** Cloud server với GPU support (khuyến nghị)

### Tools & Services
- **Version Control:** Git (GitHub/GitLab)
- **CI/CD:** GitHub Actions hoặc GitLab CI
- **Monitoring:** Prometheus + Grafana
- **Logging:** ELK stack hoặc Loki
- **Documentation:** Markdown + Swagger

---

## 9. Communication & Reporting

### Weekly Status Updates
- Progress report mỗi tuần
- Blockers và risks
- Next week plan

### Phase Reviews
- Phase kickoff meeting
- Mid-phase review
- Phase completion review
- Retrospective

### Documentation Updates
- Update implementation plan sau mỗi phase
- Update phase reports
- Update technical documentation

---

## 10. Appendix

### Phase Plan Template
Mỗi phase sẽ có file plan riêng trong `docs/planning/` với format:
- `phase_<number>_<name>.md`

### Phase Report Template
Sau khi hoàn thành phase, tạo report:
- `phase_<number>_<name>_report.md`

### Cleanup Plan Template
Sau khi hoàn thành phase, tạo cleanup plan:
- `cleanup_phase_<number>.md`

### Commands Reference
- **Start Phase:** `.cursor/commands/start_new_phase.md`
- **Cleanup Phase:** `.cursor/commands/cleanup-phase.md`
- **Setup Feature:** `.cursor/commands/setup-ocr-feature.md`
- **Test System:** `.cursor/commands/test-ocr-system.md`

---

## 11. Change Log

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.0 | 2025-01-XX | Initial implementation plan | Development Team |

---

**Document Control:**
- **Next Review:** Sau mỗi phase completion
- **Approval:** [ ] Technical Lead, [ ] Project Manager

**Status Legend:**
- ⏳ Pending - Chưa bắt đầu
- 🔄 In Progress - Đang thực hiện
- ✅ Completed - Đã hoàn thành
- ⚠️ Blocked - Bị chặn
- ❌ Cancelled - Đã hủy

