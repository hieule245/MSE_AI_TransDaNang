# MSE AI Traffic Da Nang 🚦

Hệ thống phân tích và nhận diện mật độ giao thông thời gian thực sử dụng AI cho thành phố Đà Nẵng.

## 🌟 Tính năng

- ✅ Phân tích video real-time từ camera hoặc file video
- ✅ Nhận diện các loại phương tiện: xe ô tô, xe máy, xe bus, xe tải, xe đạp
- ✅ Phân tích mật độ giao thông (thấp, trung bình, cao, rất cao)
- ✅ Tự động lưu dữ liệu vào Supabase mỗi 5 phút
- ✅ Chạy vĩnh viễn với Docker
- ✅ Logging và monitoring chi tiết
- ✅ Xử lý tối ưu với frame skipping

## 📋 Yêu cầu hệ thống

- Docker và Docker Compose
- Python 3.10+ (nếu chạy không dùng Docker)
- Camera hoặc video source
- Kết nối internet (để lưu dữ liệu vào Supabase)

## 🚀 Cài đặt và Chạy

### 1. Clone hoặc tải project

```bash
cd g:\HRMTs\MSI-AI\Traffic_AI
```

### 2. Cấu hình môi trường

Sao chép file `.env.example` thành `.env`:

```bash
copy .env.example .env
```

Chỉnh sửa file `.env` với thông tin của bạn:

```env
# Supabase Configuration
SUPABASE_URL=https://vasjztdhwkydyyoepmja.supabase.co
SUPABASE_KEY=sb_publishable_HsuYQn58KjJqHD2lZblOGg_K6SE-4m2

# Video Source (0 cho webcam, hoặc đường dẫn video/RTSP URL)
VIDEO_SOURCE=0

# Analysis Configuration
SAVE_INTERVAL=300  # Lưu data mỗi 5 phút
DETECTION_CONFIDENCE=0.5
```

### 3. Tạo bảng trong Supabase

Truy cập Supabase Dashboard và tạo bảng `traffic_data` với schema:

```sql
CREATE TABLE traffic_data (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL,
    interval_seconds INTEGER,
    frames_analyzed INTEGER,
    total_vehicles_detected INTEGER,
    average_vehicles DECIMAL(10,2),
    vehicle_counts JSONB,
    density_level TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tạo index cho tìm kiếm nhanh
CREATE INDEX idx_traffic_data_timestamp ON traffic_data(timestamp DESC);
CREATE INDEX idx_traffic_data_density ON traffic_data(density_level);
```

### 4. Tải model YOLO

```bash
# Tạo thư mục models nếu chưa có
mkdir -p models

# Tải YOLOv8 model (sẽ tự động tải khi chạy lần đầu)
# Hoặc tải thủ công từ: https://github.com/ultralytics/assets/releases
```

### 5. Chạy với Docker (Khuyến nghị)

```bash
# Build và chạy
docker-compose up -d

# Xem logs
docker-compose logs -f traffic-ai

# Dừng ứng dụng
docker-compose down
```

### 6. Chạy trực tiếp với Python (Không dùng Docker)

```bash
# Cài đặt dependencies
pip install -r requirements.txt

# Chạy ứng dụng
cd src
python main.py
```

## 📁 Cấu trúc Project

```
Traffic_AI/
├── config/                 # Configuration files
│   └── settings.py        # Cấu hình chính
├── data/                   # Dữ liệu
│   ├── input/             # Video input
│   └── output/            # Frames đã xử lý
├── logs/                   # Log files
│   └── traffic_ai.log     # Application logs
├── models/                 # AI models
│   └── yolov8n.pt         # YOLOv8 model
├── src/                    # Source code
│   ├── main.py            # Entry point
│   ├── video_processor.py # Xử lý video
│   ├── traffic_analyzer.py# Phân tích giao thông
│   └── database_handler.py# Kết nối Supabase
├── docker-compose.yml      # Docker Compose config
├── Dockerfile             # Docker image definition
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
└── README.md             # Documentation
```

