# Business Requirements Analysis (BRA)
## Hệ thống Tự động hóa Xử lý Hóa đơn Việt Nam với AI OCR

**Version:** 1.0  
**Date:** 2025-01-XX  
**Status:** Draft  
**Author:** Development Team

---

## 1. Executive Summary

### 1.1. Bối cảnh và Sự cấp thiết

Trong bối cảnh nền kinh tế số của Việt Nam đang tăng trưởng mạnh mẽ, việc chuyển đổi số trong quy trình kế toán và tài chính không còn là một lựa chọn mà là một yêu cầu bắt buộc để duy trì lợi thế cạnh tranh. Đặc biệt, sự ra đời và thực thi của Thông tư 78/2021/TT-BTC và Nghị định 123/2020/NĐ-CP về hóa đơn điện tử đã tạo ra một khung pháp lý chuẩn hóa, thúc đẩy doanh nghiệp chuyển dịch hoàn toàn sang quản lý chứng từ số.

Tuy nhiên, thực tế vận hành tại các doanh nghiệp Việt Nam cho thấy một "khoảng trống số hóa" (digital gap) đáng kể nằm ở khâu thu thập và nhập liệu đầu vào. Mặc dù hóa đơn điện tử (E-invoice) có định dạng chuẩn XML, nhưng quy trình thực tế thường liên quan đến việc nhân viên hiện trường nhận được bản in giấy, bản PDF qua email, hoặc ảnh chụp màn hình từ nhà cung cấp.

**Vấn đề hiện tại:**
- Chi phí xử lý thủ công một hóa đơn: 1-3 USD (bao gồm thời gian nhân sự và chi phí cơ hội)
- Rủi ro sai sót cao trong nhập liệu thủ công, đặc biệt với các trường quan trọng (MST, Ký hiệu mẫu số, Tổng tiền)
- Rủi ro pháp lý khi kê khai sai thuế
- Thời gian xử lý chậm, không đáp ứng được nhu cầu báo cáo nhanh

### 1.2. Mục tiêu Dự án

Dự án nhằm xây dựng một hệ thống OCR (Optical Character Recognition) chuyên dụng cho hóa đơn Việt Nam với các mục tiêu:

1. **Tự động hóa quy trình nhập liệu:** Giảm 90% thời gian nhập liệu thủ công
2. **Tăng độ chính xác:** Đạt độ chính xác >95% cho OCR tiếng Việt
3. **Tối ưu chi phí:** Sử dụng công nghệ Open Source để giảm chi phí bản quyền
4. **Khả năng mở rộng:** Hỗ trợ xử lý hàng nghìn hóa đơn/ngày
5. **Đa nền tảng:** Hỗ trợ triển khai trên nhiều loại phần cứng (CPU, NVIDIA GPU, Apple M4 Pro Neural Engine)

### 1.3. Phạm vi Dự án

**Trong phạm vi:**
- Xử lý hóa đơn điện tử và hóa đơn giấy của Việt Nam
- Hỗ trợ các định dạng: Ảnh (JPEG, PNG), PDF
- Trích xuất thông tin cơ bản: Header, Body (line items), Footer
- Tích hợp với hệ thống kế toán/ERP hiện có qua API

**Ngoài phạm vi:**
- Xử lý hóa đơn nước ngoài (chỉ tập trung vào hóa đơn Việt Nam)
- Xử lý hóa đơn viết tay (chỉ hỗ trợ hóa đơn in)
- Tích hợp trực tiếp với hệ thống thuế của cơ quan thuế (chỉ cung cấp dữ liệu chuẩn)

---

## 2. Stakeholder Analysis

### 2.1. Đối tượng Sử dụng (User Personas)

#### 2.1.1. Nhân viên Hiện trường (Field Submitter)
**Đặc điểm:**
- Nhân viên kinh doanh, tài xế, nhân viên mua hàng
- Thường xuyên di chuyển, sử dụng thiết bị di động
- Kết nối internet không ổn định (3G/4G)
- Không có kỹ năng chuyên sâu về công nghệ/kế toán

