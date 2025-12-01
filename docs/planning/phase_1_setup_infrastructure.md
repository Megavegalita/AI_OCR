# Phase 1: Setup & Infrastructure

## Tổng quan
- **Thời gian dự kiến**: Tuần 1-2 (10 ngày làm việc)
- **Mục tiêu**: Setup môi trường phát triển, cấu hình Docker và các services cơ bản, setup database và storage, cài đặt và cấu hình Ollama
- **Phụ thuộc**: Không có (Phase đầu tiên)
- **Priority**: Critical
- **Status**: 🔄 In Progress

## Tóm tắt Kết quả Đã Thực hiện

### Phase Trước
- Không có phase trước (đây là phase đầu tiên)

### Kết quả Hiện tại
- [x] Project structure đã được tạo
- [x] Documentation đã được setup (BRA, SA, Ollama Integration)
- [x] Database configuration đã được tạo (`database/database.json`)
- [x] Development standards đã được định nghĩa
- [x] Master implementation plan đã được tạo

## Kế hoạch Chi tiết

### Task 1: Git Repository Setup

#### Yêu cầu Chức năng
- **Mô tả**: Khởi tạo Git repository và setup version control
- **Input**: Project structure hiện có
- **Output**: Git repository với initial commit
- **Dependencies**: Git đã được cài đặt

#### Yêu cầu Chất lượng
- **Reliability**: 
  - Repository phải có .gitignore đầy đủ
  - Initial commit phải bao gồm tất cả documentation
- **Security**: 
  - Không commit sensitive data (passwords, API keys)
  - .env files phải được ignore

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Verify .gitignore exists
  - **Input**: Check for .gitignore file
  - **Expected Output**: .gitignore file exists với đầy đủ patterns
  - **Priority**: High

- [ ] **Test Case 2**: Verify no sensitive files in repo
  - **Input**: Check git status
  - **Expected Output**: No .env, passwords, API keys in staging
  - **Priority**: High

##### Integration Tests
- [ ] **Integration Test 1**: Git repository initialization
  - **Scenario**: Initialize git repo và verify structure
  - **Steps**: 
    1. Run `git init`
    2. Add .gitignore
    3. Add all files
    4. Create initial commit
  - **Expected Result**: Repository initialized successfully
  - **Priority**: High

#### Deliverables
- [ ] `.gitignore` - Git ignore rules
- [ ] Git repository initialized
- [ ] Initial commit với documentation

---

### Task 2: Docker Setup

#### Yêu cầu Chức năng
- **Mô tả**: Tạo Docker Compose configuration cho tất cả services
- **Input**: Requirements từ SA.md
- **Output**: docker-compose.yml với tất cả services
- **API/Interface**: Docker Compose CLI
- **Dependencies**: Docker và Docker Compose đã được cài đặt

#### Yêu cầu Chất lượng
- **Performance**: 
  - Services start trong < 30 giây
  - Health checks hoạt động đúng
- **Reliability**: 
  - Services restart tự động khi crash
  - Volumes được persist đúng cách
- **Security**: 
  - Không expose sensitive ports ra ngoài
  - Environment variables được quản lý an toàn

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Docker Compose file syntax
  - **Input**: docker-compose.yml
  - **Expected Output**: File valid, no syntax errors
  - **Priority**: High

##### Integration Tests
- [ ] **Integration Test 1**: Start all services
  - **Scenario**: Start tất cả services và verify
  - **Steps**: 
    1. Run `docker-compose up -d`
    2. Wait for services to be healthy
    3. Check service status
  - **Expected Result**: Tất cả services running và healthy
  - **Priority**: High

- [ ] **Integration Test 2**: Service connectivity
  - **Scenario**: Verify services có thể connect với nhau
  - **Steps**: 
    1. Check PostgreSQL accessible từ API container
    2. Check Redis accessible từ workers
    3. Check MinIO accessible từ API
    4. Check Ollama accessible từ workers
  - **Expected Result**: Tất cả connections thành công
  - **Priority**: High

##### E2E Tests
- [ ] **E2E Test 1**: Full stack startup
  - **User Story**: Developer starts development environment
  - **Steps**: 
    1. Run `docker-compose up -d`
    2. Wait for all services
    3. Verify health endpoints
  - **Expected Result**: Tất cả services ready trong < 1 phút
  - **Priority**: High

#### Deliverables
- [ ] `docker-compose.yml` - Docker Compose configuration
- [ ] `.env.example` - Environment variables template
- [ ] `docker/` directory với Dockerfiles (nếu cần)
- [ ] Documentation về Docker setup

