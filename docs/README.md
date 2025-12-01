# Tài liệu Dự án AI OCR Hóa đơn Việt Nam

Thư mục này chứa toàn bộ tài liệu kỹ thuật và nghiên cứu cho dự án Hệ thống Tự động hóa Xử lý Hóa đơn Việt Nam với AI OCR.

## Cấu trúc Tài liệu

### 📋 Tài liệu Chính

1. **[BRA.md](./BRA.md)** - Business Requirements Analysis
   - Phân tích yêu cầu kinh doanh
   - Stakeholder analysis
   - Functional và Non-functional requirements
   - Yêu cầu tối ưu phần cứng đa nền tảng

2. **[SA.md](./SA.md)** - Solution Architecture
   - Kiến trúc giải pháp chi tiết
   - Component design
   - Data flow diagrams
   - Infrastructure design
   - Security architecture

3. **[ollama_integration.md](./ollama_integration.md)** - Hướng dẫn Tích hợp Ollama
   - Cài đặt Ollama trên Docker
   - Tích hợp với Backend (FastAPI)
   - Configuration và optimization
   - Testing và troubleshooting

4. **[planning/implementation_plan.md](./planning/implementation_plan.md)** - Kế hoạch Tổng thể Triển khai
   - Master implementation plan
   - 8 phases chính từ setup đến deployment
   - Timeline và dependencies
   - Milestones và success criteria
   - Risk management

### 📚 Tài liệu Nghiên cứu

- **[research/Giải pháp OCR Hóa Đơn Open Source.txt](./research/Giải pháp OCR Hóa Đơn Open Source.txt)**
  - Tài liệu nghiên cứu ban đầu
  - So sánh các công nghệ OCR
  - Đề xuất giải pháp kỹ thuật

## Quy trình Đọc Tài liệu

### Cho Business Analysts / Product Owners
1. Bắt đầu với **[BRA.md](./BRA.md)** để hiểu yêu cầu kinh doanh
2. Xem phần Stakeholder Analysis để hiểu người dùng
3. Review Functional Requirements để xác nhận scope

### Cho Developers
1. Đọc **[BRA.md](./BRA.md)** để hiểu context
2. Nghiên cứu **[SA.md](./SA.md)** để hiểu kiến trúc
3. Xem **[implementation_plan.md](./planning/implementation_plan.md)** để hiểu roadmap
4. Tạo phase plan chi tiết từ master plan
5. Tham khảo **[ollama_integration.md](./ollama_integration.md)** cho phần tích hợp LLM
6. Xem tài liệu nghiên cứu để hiểu lý do lựa chọn công nghệ

### Cho DevOps / System Administrators
1. Xem phần Infrastructure Design trong **[SA.md](./SA.md)**
2. Tham khảo **[ollama_integration.md](./ollama_integration.md)** cho phần Docker setup
3. Review Security Architecture trong **[SA.md](./SA.md)**

## Tài liệu Bổ sung (Sẽ được thêm)

- **API Documentation** - Swagger/OpenAPI specs
- **Database Schema** - ERD và migration scripts
- **Deployment Guide** - Hướng dẫn triển khai production
- **Testing Strategy** - Test plan và test cases
- **Performance Benchmarks** - Kết quả benchmark trên các hardware khác nhau

## Cấu hình Hệ thống

Tất cả cấu hình database và services được lưu trong:
- **Database Config:** [`../database/database.json`](../database/database.json)
  - PostgreSQL connection settings
  - Redis connection settings
  - Qdrant vector database settings

## Tiêu chuẩn Tài liệu

Tất cả tài liệu trong thư mục này tuân thủ các tiêu chuẩn:

- **Format:** Markdown (.md)
- **Version Control:** Git với semantic versioning
- **Language:** Tiếng Việt (có thuật ngữ tiếng Anh khi cần)
- **Structure:** Theo chuẩn Software Development Documentation

## Liên kết Nhanh

### Tài liệu Chính
- [BRA - Business Requirements](./BRA.md)
- [SA - Solution Architecture](./SA.md)
- [Ollama Integration Guide](./ollama_integration.md)
- [Master Implementation Plan](./planning/implementation_plan.md) ⭐
- [Planning Documentation](./planning/README.md)
- [Research Document](./research/Giải pháp OCR Hóa Đơn Open Source.txt)

### Cấu hình
- [Database Configuration](../database/database.json) - Cấu hình PostgreSQL, Redis, Qdrant

## Ghi chú

- Tất cả tài liệu đang ở trạng thái **Draft** và sẽ được cập nhật trong quá trình phát triển
- Mọi thay đổi cần được review và approve trước khi merge vào main branch
- Version history được lưu trong Git commits

---

**Last Updated:** 2025-01-XX  
**Maintained by:** Development Team