**Nỗi đau (Pain Points):**
- Phải giữ lại hóa đơn giấy, dễ làm mất hoặc hư hỏng
- Cuối tháng phải tập hợp về văn phòng để làm thủ tục thanh toán
- Hóa đơn bị mờ, rách gây khó khăn trong xử lý

**Yêu cầu hệ thống:**
- Tính tiện lợi: Công cụ "chụp và quên" (capture and forget)
- Không cần cài đặt ứng dụng nặng qua App Store/Google Play
- Hỗ trợ chụp ảnh thông minh: Tự động căn chỉnh, khử nghiêng, tăng cường độ nét
- Hoạt động offline: Cho phép chụp và lưu tạm khi mất mạng

**Giải pháp đề xuất:**
- Progressive Web App (PWA) - không cần cài đặt
- Xử lý ảnh client-side để giảm dung lượng upload
- Service Worker để hỗ trợ offline-first

#### 2.1.2. Kế toán viên (Accountant/Verifier)
**Đặc điểm:**
- Làm việc tại văn phòng trên máy tính để bàn
- Chịu áp lực về độ chính xác số liệu và thời hạn báo cáo thuế
- Cần đối chiếu và kiểm tra dữ liệu trước khi nhập vào hệ thống

**Nỗi đau (Pain Points):**
- Phải nhập lại thông tin từ ảnh vào Excel/ERP
- Mất thời gian đối chiếu giữa ảnh và số liệu nhập
- Khó khăn trong việc phát hiện hóa đơn trùng lặp
- Khó kiểm tra mã số thuế không hợp lệ

**Yêu cầu hệ thống:**
- Tự động hóa tối đa: OCR điền sẵn >90% thông tin
- Giao diện đối soát hiệu quả: Side-by-Side (Ảnh bên trái - Form dữ liệu bên phải)
- Cảnh báo thông minh: Đánh dấu các trường có độ tin cậy thấp
- Validation tự động: Kiểm tra logic (Tổng tiền = Thành tiền + Thuế)
- Tìm kiếm và lọc nhanh: Theo ngày, MST, số hóa đơn
- Export dữ liệu: Excel, CSV, JSON để tích hợp với hệ thống khác

**Giải pháp đề xuất:**
- Dashboard Admin với giao diện Refine/React Admin
- Highlight các trường có confidence score thấp
- Validation rules tự động
- Keyboard shortcuts để tăng tốc độ nhập liệu

#### 2.1.3. Quản trị viên Hệ thống (System Administrator)
**Đặc điểm:**
- Quản lý hạ tầng và vận hành hệ thống
- Quan tâm đến tính ổn định, bảo mật, chi phí vận hành

**Nhu cầu:**
- Hệ thống ổn định, dễ bảo trì
- Chi phí vận hành (TCO) thấp
- Bảo mật dữ liệu tài chính là ưu tiên hàng đầu
- Monitoring và logging đầy đủ
- Khả năng mở rộng khi cần

**Yêu cầu hệ thống:**
- Docker containerization để dễ triển khai
- Monitoring và alerting
- Backup tự động
- Logging chi tiết
- Tài liệu kỹ thuật đầy đủ

---

## 3. Functional Requirements

### 3.1. Ma trận Yêu cầu Chức năng

