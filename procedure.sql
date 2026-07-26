DELIMITER //

-- =======================================================
-- 1. PROCEDURE: LẬP PHIẾU NHẬP (Tự động hóa hoàn toàn)
-- =======================================================
CREATE PROCEDURE Proc_Nhap_Kho(
    IN p_ma_ncc INT,
    IN p_ma_nv INT,
    IN p_ma_sp INT,
    IN p_so_luong INT,
    IN p_gia_nhap DECIMAL(15,2),
    IN p_ghi_chu VARCHAR(500)
)
BEGIN
    DECLARE v_ma_phieu INT;
    DECLARE v_thanh_tien DECIMAL(15,2);
    
    SET v_thanh_tien = p_so_luong * p_gia_nhap;

    -- Bắt đầu giao dịch để đảm bảo nếu 1 bước lỗi là rollback tất cả
    START TRANSACTION;
        -- 1. Tạo phiếu nhập
        INSERT INTO PHIEU_NHAP (ma_nha_cung_cap, ma_nguoi_dung, tong_tien, trang_thai, ghi_chu) 
        VALUES (p_ma_ncc, p_ma_nv, v_thanh_tien, 'Hoàn thành', p_ghi_chu);
        
        SET v_ma_phieu = LAST_INSERT_ID();
        
        -- 2. Tạo chi tiết phiếu nhập
        INSERT INTO CHI_TIET_PHIEU_NHAP (ma_phieu_nhap, ma_san_pham, so_luong, don_gia_nhap, thanh_tien) 
        VALUES (v_ma_phieu, p_ma_sp, p_so_luong, p_gia_nhap, v_thanh_tien);
    COMMIT;
END //

-- =======================================================
-- 2. PROCEDURE: BÁN HÀNG (Tạo hóa đơn chi tiết)
-- =======================================================
CREATE PROCEDURE Proc_Tao_Hoa_Don(
    IN p_ma_nv INT,
    IN p_ma_sp INT,
    IN p_so_luong INT,
    IN p_gia_ban DECIMAL(15,2)
)
BEGIN
    DECLARE v_ma_hd INT;
    DECLARE v_thanh_tien DECIMAL(15,2);
    
    SET v_thanh_tien = p_so_luong * p_gia_ban;

    START TRANSACTION;
        -- 1. Tạo hóa đơn
        INSERT INTO HOA_DON (ma_nguoi_dung, tong_tien, trang_thai) 
        VALUES (p_ma_nv, v_thanh_tien, 'Hoàn thành');
        
        SET v_ma_hd = LAST_INSERT_ID();
        
        -- 2. Tạo chi tiết hóa đơn (Trigger sẽ tự động trừ tồn kho và cập nhật tổng tiền)
        INSERT INTO CHI_TIET_HOA_DON (ma_hoa_don, ma_san_pham, so_luong, don_gia_luc_ban, thanh_tien) 
        VALUES (v_ma_hd, p_ma_sp, p_so_luong, p_gia_ban, v_thanh_tien);
    COMMIT;
END //

-- =======================================================
-- 3. PROCEDURE: HỦY GIAO DỊCH (Hủy Hóa đơn hoặc Phiếu nhập)
-- =======================================================
-- Proc này xử lý logic Hủy, các Trigger đã viết trước đó sẽ lo phần cộng/trừ kho
CREATE PROCEDURE Proc_Huy_Giao_Dich(
    IN p_ma_id INT,
    IN p_loai_giao_dich VARCHAR(10) -- 'HD' cho Hóa đơn, 'PN' cho Phiếu nhập
)
BEGIN
    IF p_loai_giao_dich = 'HD' THEN
        UPDATE HOA_DON SET trang_thai = 'Đã hủy' WHERE ma_hoa_don = p_ma_id;
    ELSEIF p_loai_giao_dich = 'PN' THEN
        UPDATE PHIEU_NHAP SET trang_thai = 'Đã hủy' WHERE ma_phieu_nhap = p_ma_id;
    END IF;
END //

DELIMITER ;