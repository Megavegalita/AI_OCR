# GPU Setup cho VietOCR

## Tổng quan

VietOCR hỗ trợ GPU acceleration để tăng tốc độ xử lý OCR. Hệ thống tự động detect và sử dụng GPU nếu có sẵn.

## Các loại GPU được hỗ trợ

### 1. NVIDIA GPU (CUDA)
- Yêu cầu: NVIDIA GPU với CUDA support
- PyTorch: Cài đặt với CUDA version
- Device: `cuda`

### 2. Apple Silicon GPU (MPS)
- Yêu cầu: Apple M1/M2/M3/M4 với Neural Engine
- PyTorch: CPU version (MPS support built-in)
- Device: `mps`

### 3. CPU Fallback
- Sử dụng khi không có GPU
- Device: `cpu`

## Cấu hình

### 1. Kiểm tra GPU availability

```bash
# Kiểm tra NVIDIA GPU
nvidia-smi

# Kiểm tra Apple Silicon
system_profiler SPDisplaysDataType
```

### 2. Cấu hình trong Docker

#### Cho NVIDIA GPU:

1. Cài đặt NVIDIA Container Toolkit:
```bash
# Ubuntu/Debian
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

2. Uncomment GPU config trong `docker-compose.yml`:
```yaml
worker-ocr:
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
```

3. Rebuild và restart:
```bash
docker-compose build worker-ocr
docker-compose up -d worker-ocr
```

#### Cho Apple Silicon (MPS):

1. Không cần cấu hình đặc biệt trong Docker
2. PyTorch tự động detect MPS khi chạy trên macOS
3. Đảm bảo `OCR_USE_GPU=true` trong environment

### 3. Cấu hình trong Code

GPU detection tự động trong `vietocr_service.py`:
- Kiểm tra CUDA trước
- Sau đó kiểm tra MPS
- Fallback về CPU nếu không có GPU

## Kiểm tra GPU Usage

### Trong Docker container:

```bash
# Kiểm tra CUDA
docker-compose exec worker-ocr python3 -c "import torch; print('CUDA:', torch.cuda.is_available())"

# Kiểm tra MPS (Apple Silicon)
docker-compose exec worker-ocr python3 -c "import torch; print('MPS:', torch.backends.mps.is_available() if hasattr(torch.backends, 'mps') else False)"

# Kiểm tra device đang sử dụng
docker-compose exec worker-ocr python3 << 'EOF'
import sys
sys.path.insert(0, '/app')
from app.services.vietocr_service import _detect_gpu_device
print("Detected device:", _detect_gpu_device())
EOF
```

### Trong Logs:

```bash
docker-compose logs worker-ocr | grep -i "gpu\|cuda\|mps\|device"
```

## Performance Comparison

| Device | Speed | Notes |
|--------|-------|-------|
| NVIDIA GPU (CUDA) | ~10-50x faster | Best performance |
| Apple Silicon (MPS) | ~5-20x faster | Good for Mac users |
| CPU | Baseline | Slowest but always available |

## Troubleshooting

### GPU không được detect:

1. Kiểm tra PyTorch version:
```bash
docker-compose exec worker-ocr python3 -c "import torch; print(torch.__version__)"
```

2. Kiểm tra CUDA version (cho NVIDIA):
```bash
nvidia-smi
```

3. Kiểm tra logs:
```bash
docker-compose logs worker-ocr | grep -i "gpu\|cuda\|mps"
```

### Performance không cải thiện:

1. Đảm bảo `OCR_USE_GPU=true` trong environment
2. Kiểm tra GPU đang được sử dụng trong logs
3. Kiểm tra GPU memory usage

## Notes

- MPS (Apple Silicon) chỉ hoạt động trên macOS, không hoạt động trong Docker trên Linux
- CUDA yêu cầu NVIDIA GPU và NVIDIA Container Toolkit
- CPU fallback luôn sẵn sàng nếu GPU không khả dụng