| ID | Nhóm Chức năng | Mô tả Chi tiết | Mức độ Ưu tiên | Ghi chú Kỹ thuật |
|----|----------------|----------------|----------------|------------------|
| **FR-01** | Thu thập Ảnh (Capture) | Người dùng chụp ảnh qua Camera trên PWA. Hỗ trợ upload file PDF/Image từ thư viện. | Critical | Sử dụng MediaDevices API và thư viện xử lý ảnh Client-side |
| **FR-02** | Tiền xử lý Ảnh (Pre-processing) | Tự động phát hiện biên dạng (Edge Detection), cắt bỏ nền thừa (Cropping), xoay ảnh (Rotation), khử nhiễu (Denoising). | High | Thực hiện tại Client để giảm tải Server và băng thông |
| **FR-03** | OCR Tiếng Việt | Nhận dạng văn bản tiếng Việt chính xác >95% cho chữ in. Hỗ trợ cả font chữ thường và chữ in kim (dot-matrix). | Critical | PaddleOCR (PP-OCRv4) là ứng cử viên hàng đầu |
| **FR-04** | Trích xuất Thông tin (IE) | Trích xuất các trường Key-Value (KV) và Bảng (Table). Tự động map các nhãn đa dạng (e.g., "Thành tiền", "Cộng tiền hàng") về một schema chuẩn. | Critical | Sử dụng LLM (Llama 3/Qwen) cho Semantic Extraction |
| **FR-05** | Chuẩn hóa Dữ liệu | Chuẩn hóa ngày tháng về YYYY-MM-DD. Chuẩn hóa số tiền (loại bỏ dấu phẩy/chấm). Validate MST (10 hoặc 13 số). | High | Kết hợp Regex và Logic code |
| **FR-06** | Lưu trữ & Quản lý | Lưu ảnh gốc và dữ liệu JSON. Quản lý trạng thái xử lý (Pending, Processing, Completed, Failed). | High | MinIO (Ảnh) + PostgreSQL (Data) |
| **FR-07** | Dashboard Đối soát | Giao diện Web Admin cho phép tìm kiếm, xem chi tiết, sửa lỗi OCR thủ công và Export dữ liệu (Excel/API). | High | Sử dụng React Admin Framework (Refine/React-Admin) |
| **FR-08** | Tối ưu Phần cứng | Tự động phát hiện và tối ưu sử dụng GPU (NVIDIA CUDA, Apple M4 Pro Neural Engine). Fallback về CPU khi không có GPU. | High | Xem chi tiết tại phần 3.2 |
| **FR-09** | Tích hợp LLM | Tích hợp Open LLM qua Ollama để xử lý Information Extraction. Hỗ trợ nhiều model (Qwen2.5, Llama 3). | Critical | Xem chi tiết tại tài liệu Ollama Integration |

### 3.2. Yêu cầu Tối ưu Phần cứng Đa Nền tảng

#### 3.2.1. Mục tiêu
Hệ thống phải tự động phát hiện và tối ưu sử dụng phần cứng có sẵn để đạt hiệu năng tốt nhất trên nhiều nền tảng server khác nhau.

#### 3.2.2. Các Nền tảng Hỗ trợ

**1. NVIDIA GPU (CUDA)**
- **Mô tả:** Hỗ trợ GPU NVIDIA với CUDA
- **Model hỗ trợ:** T4, RTX 3060/4060, A100, V100
- **Yêu cầu:** CUDA 11.8+, cuDNN 8.6+
- **Tối ưu:**
  - PaddleOCR: Sử dụng GPU cho Text Detection và Recognition
  - LLM: Sử dụng vLLM hoặc Ollama với GPU acceleration
  - Batch processing: Xử lý nhiều hóa đơn song song trên GPU
- **Hiệu năng kỳ vọng:** 3-5 giây/hóa đơn

**2. Apple M4 Pro với Neural Engine**
- **Mô tả:** Tận dụng Neural Engine của Apple Silicon
- **Yêu cầu:** macOS 14+, PyTorch với MPS support
- **Tối ưu:**
  - PaddleOCR: Sử dụng MPS (Metal Performance Shaders) cho inference
  - LLM: Sử dụng llama.cpp với Metal acceleration
  - CoreML: Chuyển đổi model sang CoreML format nếu có thể
- **Hiệu năng kỳ vọng:** 5-8 giây/hóa đơn