---

### Task 3: PostgreSQL Database Setup

#### Yêu cầu Chức năng
- **Mô tả**: Setup PostgreSQL database với schema cho invoices
- **Input**: Database schema design từ SA.md
- **Output**: Database với tables và indexes
- **API/Interface**: PostgreSQL connection string
- **Dependencies**: Docker PostgreSQL container

#### Yêu cầu Chất lượng
- **Performance**: 
  - Connection pool: 5-20 connections
  - Query response time < 100ms cho simple queries
- **Reliability**: 
  - Database backup strategy
  - Connection retry logic
- **Security**: 
  - Strong passwords
  - Connection encryption

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Database schema validation
  - **Input**: SQL migration files
  - **Expected Output**: Schema valid, no syntax errors
  - **Priority**: High

##### Integration Tests
- [ ] **Integration Test 1**: Database connection
  - **Scenario**: Connect to database và verify
  - **Steps**: 
    1. Start PostgreSQL container
    2. Connect using connection string
    3. Run test query
  - **Expected Result**: Connection successful, query returns result
  - **Priority**: High

- [ ] **Integration Test 2**: Schema creation
  - **Scenario**: Create database schema
  - **Steps**: 
    1. Run migration scripts
    2. Verify tables created
    3. Verify indexes created
  - **Expected Result**: All tables và indexes created successfully
  - **Priority**: High

- [ ] **Integration Test 3**: Data operations
  - **Scenario**: Test CRUD operations
  - **Steps**: 
    1. Insert test invoice
    2. Read invoice
    3. Update invoice
    4. Delete invoice
  - **Expected Result**: All operations successful
  - **Priority**: Medium

##### Performance Tests
- [ ] **Performance Test 1**: Connection pool performance
  - **Metric**: Concurrent connections
  - **Target**: Support 20 concurrent connections
  - **Method**: Load test với multiple connections

#### Deliverables
- [ ] `backend/migrations/001_init_schema.sql` - Initial schema
- [ ] `backend/migrations/002_create_indexes.sql` - Indexes
- [ ] Database connection configuration
- [ ] Migration scripts documentation

---

### Task 4: Redis Setup

#### Yêu cầu Chức năng
- **Mô tả**: Setup Redis cho message queue và caching
- **Input**: Redis configuration từ SA.md
- **Output**: Redis service running với proper configuration
- **API/Interface**: Redis connection string
- **Dependencies**: Docker Redis container

#### Yêu cầu Chất lượng
- **Performance**: 
  - Response time < 1ms cho simple operations
  - Support 1000+ operations/second
- **Reliability**: 
  - Persistence enabled
  - Memory limits configured

#### Test Cases

##### Integration Tests
- [ ] **Integration Test 1**: Redis connection
  - **Scenario**: Connect to Redis và verify
  - **Steps**: 
    1. Start Redis container
    2. Connect using redis-cli
    3. Run PING command
  - **Expected Result**: PONG response
  - **Priority**: High

- [ ] **Integration Test 2**: Queue operations
  - **Scenario**: Test queue operations
  - **Steps**: 
    1. Push message to queue
    2. Pop message from queue
    3. Check queue length
  - **Expected Result**: All operations successful
  - **Priority**: High

#### Deliverables
- [ ] Redis configuration trong docker-compose.yml
- [ ] Redis connection documentation
- [ ] Queue structure documentation

---

### Task 5: MinIO Object Storage Setup

#### Yêu cầu Chức năng
- **Mô tả**: Setup MinIO cho object storage (invoice images)
- **Input**: MinIO configuration từ SA.md
- **Output**: MinIO service với buckets configured
- **API/Interface**: MinIO S3-compatible API
- **Dependencies**: Docker MinIO container

#### Yêu cầu Chất lượng
- **Performance**: 
  - Upload time < 2s cho 5MB image
  - Download time < 1s cho 5MB image
- **Reliability**: 
  - Data persistence
  - Backup strategy

#### Test Cases

##### Integration Tests
- [ ] **Integration Test 1**: MinIO connection
  - **Scenario**: Connect to MinIO và verify
  - **Steps**: 
    1. Start MinIO container
    2. Access MinIO console
    3. Create bucket
  - **Expected Result**: Bucket created successfully
  - **Priority**: High

- [ ] **Integration Test 2**: File operations
  - **Scenario**: Test upload và download
  - **Steps**: 
    1. Upload test image
    2. Download test image
    3. Verify file integrity
  - **Expected Result**: Upload và download successful
  - **Priority**: High

