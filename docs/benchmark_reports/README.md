# Benchmark Reports

Thư mục này chứa các báo cáo benchmark OCR được tạo tự động.

## Cấu trúc báo cáo

Mỗi báo cáo bao gồm:

- **total_images**: Số lượng ảnh được test
- **results**: Kết quả single image performance cho mỗi engine
- **batch_results**: Kết quả batch processing
- **summary**: Tóm tắt (fastest, most text, best throughput)
- **recommendations**: Khuyến nghị dựa trên kết quả

## Các engine được test

1. **vietocr_simple**: VietOCR xử lý toàn bộ ảnh
2. **vietocr_hybrid**: PaddleOCR detection + VietOCR recognition
3. **paddleocr**: PaddleOCR full pipeline

## Cách xem báo cáo

```bash
# Xem báo cáo JSON
cat docs/benchmark_reports/benchmark_YYYYMMDD_HHMMSS.json | python3 -m json.tool

# Hoặc sử dụng API
curl http://localhost:8000/api/v1/benchmark/report
```

## Chạy benchmark mới

```bash
# Sử dụng script
python3 scripts/run_benchmark.py

# Hoặc sử dụng API
curl -X POST http://localhost:8000/api/v1/benchmark/run \
  -H "Content-Type: application/json" \
  -d '{"iterations": 3, "engines": ["vietocr_simple", "vietocr_hybrid", "paddleocr"]}'
```