**3. CPU-only Server**
- **Mô tả:** Fallback khi không có GPU
- **Yêu cầu:** CPU 8+ cores, RAM 32GB+
- **Tối ưu:**
  - PaddleOCR: Sử dụng CPU với multi-threading
  - LLM: Sử dụng quantized models (4-bit/5-bit GGUF)
  - Batch processing: Xử lý tuần tự với queue
- **Hiệu năng kỳ vọng:** 15-30 giây/hóa đơn

**4. AMD GPU (ROCm)**
- **Mô tả:** Hỗ trợ GPU AMD với ROCm (tùy chọn)
- **Yêu cầu:** ROCm 5.0+, GPU tương thích
- **Tối ưu:** Tương tự NVIDIA nhưng với ROCm backend
- **Hiệu năng kỳ vọng:** 4-6 giây/hóa đơn

#### 3.2.3. Yêu cầu Chức năng

**FR-08-01: Auto-detection Hardware**
- Hệ thống phải tự động phát hiện loại GPU/hardware có sẵn khi khởi động
- Log thông tin hardware được phát hiện
- Cung cấp API endpoint để kiểm tra trạng thái hardware

**FR-08-02: Dynamic Device Selection**
- Tự động chọn device tối ưu (GPU > Neural Engine > CPU)
- Fallback tự động khi GPU không khả dụng
- Hỗ trợ cấu hình thủ công qua environment variables

**FR-08-03: Resource Management**
- Giới hạn memory usage để tránh OOM (Out of Memory)
- Queue management để tránh quá tải GPU
- Monitoring resource usage (GPU memory, CPU usage)

**FR-08-04: Performance Monitoring**
- Metrics về thời gian xử lý theo từng loại hardware
- Logging chi tiết về device được sử dụng
- Dashboard hiển thị hiệu năng theo hardware type

#### 3.2.4. Implementation Requirements

**Backend (Python/FastAPI):**
```python
# Pseudo-code structure
class HardwareDetector:
    def detect_available_devices() -> List[Device]:
        """Detect available hardware (NVIDIA GPU, M4 Neural Engine, CPU)"""
        pass
    
    def select_optimal_device() -> Device:
        """Select best available device"""
        pass

class OCRService:
    def __init__(self, device: Device):
        """Initialize OCR with optimal device"""
        pass
    
    def process(self, image: bytes) -> OCRResult:
        """Process OCR using selected device"""
        pass
```

**Configuration:**
- Environment variables để override auto-detection
- Config file để cấu hình resource limits
- Docker compose với GPU passthrough support

---

## 4. Non-Functional Requirements

### 4.1. Hiệu năng (Performance)

| Metric | Target | Measurement |
|--------|--------|-------------|
| API Upload Response Time | < 2 giây | Thời gian từ khi upload đến khi nhận response |
| End-to-end Processing Time (GPU) | < 10 giây/trang | Thời gian từ upload đến khi có kết quả OCR + AI |
| End-to-end Processing Time (CPU) | < 30 giây/trang | Fallback khi không có GPU |
| Concurrent Users | 100+ | Số người dùng đồng thời |
| Throughput | 1000+ hóa đơn/giờ | Với GPU server |

### 4.2. Khả năng Mở rộng (Scalability)

- **Horizontal Scaling:** Hỗ trợ scale worker nodes để xử lý nhiều hóa đơn đồng thời
- **Queue-based Architecture:** Sử dụng Redis Queue để phân phối tải
- **Stateless Services:** API và Worker phải stateless để dễ scale
- **Load Balancing:** Hỗ trợ load balancing cho API servers

### 4.3. Bảo mật (Security)

- **TLS Encryption:** Tất cả traffic phải được mã hóa TLS 1.2+
- **Authentication:** JWT-based authentication cho API
- **Authorization:** Role-based access control (RBAC)
- **Data Privacy:** Ảnh hóa đơn chỉ truy cập qua Presigned URL có thời hạn
- **Input Validation:** Validate tất cả input từ client
- **SQL Injection Prevention:** Sử dụng parameterized queries
- **File Upload Security:** Validate file type, size, và scan malware

