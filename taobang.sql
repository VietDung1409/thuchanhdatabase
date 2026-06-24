-- Tạo Database và thiết lập sử dụng
CREATE DATABASE IF NOT EXISTS quan_ly_sieu_thi_1 
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE quan_ly_sieu_thi_1;

-- =======================================================
-- PHẦN 1: TẠO CÁC BẢNG DANH MỤC (KHÔNG CÓ KHÓA NGOẠI)
-- =======================================================

CREATE TABLE LOAI_SAN_PHAM (
    ma_loai INT AUTO_INCREMENT PRIMARY KEY,
    ten_loai VARCHAR(100) NOT NULL,
    trang_thai ENUM('Hoạt động', 'Tạm ẩn') DEFAULT 'Hoạt động'
);

CREATE TABLE NHA_CUNG_CAP (
    ma_nha_cung_cap INT AUTO_INCREMENT PRIMARY KEY,
    ten_nha_cung_cap VARCHAR(200) NOT NULL,
    nguoi_dai_dien VARCHAR(150),
    so_dien_thoai VARCHAR(15),
    dia_chi VARCHAR(300),
    trang_thai ENUM('Hoạt động', 'Ngừng hoạt động') DEFAULT 'Hoạt động',
    ngay_tao DATETIME DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE NGUOI_DUNG (
    ma_nguoi_dung INT AUTO_INCREMENT PRIMARY KEY,
    ten_dang_nhap VARCHAR(50) NOT NULL UNIQUE,
    mat_khau_hash VARCHAR(255) NOT NULL,
    ho_ten VARCHAR(150) NOT NULL,
    vai_tro VARCHAR(50) NOT NULL, -- Ví dụ: 'Admin', 'Thu Ngan', 'Thu Kho'
    trang_thai ENUM('Hoạt động', 'Ngừng hoạt động') DEFAULT 'Hoạt động',
    ngay_tao DATETIME DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- =======================================================
-- PHẦN 2: TẠO CÁC BẢNG NGHIỆP VỤ (CÓ KHÓA NGOẠI)
-- =======================================================

CREATE TABLE SAN_PHAM (
    ma_san_pham INT AUTO_INCREMENT PRIMARY KEY,
    ma_vach VARCHAR(50) UNIQUE,
    ten_san_pham VARCHAR(200) NOT NULL,
    ma_loai INT NOT NULL,
    thuong_hieu VARCHAR(100),
    don_vi_tinh VARCHAR(30),
    gia_hien_tai DECIMAL(15,2) NOT NULL CHECK (gia_hien_tai >= 0),
    so_luong_ton INT DEFAULT 0 CHECK (so_luong_ton >= 0),
    muc_ton_toi_thieu INT DEFAULT 10 CHECK (muc_ton_toi_thieu >= 0),
    trang_thai ENUM('Đang bán', 'Hết hàng', 'Ngừng kinh doanh') DEFAULT 'Đang bán',
    ngay_tao DATETIME DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (ma_loai) REFERENCES LOAI_SAN_PHAM(ma_loai) ON DELETE RESTRICT
);

CREATE TABLE SAN_PHAM_NHA_CUNG_CAP (
    ma_san_pham INT,
    ma_nha_cung_cap INT,
    PRIMARY KEY (ma_san_pham, ma_nha_cung_cap),
    FOREIGN KEY (ma_san_pham) REFERENCES SAN_PHAM(ma_san_pham) ON DELETE CASCADE,
    FOREIGN KEY (ma_nha_cung_cap) REFERENCES NHA_CUNG_CAP(ma_nha_cung_cap) ON DELETE CASCADE
);

CREATE TABLE HOA_DON (
    ma_hoa_don INT AUTO_INCREMENT PRIMARY KEY,
    ma_nguoi_dung INT NOT NULL,
    ngay_lap DATETIME DEFAULT CURRENT_TIMESTAMP,
    tong_tien DECIMAL(15,2) DEFAULT 0 CHECK (tong_tien >= 0),
    trang_thai ENUM('Khởi tạo', 'Lưu tạm', 'Hoàn thành', 'Đã hủy') DEFAULT 'Khởi tạo',
    FOREIGN KEY (ma_nguoi_dung) REFERENCES NGUOI_DUNG(ma_nguoi_dung) ON DELETE RESTRICT
);

CREATE TABLE CHI_TIET_HOA_DON (
    ma_hoa_don INT,
    ma_san_pham INT,
    so_luong INT NOT NULL CHECK (so_luong > 0),
    don_gia_luc_ban DECIMAL(15,2) NOT NULL CHECK (don_gia_luc_ban >= 0),
    thanh_tien DECIMAL(15,2) NOT NULL CHECK (thanh_tien >= 0),
    PRIMARY KEY (ma_hoa_don, ma_san_pham),
    FOREIGN KEY (ma_hoa_don) REFERENCES HOA_DON(ma_hoa_don) ON DELETE CASCADE,
    FOREIGN KEY (ma_san_pham) REFERENCES SAN_PHAM(ma_san_pham) ON DELETE RESTRICT
);

CREATE TABLE PHIEU_NHAP (
    ma_phieu_nhap INT AUTO_INCREMENT PRIMARY KEY,
    ma_nha_cung_cap INT NOT NULL,
    ma_nguoi_dung INT NOT NULL,
    ngay_nhap DATETIME DEFAULT CURRENT_TIMESTAMP,
    tong_tien DECIMAL(15,2) DEFAULT 0 CHECK (tong_tien >= 0),
    trang_thai ENUM('Tạo nháp', 'Hoàn thành', 'Đã hủy') DEFAULT 'Hoàn thành', 
    ghi_chu VARCHAR(500),
    ngay_cap_nhat DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (ma_nha_cung_cap) REFERENCES NHA_CUNG_CAP(ma_nha_cung_cap) ON DELETE RESTRICT,
    FOREIGN KEY (ma_nguoi_dung) REFERENCES NGUOI_DUNG(ma_nguoi_dung) ON DELETE RESTRICT
);

CREATE TABLE CHI_TIET_PHIEU_NHAP (
    ma_phieu_nhap INT,
    ma_san_pham INT,
    so_luong INT NOT NULL CHECK (so_luong > 0),
    don_gia_nhap DECIMAL(15,2) NOT NULL CHECK (don_gia_nhap >= 0),
    thanh_tien DECIMAL(15,2) NOT NULL CHECK (thanh_tien >= 0),
    PRIMARY KEY (ma_phieu_nhap, ma_san_pham),
    FOREIGN KEY (ma_phieu_nhap) REFERENCES PHIEU_NHAP(ma_phieu_nhap) ON DELETE CASCADE,
    FOREIGN KEY (ma_san_pham) REFERENCES SAN_PHAM(ma_san_pham) ON DELETE RESTRICT
);