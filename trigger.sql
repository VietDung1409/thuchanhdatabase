DELIMITER //

-- 1. CHẶN BÁN HÀNG NẾU SP NGỪNG KINH DOANH
DROP TRIGGER IF EXISTS TRG_Chan_Ban_Hang_Ngung_Kinh_Doanh //
CREATE TRIGGER TRG_Chan_Ban_Hang_Ngung_Kinh_Doanh
BEFORE INSERT ON CHI_TIET_HOA_DON
FOR EACH ROW
BEGIN
    IF (SELECT trang_thai FROM SAN_PHAM WHERE ma_san_pham = NEW.ma_san_pham) = 'Ngừng kinh doanh' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'LỖI: Sản phẩm này đã ngừng kinh doanh!';
    END IF;
END //

-- 2. TỰ ĐỘNG TRỪ KHO VÀ ĐỔI TRẠNG THÁI 'HẾT HÀNG' KHI BÁN
DROP TRIGGER IF EXISTS TRG_TruTonKho_BanHang //
CREATE TRIGGER TRG_TruTonKho_BanHang
AFTER INSERT ON CHI_TIET_HOA_DON
FOR EACH ROW
BEGIN
    UPDATE SAN_PHAM SET so_luong_ton = so_luong_ton - NEW.so_luong WHERE ma_san_pham = NEW.ma_san_pham;
    IF (SELECT so_luong_ton FROM SAN_PHAM WHERE ma_san_pham = NEW.ma_san_pham) <= 0 THEN
        UPDATE SAN_PHAM SET trang_thai = 'Hết hàng' WHERE ma_san_pham = NEW.ma_san_pham;
    END IF;
END //

-- 3. CỘNG LẠI KHO KHI HỦY HÓA ĐƠN
DROP TRIGGER IF EXISTS trg_hoan_kho_khi_huy_don //
CREATE TRIGGER trg_hoan_kho_khi_huy_don
AFTER UPDATE ON HOA_DON
FOR EACH ROW
BEGIN
    IF NEW.trang_thai = 'Đã hủy' AND OLD.trang_thai != 'Đã hủy' THEN
        UPDATE SAN_PHAM sp
        JOIN CHI_TIET_HOA_DON cthd ON sp.ma_san_pham = cthd.ma_san_pham
        SET sp.so_luong_ton = sp.so_luong_ton + cthd.so_luong
        WHERE cthd.ma_hoa_don = NEW.ma_hoa_don;
    END IF;
END //

-- 4. TỰ ĐỘNG CỘNG TỔNG TIỀN HÓA ĐƠN
DROP TRIGGER IF EXISTS TRG_TuDong_TinhTongTien_HoaDon //
CREATE TRIGGER TRG_TuDong_TinhTongTien_HoaDon
AFTER INSERT ON CHI_TIET_HOA_DON
FOR EACH ROW
BEGIN
    UPDATE HOA_DON SET tong_tien = tong_tien + NEW.thanh_tien WHERE ma_hoa_don = NEW.ma_hoa_don;
END //

-- 5. CHẶN NHẬP HÀNG TỪ NCC ĐÃ NGỪNG HOẠT ĐỘNG
DROP TRIGGER IF EXISTS TRG_Chan_NhapHang_NCC_NgungHoatDong //
CREATE TRIGGER TRG_Chan_NhapHang_NCC_NgungHoatDong
BEFORE INSERT ON PHIEU_NHAP
FOR EACH ROW
BEGIN
    IF (SELECT trang_thai FROM NHA_CUNG_CAP WHERE ma_nha_cung_cap = NEW.ma_nha_cung_cap) = 'Ngừng hoạt động' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'LỖI: Nhà cung cấp đã ngưng hoạt động!';
    END IF;
END //

-- 6. TỰ ĐỘNG CỘNG KHO KHI NHẬP HÀNG THÀNH CÔNG
DROP TRIGGER IF EXISTS TRG_CongTonKho_NhapHang //
CREATE TRIGGER TRG_CongTonKho_NhapHang
AFTER INSERT ON CHI_TIET_PHIEU_NHAP
FOR EACH ROW
BEGIN
    UPDATE SAN_PHAM SET so_luong_ton = so_luong_ton + NEW.so_luong WHERE ma_san_pham = NEW.ma_san_pham;
END //

-- 7. TỰ ĐỘNG ĐỔI TRẠNG THÁI 'ĐANG BÁN' KHI CÓ HÀNG NHẬP VÀO
DROP TRIGGER IF EXISTS TRG_TuDong_CapNhat_TrangThai_SanPham //
CREATE TRIGGER TRG_TuDong_CapNhat_TrangThai_SanPham
BEFORE UPDATE ON SAN_PHAM
FOR EACH ROW
BEGIN
    IF OLD.trang_thai = 'Hết hàng' AND NEW.so_luong_ton > 0 THEN
        SET NEW.trang_thai = 'Đang bán';
    END IF;
END //

-- 8. TRỪ KHO KHI HỦY PHIẾU NHẬP
DROP TRIGGER IF EXISTS TRG_TruKho_Khi_Huy_PhieuNhap //
CREATE TRIGGER TRG_TruKho_Khi_Huy_PhieuNhap
AFTER UPDATE ON PHIEU_NHAP
FOR EACH ROW
BEGIN
    IF NEW.trang_thai = 'Đã hủy' AND OLD.trang_thai != 'Đã hủy' THEN
        UPDATE SAN_PHAM sp
        JOIN CHI_TIET_PHIEU_NHAP ctpn ON sp.ma_san_pham = ctpn.ma_san_pham
        SET sp.so_luong_ton = sp.so_luong_ton - ctpn.so_luong
        WHERE ctpn.ma_phieu_nhap = NEW.ma_phieu_nhap;
    END IF;
END //

DELIMITER ;