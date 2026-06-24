-- View tổng quan tài chính theo ngày
CREATE VIEW VW_Admin_TaiChinh_Ngay AS
SELECT 
    CURDATE() AS ngay,
    (SELECT COALESCE(SUM(tong_tien), 0) FROM HOA_DON WHERE DATE(ngay_lap) = CURDATE() AND trang_thai = 'Hoàn thành') AS doanh_thu,
    (SELECT COALESCE(SUM(tong_tien), 0) FROM PHIEU_NHAP WHERE DATE(ngay_nhap) = CURDATE() AND trang_thai = 'Hoàn thành') AS chi_phi;

-- View Top 5 sản phẩm bán chạy nhất (Dùng cho Admin đánh giá thị hiếu)
CREATE VIEW VW_Admin_Top5_BanChay AS
SELECT sp.ten_san_pham, SUM(ct.so_luong) as tong_so_luong
FROM CHI_TIET_HOA_DON ct
JOIN SAN_PHAM sp ON ct.ma_san_pham = sp.ma_san_pham
GROUP BY sp.ma_san_pham
ORDER BY tong_so_luong DESC
LIMIT 5;

-- View hàng sắp hết (Cảnh báo sớm để nhập hàng)
CREATE VIEW VW_ThuKho_HangSapHet AS
SELECT ma_vach, ten_san_pham, so_luong_ton, muc_ton_toi_thieu 
FROM SAN_PHAM 
WHERE so_luong_ton <= muc_ton_toi_thieu AND trang_thai != 'Ngừng kinh doanh';

-- View lịch sử phiếu nhập (Để Thủ kho tra cứu lại hóa đơn nhập cũ)
CREATE VIEW VW_ThuKho_LichSuNhap AS
SELECT pn.ma_phieu_nhap, ncc.ten_nha_cung_cap, pn.ngay_nhap, pn.tong_tien, pn.trang_thai
FROM PHIEU_NHAP pn
JOIN NHA_CUNG_CAP ncc ON pn.ma_nha_cung_cap = ncc.ma_nha_cung_cap;

-- View danh mục sản phẩm (Chỉ hiển thị giá và trạng thái cho Thu ngân)
CREATE VIEW VW_ThuNgan_TraCuuSanPham AS
SELECT ma_vach, ten_san_pham, don_vi_tinh, gia_hien_tai, trang_thai
FROM SAN_PHAM
WHERE trang_thai != 'Ngừng kinh doanh';