### 4.4. Tính khả dụng (Availability)

- **Uptime Target:** 99.5% (tương đương ~3.6 giờ downtime/tháng)
- **Offline Support:** PWA hỗ trợ offline-first với Service Worker
- **Graceful Degradation:** Hệ thống vẫn hoạt động khi một số component fail
- **Health Checks:** API health check endpoints
- **Monitoring:** Real-time monitoring và alerting

### 4.5. Khả năng Bảo trì (Maintainability)

- **Documentation:** Tài liệu đầy đủ cho developers và operators
- **Logging:** Structured logging với log levels phù hợp
- **Error Handling:** Comprehensive error handling và reporting
- **Code Quality:** Tuân thủ coding standards (PEP-8, TypeScript best practices)
- **Testing:** Unit tests, integration tests, và end-to-end tests

### 4.6. Khả năng Tương thích (Compatibility)

- **Browser Support:** Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- **Mobile Support:** iOS 14+, Android 10+
- **API Compatibility:** RESTful API với versioning
- **Database:** PostgreSQL 12+
- **Docker:** Docker 20.10+, Docker Compose 2.0+

---

## 5. Data Requirements

### 5.1. Đặc thù Dữ liệu Hóa đơn Việt Nam

#### 5.1.1. Cấu trúc Dữ liệu

**Header:**
- Thông tin người bán: Tên, Địa chỉ, Mã số thuế (MST)
- Thông tin người mua: Tên, Địa chỉ, MST
- Số hóa đơn: Format theo quy định
- Ký hiệu mẫu số: Format theo Thông tư 78/2021 (VD: 1K25DAA)
- Ngày lập: DD/MM/YYYY hoặc DD-MM-YYYY

**Body (Line Items):**
- Bảng chi tiết hàng hóa dịch vụ
- Các cột: Tên hàng, Đơn vị tính, Số lượng, Đơn giá, Thành tiền
- Có thể trải dài nhiều trang
- Các cột có thể bị lệch hoặc dính vào nhau

**Footer:**
- Tổng tiền trước thuế
- Thuế suất (%)
- Tiền thuế
- Tổng thanh toán
- Chữ ký số (nếu có)

#### 5.1.2. Thách thức về Ngôn ngữ

- **Tiếng Việt có dấu:** Dấu câu rất nhỏ, dễ bị nhầm lẫn trong ảnh chất lượng thấp
- **Font đa dạng:** Font chữ thường, chữ in kim (dot-matrix), font Unicode
- **Từ viết tắt:** Nhiều từ viết tắt trong hóa đơn (VD: "Đ/c" = "Địa chỉ")
- **Số tiền:** Format đa dạng (10.000.000, 10,000,000, 10 000 000)

### 5.2. Schema Dữ liệu

**Lưu ý:** Cấu hình kết nối database được lưu trong file [`database/database.json`](../../database/database.json)

```json
{
  "invoice_id": "uuid",
  "invoice_serial": "1K25DAA",
  "invoice_number": "0012345",
  "date": "2024-10-05",
  "seller": {
    "name": "Công ty ABC",
    "tax_id": "0123456789",
    "address": "123 Đường XYZ, Quận 1, TP.HCM"
  },
  "buyer": {
    "name": "Công ty DEF",
    "tax_id": "9876543210"
  },
  "total_amount_pre_tax": 10000000,
  "tax_rate": 10,
  "tax_amount": 1000000,
  "total_amount": 11000000,
  "line_items": [
    {
      "name": "Sản phẩm A",
      "unit": "cái",
      "quantity": 10,
      "unit_price": 1000000,
      "amount": 10000000
    }
  ],
  "status": "COMPLETED",
  "confidence_score": 0.95,
  "created_at": "2024-10-05T10:00:00Z",
  "updated_at": "2024-10-05T10:00:05Z"
}
```

