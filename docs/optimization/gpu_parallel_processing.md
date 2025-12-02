# GPU và Parallel Processing Optimization

## Tổng quan

Tài liệu này mô tả cách cấu hình backend để tận dụng tối đa GPU và Neural Engine cho xử lý song song.

## Cấu hình hiện tại

### 1. Celery Worker Concurrency

**Docker (CPU/NVIDIA GPU):**
- Concurrency: 4 workers
- Prefetch multiplier: 1
- Queue: ocr_tasks

**Local macOS (Apple Silicon MPS):**
- Concurrency: 6 workers
- Prefetch multiplier: 1
- Max tasks per child: 50

### 2. GPU Configuration

**Apple Silicon (M4 Pro):**
- Device: MPS (Metal Performance Shaders)
- Neural Engine: Tự động được sử dụng bởi MPS
- Concurrency: 6 workers tối ưu cho Neural Engine

**NVIDIA GPU:**
- Device: CUDA
- Concurrency: Có thể tăng lên 8-16 tùy GPU memory
- Batch processing: Có thể xử lý nhiều ảnh cùng lúc

### 3. Task Processing

- Task acks late: True (đảm bảo task chỉ được ack sau khi hoàn thành)
- Prefetch multiplier: 1 (load balancing tốt hơn)
- Max tasks per child: 50 (tránh memory leaks)

## Tối ưu hóa

### 1. Tăng Concurrency

**Cho Apple Silicon:**
```bash
# Local worker
celery -A app.worker.celery_app worker \
    --concurrency=8 \
    --queues=ocr_tasks
```

**Cho NVIDIA GPU:**
```yaml
# docker-compose.yml
command: celery -A app.worker.celery_app worker \
    --concurrency=8 \
    --queues=ocr_tasks
```

### 2. Batch Processing

Để xử lý nhiều ảnh cùng lúc với GPU:

```python
# Process multiple images in batch
async def process_batch(images: list[Path]) -> list[OCRResult]:
    tasks = [VietOCRServiceSimple.process_image(img) for img in images]
    return await asyncio.gather(*tasks)
```

### 3. GPU Memory Management

**Apple Silicon:**
- MPS tự động quản lý memory
- Không cần cấu hình thêm

**NVIDIA GPU:**
```python
# Limit GPU memory usage
import torch
torch.cuda.set_per_process_memory_fraction(0.8)  # Use 80% of GPU memory
```

### 4. Monitoring

```bash
# Check active tasks
celery -A app.worker.celery_app inspect active

# Check worker stats
celery -A app.worker.celery_app inspect stats

# Monitor GPU usage (macOS)
sudo powermetrics --samplers gpu_power -i 1000

# Monitor GPU usage (NVIDIA)
nvidia-smi -l 1
```

## Best Practices

1. **Concurrency**: 
   - Apple Silicon: 6-8 workers
   - NVIDIA GPU: 8-16 workers (tùy GPU memory)
   - CPU: 2-4 workers

2. **Prefetch Multiplier**: 
   - Luôn đặt = 1 để load balancing tốt

3. **Task Batching**:
   - Xử lý nhiều ảnh cùng lúc khi có GPU
   - Batch size: 4-8 ảnh cho GPU

4. **Memory Management**:
   - Restart workers sau N tasks
   - Monitor memory usage

## Performance Benchmarks

### Apple Silicon M4 Pro (MPS)
- Single image: ~2-5s
- Batch (4 images): ~8-12s
- Throughput: ~0.5-1 image/s per worker

### NVIDIA GPU (CUDA)
- Single image: ~1-3s
- Batch (8 images): ~5-10s
- Throughput: ~2-4 images/s per worker

### CPU
- Single image: ~10-30s
- Batch (2 images): ~20-40s
- Throughput: ~0.1 image/s per worker

## Troubleshooting

### GPU không được sử dụng:
1. Kiểm tra device detection
2. Kiểm tra PyTorch version
3. Kiểm tra logs

### Memory issues:
1. Giảm concurrency
2. Giảm batch size
3. Tăng max-tasks-per-child

### Slow processing:
1. Tăng concurrency
2. Sử dụng GPU
3. Optimize image preprocessing