#### Deliverables
- [ ] MinIO configuration trong docker-compose.yml
- [ ] Bucket structure documentation
- [ ] MinIO client setup documentation

---

### Task 6: Ollama Setup

#### Yêu cầu Chức năng
- **Mô tả**: Setup Ollama service với Qwen2.5-7B-Instruct model
- **Input**: Ollama configuration từ ollama_integration.md
- **Output**: Ollama service running với model loaded
- **API/Interface**: Ollama HTTP API (port 11434)
- **Dependencies**: Docker Ollama container

#### Yêu cầu Chất lượng
- **Performance**: 
  - Model load time < 2 phút
  - API response time < 5s cho simple prompts
- **Reliability**: 
  - Model persistence
  - Health checks

#### Test Cases

##### Integration Tests
- [ ] **Integration Test 1**: Ollama service startup
  - **Scenario**: Start Ollama và verify
  - **Steps**: 
    1. Start Ollama container
    2. Wait for service ready
    3. Check health endpoint
  - **Expected Result**: Service healthy
  - **Priority**: High

- [ ] **Integration Test 2**: Model loading
  - **Scenario**: Pull và load model
  - **Steps**: 
    1. Pull Qwen2.5-7B-Instruct model
    2. Verify model in list
    3. Test model generation
  - **Expected Result**: Model loaded và working
  - **Priority**: High

- [ ] **Integration Test 3**: API testing
  - **Scenario**: Test Ollama API
  - **Steps**: 
    1. Send test prompt
    2. Receive response
    3. Verify response format
  - **Expected Result**: API returns valid response
  - **Priority**: High

#### Deliverables
- [ ] Ollama configuration trong docker-compose.yml
- [ ] Model setup documentation
- [ ] API integration examples
- [ ] Performance benchmarks

---

### Task 7: Development Environment Setup

#### Yêu cầu Chức năng
- **Mô tả**: Setup Python và Node.js development environments
- **Input**: Requirements từ project_structure.md
- **Output**: Development environment sẵn sàng
- **Dependencies**: Python 3.10+, Node.js 18+

#### Yêu cầu Chất lượng
- **Reliability**: 
  - Virtual environment isolation
  - Dependency management
- **Usability**: 
  - Easy setup process
  - Clear documentation

#### Test Cases

##### Unit Tests
- [ ] **Test Case 1**: Python environment
  - **Input**: Check Python version
  - **Expected Output**: Python 3.10+ installed
  - **Priority**: High

- [ ] **Test Case 2**: Node.js environment
  - **Input**: Check Node.js version
  - **Expected Output**: Node.js 18+ installed
  - **Priority**: High

##### Integration Tests
- [ ] **Integration Test 1**: Python dependencies
  - **Scenario**: Install Python dependencies
  - **Steps**: 
    1. Create virtual environment
    2. Install requirements.txt
    3. Verify installations
  - **Expected Result**: All dependencies installed
  - **Priority**: High

- [ ] **Integration Test 2**: Node.js dependencies
  - **Scenario**: Install Node.js dependencies
  - **Steps**: 
    1. Navigate to frontend directory
    2. Run npm install
    3. Verify installations
  - **Expected Result**: All dependencies installed
  - **Priority**: High

#### Deliverables
- [ ] `backend/requirements.txt` - Python dependencies
- [ ] `backend/requirements-dev.txt` - Development dependencies
- [ ] `frontend/pwa/package.json` - PWA dependencies
- [ ] `frontend/admin/package.json` - Admin dependencies
- [ ] Setup documentation

---

### Task 8: Code Quality Tools Setup

#### Yêu cầu Chức năng
- **Mô tả**: Setup code quality tools (black, ruff, mypy, eslint)
- **Input**: Standards từ python_backend_standards.md và typescript_frontend_standards.md
- **Output**: Code quality tools configured và working
- **Dependencies**: Python và Node.js environments

#### Yêu cầu Chất lượng
- **Reliability**: 
  - Tools run consistently
  - Pre-commit hooks working

#### Test Cases

##### Integration Tests
- [ ] **Integration Test 1**: Python linting
  - **Scenario**: Run linting tools
  - **Steps**: 
    1. Run `ruff check .`
    2. Run `black --check .`
    3. Run `mypy .`
  - **Expected Result**: All tools run successfully
  - **Priority**: Medium

- [ ] **Integration Test 2**: Pre-commit hooks
  - **Scenario**: Test pre-commit hooks
  - **Steps**: 
    1. Install pre-commit
    2. Make test commit
    3. Verify hooks run
  - **Expected Result**: Hooks run automatically
  - **Priority**: Medium

