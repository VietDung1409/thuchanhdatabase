USE quan_ly_sieu_thi_1;

-- 1. Thêm danh mục (Bảng Cha)
INSERT INTO LOAI_SAN_PHAM (ten_loai) VALUES 
('Đồ uống'),       -- ID 1
('Bánh kẹo'),      -- ID 2
('Gia vị'),        -- ID 3
('Hóa mỹ phẩm'),   -- ID 4
('Đồ gia dụng'),   -- ID 5
('Thực phẩm khô'); -- ID 6

-- 2. Thêm Nhà cung cấp (Bảng Cha)
INSERT INTO NHA_CUNG_CAP (ten_nha_cung_cap, so_dien_thoai, dia_chi) VALUES 
('NCC Coca-Cola', '0901234567', 'Quận 1, HCM'),
('NCC Bánh Kinh Đô', '0912345678', 'Quận 3, HCM'),
('Unilever VN', '02838236655', 'Quận 7, HCM'),
('Công ty Gia Dụng Việt', '0243555666', 'Thanh Xuân, Hà Nội'),
('NCC Thực phẩm sạch', '0988776655', 'Đà Nẵng');

-- 3. Thêm Người dùng (Bảng Cha)
INSERT INTO NGUOI_DUNG (ten_dang_nhap, mat_khau_hash, ho_ten, vai_tro) VALUES 
('admin', '123', 'Nguyễn Quản Lý', 'Admin'),
('thukho', '123', 'Lê Thủ Kho', 'Thu Kho'),
('thungan', '123', 'Trần Thu Ngân', 'Thu Ngan');

-- 4. Thêm Sản phẩm (Bảng Con) - Bây giờ các ma_loai 1-6 đã tồn tại nên không lỗi
INSERT INTO SAN_PHAM (ma_vach, ten_san_pham, ma_loai, gia_hien_tai, so_luong_ton, muc_ton_toi_thieu) VALUES 
('8931234567890', 'Coca Cola 330ml', 1, 10000, 50, 10),
('8931234567891', 'Bánh Gery 100g', 2, 15000, 5, 10),
('8931234567892', 'Nước mắm Nam Ngư', 3, 30000, 0, 5),
('8931234567901', 'Xà phòng OMO', 4, 45000, 100, 20),
('8931234567902', 'Dầu gội Sunsilk', 4, 85000, 80, 15),
('8931234567903', 'Chảo chống dính', 5, 250000, 20, 5),
('8931234567904', 'Mì tôm Hảo Hảo', 6, 4000, 200, 50),
('8931234567905', 'Gạo ST25', 6, 180000, 30, 10);

-- 5. Thêm Phiếu nhập (Dữ liệu giao dịch)
INSERT INTO PHIEU_NHAP (ma_nha_cung_cap, ma_nguoi_dung, tong_tien, trang_thai, ghi_chu) VALUES (1, 2, 500000, 'Hoàn thành', 'Nhập đợt 1');
INSERT INTO CHI_TIET_PHIEU_NHAP (ma_phieu_nhap, ma_san_pham, so_luong, don_gia_nhap, thanh_tien) VALUES (1, 1, 50, 10000, 500000);

INSERT INTO PHIEU_NHAP (ma_nha_cung_cap, ma_nguoi_dung, tong_tien, ngay_nhap, trang_thai) VALUES (3, 2, 1000000, DATE_SUB(NOW(), INTERVAL 5 DAY), 'Hoàn thành');
INSERT INTO CHI_TIET_PHIEU_NHAP (ma_phieu_nhap, ma_san_pham, so_luong, don_gia_nhap, thanh_tien) VALUES (2, 4, 250, 4000, 1000000);

-- 6. Thêm Hóa đơn (Dữ liệu giao dịch)
INSERT INTO HOA_DON (ma_nguoi_dung, tong_tien, trang_thai) VALUES (3, 50000, 'Hoàn thành');
INSERT INTO CHI_TIET_HOA_DON (ma_hoa_don, ma_san_pham, so_luong, don_gia_luc_ban, thanh_tien) VALUES (1, 1, 5, 10000, 50000);

INSERT INTO HOA_DON (ma_nguoi_dung, ngay_lap, tong_tien, trang_thai) VALUES (3, DATE_SUB(NOW(), INTERVAL 1 DAY), 250000, 'Hoàn thành');
INSERT INTO CHI_TIET_HOA_DON (ma_hoa_don, ma_san_pham, so_luong, don_gia_luc_ban, thanh_tien) VALUES (2, 4, 2, 45000, 90000), (2, 5, 2, 80000, 160000);
