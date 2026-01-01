# Quick Start Guide - MSE AI Traffic Da Nang

## Bước 1: Chuẩn bị môi trường

### Yêu cầu
- Docker Desktop đã cài đặt và đang chạy
- Kết nối internet

## Bước 2: Cấu hình Supabase

1. Mở Supabase Dashboard: https://vasjztdhwkydyyoepmja.supabase.co
2. Đi đến SQL Editor
3. Copy nội dung file `supabase_setup.sql` và chạy
4. Verify bảng `traffic_data` đã được tạo

## Bước 3: Cấu hình ứng dụng

1. Copy file môi trường:
```powershell
Copy-Item .env.example .env
```

2. Mở file `.env` và kiểm tra cấu hình (đã có sẵn thông tin Supabase)

3. **Quan trọng**: Thay đổi `VIDEO_SOURCE` theo nguồn video của bạn:
   - `VIDEO_SOURCE=0` → Webcam máy tính
   - `VIDEO_SOURCE=rtsp://...` → RTSP stream từ camera IP
   - `VIDEO_SOURCE=/app/data/input/video.mp4` → File video

## Bước 4: Chạy ứng dụng

### Cách 1: Docker (Khuyến nghị)

```powershell
# Build và chạy
docker-compose up -d

# Xem logs để kiểm tra
docker-compose logs -f traffic-ai
```

### Cách 2: Python trực tiếp

```powershell
# Cài đặt dependencies
pip install -r requirements.txt

# Chạy
cd src
python main.py
```

## Bước 5: Kiểm tra hoạt động

1. Xem logs để đảm bảo app đang chạy:
```powershell
docker-compose logs -f traffic-ai
```

2. Kiểm tra Supabase Table Editor sau 5 phút để xem dữ liệu

## Bước 6: Dừng ứng dụng

```powershell
docker-compose down
```

## Xử lý sự cố thường gặp

### Camera không hoạt động
```powershell
# Thử camera index khác
VIDEO_SOURCE=1  # trong .env
```

### Không thấy dữ liệu trong Supabase
- Kiểm tra logs: `docker-compose logs traffic-ai`
- Verify Supabase URL và API Key
- Đảm bảo bảng traffic_data đã được tạo

### Container không khởi động
```powershell
# Xem lỗi chi tiết
docker-compose logs traffic-ai

# Rebuild
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## Cấu trúc dữ liệu lưu vào Supabase

Mỗi 5 phút, bạn sẽ thấy 1 record mới với:
- `timestamp`: Thời gian
- `total_vehicles_detected`: Tổng số xe
- `average_vehicles`: Trung bình số xe/frame
- `vehicle_counts`: Chi tiết từng loại xe (car, motorcycle, bus, truck, bicycle)
- `density_level`: Mức độ (low, medium, high, very_high)

## Tùy chỉnh nhanh

Chỉnh sửa file `.env`:

```env
# Thay đổi tần suất lưu dữ liệu (giây)
SAVE_INTERVAL=300  # Mặc định 5 phút

# Độ nhạy phát hiện (0.0 - 1.0)
DETECTION_CONFIDENCE=0.5  # Giảm để phát hiện nhiều hơn

# Bỏ qua frames để tăng tốc
FRAME_SKIP=2  # Tăng lên nếu CPU yếu
```

Sau khi thay đổi, restart:
```powershell
docker-compose restart traffic-ai
```

---

✅ Xong! Ứng dụng sẽ chạy vĩnh viễn và tự động lưu dữ liệu vào Supabase mỗi 5 phút.
