-- PHẦN 2: INDEXES (TỐI ƯU HÓA TỐC ĐỘ TRUY VẤN)
-- 1. Index cho mã vạch sản phẩm (Cực kỳ quan trọng)
-- Giúp Thu ngân quét mã vạch hoặc nhập mã vạch sản phẩm để bán hàng/nhập kho 
-- mà không cần phải duyệt toàn bộ bảng sản phẩm.
CREATE INDEX IDX_SanPham_MaVach ON SAN_PHAM(ma_vach);

-- 2. Index cho tên sản phẩm
-- Hỗ trợ tìm kiếm nhanh khi Admin hoặc Thủ kho gõ tên để tra cứu 
-- hoặc khi cần thống kê danh sách sản phẩm theo thứ tự tên.
CREATE INDEX IDX_SanPham_TenSanPham ON SAN_PHAM(ten_san_pham);

-- 3. Index cho ngày lập hóa đơn
-- Tối ưu cho báo cáo doanh thu theo ngày, tháng, năm.
-- Giúp database lọc nhanh các hóa đơn trong khoảng thời gian xác định.
CREATE INDEX IDX_HoaDon_NgayLap ON HOA_DON(ngay_lap);

-- 4. Index cho ngày nhập hàng (PhieuNhap)
-- Giúp Admin xem báo cáo chi phí nhập hàng theo khoảng thời gian nhanh chóng, 
-- tương tự như chỉ mục của bảng Hóa đơn.
CREATE INDEX IDX_PhieuNhap_NgayNhap ON PHIEU_NHAP(ngay_nhap);

-- 5. Index cho mã sản phẩm trong bảng chi tiết hóa đơn
-- Đây là chìa khóa để tính toán "Top 5 bán chạy" hoặc "Doanh số từng sản phẩm".
-- Giúp database join bảng Chi tiết hóa đơn và Sản phẩm cực nhanh.
CREATE INDEX IDX_ChiTietHD_MaSanPham ON CHI_TIET_HOA_DON(ma_san_pham);