---

## 6. Integration Requirements

### 6.1. External Systems Integration

**6.1.1. ERP/Accounting Systems**
- RESTful API để export dữ liệu
- Webhook để notify khi hóa đơn được duyệt
- Format: JSON, CSV, Excel

**6.1.2. Tax Authority Systems (Future)**
- Format dữ liệu chuẩn theo quy định
- Không tích hợp trực tiếp trong phase 1

### 6.2. Internal Integration Points

- **Frontend ↔ Backend API:** RESTful API với JSON
- **Backend API ↔ Worker:** Redis Queue (Celery)
- **Worker ↔ LLM Service:** HTTP API (Ollama)
- **Backend ↔ Database:** PostgreSQL với asyncpg
- **Backend ↔ Object Storage:** MinIO S3-compatible API

**Cấu hình Database:** Xem file [`database/database.json`](../../database/database.json) để cấu hình kết nối PostgreSQL, Redis, và Qdrant.

---

## 7. Constraints and Assumptions

### 7.1. Constraints

- **Budget:** Ưu tiên sử dụng Open Source để giảm chi phí
- **Timeline:** MVP trong 4 tuần
- **Infrastructure:** Có thể triển khai trên cloud hoặc on-premise
- **Compliance:** Tuân thủ quy định về bảo mật dữ liệu tài chính

### 7.2. Assumptions

- Người dùng có thiết bị di động với camera
- Kết nối internet ổn định (ít nhất là 3G)
- Hóa đơn là bản in, không phải viết tay
- Hóa đơn tuân thủ format chuẩn của Việt Nam

---

## 8. Success Criteria

### 8.1. Business Success Criteria

- Giảm 90% thời gian nhập liệu thủ công
- Độ chính xác OCR >95% cho hóa đơn tiêu chuẩn
- Xử lý được 1000+ hóa đơn/ngày
- User satisfaction >80%

### 8.2. Technical Success Criteria

- API response time < 2 giây
- End-to-end processing < 10 giây (với GPU)
- System uptime >99.5%
- Zero data loss
- Successful deployment trên ít nhất 2 loại hardware khác nhau

---

## 9. Risks and Mitigation

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| OCR accuracy không đạt mục tiêu | High | Medium | Fine-tune model với dataset Việt Nam, sử dụng LLM để validate |
| Performance không đáp ứng | High | Low | Tối ưu hardware, caching, batch processing |
| Security breach | Critical | Low | Encryption, authentication, regular security audits |
| Integration issues | Medium | Medium | API versioning, comprehensive testing |
| Hardware compatibility | Medium | Low | Auto-detection, fallback mechanisms |

---

## 10. Appendix

### 10.1. Glossary

- **BRA:** Business Requirements Analysis
- **OCR:** Optical Character Recognition
- **LLM:** Large Language Model
- **PWA:** Progressive Web App
- **MST:** Mã số thuế (Tax ID)
- **KIE:** Key Information Extraction
- **TCO:** Total Cost of Ownership

### 10.2. Configuration Files

- **Database Configuration:** [`database/database.json`](../../database/database.json)
  - Cấu hình kết nối PostgreSQL
  - Cấu hình kết nối Redis (Message Queue)
  - Cấu hình kết nối Qdrant (Vector Database - nếu sử dụng)

### 10.3. References

- Thông tư 78/2021/TT-BTC về hóa đơn điện tử
- Nghị định 123/2020/NĐ-CP về hóa đơn điện tử
- PaddleOCR Documentation
- FastAPI Documentation
- Ollama Documentation

---

**Document Control:**
- **Version History:**
  - v1.0 (2025-01-XX): Initial draft

**Approval:**
- [ ] Product Owner
- [ ] Technical Lead
- [ ] Business Analyst

