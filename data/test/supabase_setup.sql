# Supabase SQL Setup Script
# Chạy script này trong Supabase SQL Editor để tạo bảng và cấu hình

-- Tạo bảng traffic_data
CREATE TABLE IF NOT EXISTS traffic_data (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL,
    interval_seconds INTEGER,
    frames_analyzed INTEGER,
    total_vehicles_detected INTEGER,
    average_vehicles DECIMAL(10,2),
    vehicle_counts JSONB,
    density_level TEXT CHECK (density_level IN ('low', 'medium', 'high', 'very_high')),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tạo indexes để tăng tốc query
CREATE INDEX IF NOT EXISTS idx_traffic_data_timestamp ON traffic_data(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_traffic_data_density ON traffic_data(density_level);
CREATE INDEX IF NOT EXISTS idx_traffic_data_created ON traffic_data(created_at DESC);

-- Tạo index cho JSONB vehicle_counts
CREATE INDEX IF NOT EXISTS idx_traffic_vehicle_counts ON traffic_data USING GIN (vehicle_counts);

-- Tạo view để xem thống kê theo giờ
CREATE OR REPLACE VIEW hourly_traffic_stats AS
SELECT 
    DATE_TRUNC('hour', timestamp) as hour,
    COUNT(*) as record_count,
    AVG(average_vehicles) as avg_vehicles,
    MAX(total_vehicles_detected) as max_vehicles,
    MIN(total_vehicles_detected) as min_vehicles,
    MODE() WITHIN GROUP (ORDER BY density_level) as most_common_density
FROM traffic_data
GROUP BY DATE_TRUNC('hour', timestamp)
ORDER BY hour DESC;

-- Tạo view thống kê theo ngày
CREATE OR REPLACE VIEW daily_traffic_stats AS
SELECT 
    DATE_TRUNC('day', timestamp) as day,
    COUNT(*) as record_count,
    AVG(average_vehicles) as avg_vehicles,
    SUM(total_vehicles_detected) as total_vehicles,
    MODE() WITHIN GROUP (ORDER BY density_level) as most_common_density
FROM traffic_data
GROUP BY DATE_TRUNC('day', timestamp)
ORDER BY day DESC;

-- Function để lấy thống kê real-time (30 phút gần nhất)
CREATE OR REPLACE FUNCTION get_recent_traffic_stats()
RETURNS TABLE (
    period TEXT,
    avg_vehicles DECIMAL,
    max_vehicles INTEGER,
    current_density TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        'Last 30 minutes'::TEXT,
        AVG(average_vehicles)::DECIMAL,
        MAX(total_vehicles_detected)::INTEGER,
        (SELECT density_level FROM traffic_data 
         WHERE timestamp > NOW() - INTERVAL '30 minutes'
         ORDER BY timestamp DESC LIMIT 1)::TEXT
    FROM traffic_data
    WHERE timestamp > NOW() - INTERVAL '30 minutes';
END;
$$ LANGUAGE plpgsql;

-- Tạo function để cleanup data cũ (giữ 90 ngày)
CREATE OR REPLACE FUNCTION cleanup_old_traffic_data()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM traffic_data
    WHERE timestamp < NOW() - INTERVAL '90 days';
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Comment cho bảng
COMMENT ON TABLE traffic_data IS 'Dữ liệu phân tích giao thông từ AI system';
COMMENT ON COLUMN traffic_data.timestamp IS 'Thời điểm phân tích';
COMMENT ON COLUMN traffic_data.interval_seconds IS 'Khoảng thời gian phân tích (giây)';
COMMENT ON COLUMN traffic_data.frames_analyzed IS 'Số frames đã xử lý';
COMMENT ON COLUMN traffic_data.total_vehicles_detected IS 'Tổng số phương tiện phát hiện';
COMMENT ON COLUMN traffic_data.average_vehicles IS 'Số phương tiện trung bình trên mỗi frame';
COMMENT ON COLUMN traffic_data.vehicle_counts IS 'Số lượng từng loại phương tiện (JSON)';
COMMENT ON COLUMN traffic_data.density_level IS 'Mức độ mật độ giao thông';

-- Enable Row Level Security (RLS) - Optional
-- Bỏ comment nếu muốn bật security
-- ALTER TABLE traffic_data ENABLE ROW LEVEL SECURITY;

-- Tạo policy cho insert (cho phép service role insert)
-- CREATE POLICY "Allow service role to insert" ON traffic_data
--     FOR INSERT
--     WITH CHECK (true);

-- Tạo policy cho select (cho phép tất cả đọc)
-- CREATE POLICY "Allow all to read" ON traffic_data
--     FOR SELECT
--     USING (true);