## 🔧 Cấu hình nâng cao

### Thay đổi nguồn video

**Webcam:**
```env
VIDEO_SOURCE=0  # 0 là camera mặc định, 1, 2... cho camera khác
```

**File video:**
```env
VIDEO_SOURCE=/app/data/input/traffic_video.mp4
```

**RTSP Stream:**
```env
VIDEO_SOURCE=rtsp://username:password@192.168.1.100:554/stream
```

### Tùy chỉnh độ nhạy phát hiện

```env
DETECTION_CONFIDENCE=0.5    # Độ tin cậy (0.0 - 1.0)
FRAME_SKIP=2               # Xử lý mỗi N frames
SAVE_INTERVAL=300          # Lưu data mỗi N giây
```

### Cấu hình mật độ giao thông

Chỉnh sửa trong [config/settings.py](config/settings.py):

```python
TRAFFIC_DENSITY_ZONES = {
    "low": (0, 5),           # 0-5 xe
    "medium": (6, 15),       # 6-15 xe
    "high": (16, 30),        # 16-30 xe
    "very_high": (31, float('inf'))  # >30 xe
}
```

## 📊 Dữ liệu lưu trữ

Mỗi 5 phút, hệ thống sẽ lưu vào Supabase:

```json
{
  "timestamp": "2026-01-01T10:30:00+07:00",
  "interval_seconds": 300,
  "frames_analyzed": 450,
  "total_vehicles_detected": 1234,
  "average_vehicles": 15.5,
  "vehicle_counts": {
    "car": 800,
    "motorcycle": 350,
    "bus": 45,
    "truck": 30,
    "bicycle": 9
  },
  "density_level": "high"
}
```

## 🔍 Monitoring

### Xem logs real-time

```bash
# Docker
docker-compose logs -f traffic-ai

# Python trực tiếp
tail -f logs/traffic_ai.log
```

### Kiểm tra container status

```bash
docker-compose ps
docker stats mse_ai_traffic_danang
```

## 🐛 Troubleshooting

### Lỗi kết nối camera
```bash
# Kiểm tra camera có sẵn
ls /dev/video*  # Linux
# Hoặc thử camera index khác: VIDEO_SOURCE=1
```

### Lỗi kết nối Supabase
- Kiểm tra SUPABASE_URL và SUPABASE_KEY
- Đảm bảo bảng `traffic_data` đã được tạo
- Kiểm tra RLS (Row Level Security) policies

### Model không tải được
```bash
# Tải thủ công YOLOv8
cd models
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
```

### Container không khởi động
```bash
# Xem logs chi tiết
docker-compose logs traffic-ai

# Rebuild container
docker-compose down
docker-compose build --no-cache
docker-compose up
```

## 🔒 Bảo mật

- ⚠️ **KHÔNG** commit file `.env` vào Git
- 🔐 Sử dụng API Key có quyền hạn phù hợp
- 🛡️ Cấu hình RLS trong Supabase để bảo vệ dữ liệu
- 🔑 Thay đổi password và API key mặc định

## 📈 Tối ưu hiệu năng

1. **Tăng FRAME_SKIP** nếu CPU yếu (xử lý ít frames hơn)
2. **Giảm DETECTION_CONFIDENCE** để phát hiện nhiều hơn
3. **Sử dụng GPU** nếu có sẵn (cần cấu hình CUDA)
4. **Tăng SAVE_INTERVAL** để giảm tần suất ghi database

## 🤝 Đóng góp

Mọi đóng góp đều được hoan nghênh! Vui lòng:

1. Fork project
2. Tạo branch mới (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Mở Pull Request

## 📝 License

Project này được phát triển cho MSE AI Traffic Da Nang.

## 📞 Liên hệ

- Project: MSE_AI_TransDaNang
- Supabase: https://vasjztdhwkydyyoepmja.supabase.co

## 🙏 Credits

- YOLOv8 by Ultralytics
- OpenCV
- Supabase

---

**Phát triển bởi MSE Team** 🚀