#### Deliverables
- [ ] `.pre-commit-config.yaml` - Pre-commit configuration
- [ ] `pyproject.toml` - Python tool configuration
- [ ] `.eslintrc.json` - ESLint configuration
- [ ] Code quality documentation

---

## Deliverables

### Code
- [ ] `.gitignore` - Git ignore rules
- [ ] `docker-compose.yml` - Docker Compose configuration
- [ ] `.env.example` - Environment variables template
- [ ] `backend/migrations/001_init_schema.sql` - Database schema
- [ ] `backend/migrations/002_create_indexes.sql` - Database indexes
- [ ] `backend/requirements.txt` - Python dependencies
- [ ] `backend/requirements-dev.txt` - Development dependencies
- [ ] `frontend/pwa/package.json` - PWA dependencies
- [ ] `frontend/admin/package.json` - Admin dependencies
- [ ] `.pre-commit-config.yaml` - Pre-commit hooks
- [ ] `pyproject.toml` - Python tool configuration

### Documentation
- [ ] `README.md` - Project README
- [ ] `docs/planning/phase_1_setup_infrastructure.md` - This file
- [ ] `docs/setup/docker_setup.md` - Docker setup guide
- [ ] `docs/setup/database_setup.md` - Database setup guide
- [ ] `docs/setup/ollama_setup.md` - Ollama setup guide
- [ ] `docs/setup/development_environment.md` - Dev environment guide

### Configuration
- [ ] `database/database.json` - Database configuration (already exists)
- [ ] `.env.example` - Environment variables template
- [ ] Docker Compose configuration
- [ ] Code quality tool configurations

### Tests
- [ ] `tests/integration/test_docker_setup.py` - Docker setup tests
- [ ] `tests/integration/test_database_setup.py` - Database setup tests
- [ ] `tests/integration/test_ollama_setup.py` - Ollama setup tests

## Timeline

| Task | Estimated Time | Dependencies | Status |
|------|---------------|--------------|--------|
| Task 1: Git Setup | 0.5 days | - | ⏳ Pending |
| Task 2: Docker Setup | 2 days | Task 1 | ⏳ Pending |
| Task 3: PostgreSQL Setup | 1.5 days | Task 2 | ⏳ Pending |
| Task 4: Redis Setup | 0.5 days | Task 2 | ⏳ Pending |
| Task 5: MinIO Setup | 1 day | Task 2 | ⏳ Pending |
| Task 6: Ollama Setup | 1.5 days | Task 2 | ⏳ Pending |
| Task 7: Dev Environment | 1 day | Task 1 | ⏳ Pending |
| Task 8: Code Quality Tools | 1 day | Task 7 | ⏳ Pending |

**Total Estimated Time:** 9 days (~2 tuần)

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Docker compatibility issues | Medium | Low | Test trên multiple platforms, document requirements |
| Database migration failures | High | Medium | Test migrations thoroughly, có rollback plan |
| Ollama model download fails | Medium | Low | Retry mechanism, alternative models |
| Port conflicts | Low | Medium | Check ports before starting, document port usage |
| Environment variable leaks | High | Low | Use .env.example, never commit .env files |
| Model size too large | Medium | Low | Use quantized models, document disk requirements |

## Success Criteria

- [ ] Git repository initialized và initial commit created
- [ ] Tất cả Docker services chạy thành công và healthy
- [ ] PostgreSQL database schema created và tested
- [ ] Redis connection working và queue operations tested
- [ ] MinIO buckets created và file operations tested
- [ ] Ollama service running với Qwen2.5-7B-Instruct model loaded
- [ ] Development environments (Python, Node.js) setup thành công
- [ ] Code quality tools configured và working
- [ ] Tất cả integration tests pass
- [ ] Documentation complete và up-to-date
- [ ] Không có blocking issues

## Notes

### Hardware Requirements
- **Minimum:** 8GB RAM, 50GB disk space
- **Recommended:** 16GB+ RAM, 100GB+ disk space (cho Ollama model)
- **GPU:** Optional nhưng recommended cho production

### Software Requirements
- Docker 20.10+
- Docker Compose 2.0+
- Python 3.10+
- Node.js 18+
- Git

### Next Phase Preparation
Sau khi hoàn thành Phase 1, chuẩn bị cho Phase 2:
- Review backend structure từ SA.md
- Prepare OCR và LLM integration requirements
- Setup project structure cho backend services

---

**Created:** 2025-01-XX  
**Last Updated:** 2025-01-XX  
**Status:** 🔄 In Progress

