import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime
import json

# ==========================================
# 1. CLASS QUẢN LÝ DATABASE (Động cơ)
# ==========================================
class DatabaseManager:
    def __init__(self):
        self.config = {
            "host": "localhost",
            "user": "root",
            "password": "vietdung123", # Đổi mật khẩu nếu cần
            "database": "quan_ly_sieu_thi_1"
        }
    
    def get_connection(self):
        return mysql.connector.connect(**self.config)

    def fetch_one(self, query, params=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        result = cursor.fetchone()
        conn.close()
        return result

    def fetch_all(self, query, params=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        result = cursor.fetchall()
        conn.close()
        return result

    def execute_proc(self, proc_name, args):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.callproc(proc_name, args)
        conn.commit()
        cursor.close()
        conn.close()
        
    def execute_query(self, query, params=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        last_id = cursor.lastrowid
        conn.close()
        return last_id

    def fetch_proc_one(self, proc_name, args=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.callproc(proc_name, args or ())
        result = None
        for res in cursor.stored_results():
            result = res.fetchone()
            break
        cursor.close()
        conn.close()
        return result

# ==========================================
# 2. CLASS ĐĂNG NHẬP
# ==========================================
class LoginScreen:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.root.title("Hệ Thống Đăng Nhập")
        self.root.geometry("350x250")

        tk.Label(self.root, text="SIÊU THỊ MINI", font=("Helvetica", 16, "bold"), fg="#007bff").pack(pady=20)

        frame_login = tk.Frame(self.root)
        frame_login.pack()

        tk.Label(frame_login, text="Tài khoản:").grid(row=0, column=0, pady=5, sticky="e")
        self.entry_username = tk.Entry(frame_login, width=20)
        self.entry_username.grid(row=0, column=1, pady=5)            
 
        tk.Label(frame_login, text="Mật khẩu:").grid(row=1, column=0, pady=5, sticky="e")
        self.entry_password = tk.Entry(frame_login, show="*", width=20)
        self.entry_password.grid(row=1, column=1, pady=5)

        tk.Button(self.root, text="Đăng Nhập", command=self.xu_ly_dang_nhap, bg="#007bff", fg="white", width=15, font=("Helvetica", 10, "bold")).pack(pady=20)

    def xu_ly_dang_nhap(self):
        tk_nhap = self.entry_username.get()
        mk_nhap = self.entry_password.get()

        if not tk_nhap or not mk_nhap:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập tài khoản và mật khẩu!")
            return

        try:
            sql = "SELECT ma_nguoi_dung, vai_tro, ho_ten FROM NGUOI_DUNG WHERE ten_dang_nhap = %s AND mat_khau_hash = %s AND trang_thai = 'Hoạt động'"
            result = self.app.db.fetch_one(sql, (tk_nhap, mk_nhap))

            if result:
                ma_nv, vai_tro, ho_ten = result
                user_info = {"ma_nv": ma_nv, "ho_ten": ho_ten}
                self.app.switch_screen(vai_tro, user_info)
            else:
                messagebox.showerror("Thất bại", "Tài khoản sai hoặc đã bị khóa!")
        except Exception as e:
            messagebox.showerror("Lỗi Database", "Không thể kết nối đến Database.\n" + str(e))

# ==========================================
# 3. CLASS THU NGÂN
# ==========================================
class CashierScreen:
    def __init__(self, root, app, user_info):
        self.root = root
        self.app = app
        self.user_info = user_info
        self.gio_hang = []
        
        self.root.title("Hệ Thống Thu Ngân")
        self.root.geometry("680x550")

        frame_header = tk.Frame(self.root)
        frame_header.pack(fill="x", padx=10, pady=10)
        
        tk.Label(frame_header, text="MÀN HÌNH BÁN HÀNG", font=("Helvetica", 14, "bold")).pack(side="left")
        tk.Button(frame_header, text="🚪 Đăng Xuất", command=self.app.logout, bg="#6c757d", fg="white").pack(side="right", padx=5)
        tk.Button(frame_header, text="🔍 Tra Cứu Hóa Đơn", command=lambda: self.app.mo_form_tra_cuu("hoa_don"), bg="#6f42c1", fg="white").pack(side="right", padx=5)
        tk.Button(frame_header, text="↩ Hủy HĐ Vừa Tạo", command=self.huy_hd_vua_tao, bg="#dc3545", fg="white").pack(side="right", padx=5)
        tk.Label(self.root, text=f"Thu ngân: {self.user_info['ho_ten']}", fg="blue").pack()

        frame_nhap = tk.Frame(self.root)
        frame_nhap.pack(pady=10)
        
        tk.Label(frame_nhap, text="Mã vạch:").grid(row=0, column=0, padx=5)
        self.entry_mavach = tk.Entry(frame_nhap, width=15)
        self.entry_mavach.grid(row=0, column=1, padx=5)
        
        tk.Label(frame_nhap, text="Số lượng:").grid(row=0, column=2, padx=5)
        self.entry_soluong = tk.Entry(frame_nhap, width=5)
        self.entry_soluong.insert(0, "1")
        self.entry_soluong.grid(row=0, column=3, padx=5)
        
        tk.Button(frame_nhap, text="➕ Thêm vào giỏ", command=self.them_vao_gio, bg="#17a2b8", fg="white").grid(row=0, column=4, padx=5)
        tk.Button(frame_nhap, text="❌ Xóa món chọn", command=self.xoa_khoi_gio, bg="#dc3545", fg="white").grid(row=0, column=5, padx=5)

        columns = ("MaVach", "TenSP", "SoLuong", "DonGia", "ThanhTien")
        self.tree_giohang = ttk.Treeview(self.root, columns=columns, show="headings", height=10)
        for col, text in zip(columns, ["Mã Vạch", "Tên Sản Phẩm", "SL", "Đơn Giá", "Thành Tiền"]):
            self.tree_giohang.heading(col, text=text)
        
        self.tree_giohang.column("MaVach", width=100)
        self.tree_giohang.column("TenSP", width=220)
        self.tree_giohang.column("SoLuong", width=50)
        self.tree_giohang.column("DonGia", width=100)
        self.tree_giohang.column("ThanhTien", width=100)
        self.tree_giohang.pack(pady=10)

        self.lbl_tongtien = tk.Label(self.root, text="Tổng tiền: 0 VNĐ", font=("Helvetica", 12, "bold"), fg="red")
        self.lbl_tongtien.pack()

        tk.Button(self.root, text="💳 THANH TOÁN", command=self.thanh_toan, font=("Helvetica", 12, "bold"), bg="#28a745", fg="white", width=20).pack(pady=15)

    def them_vao_gio(self):
        ma_vach = self.entry_mavach.get()
        so_luong_nhap = self.entry_soluong.get()

        if not ma_vach or not so_luong_nhap.isdigit() or int(so_luong_nhap) <= 0:
            messagebox.showwarning("Lỗi", "Vui lòng nhập đúng mã vạch và số lượng (>0)!")
            return

        so_luong = int(so_luong_nhap)

        try:
            # Dùng View đã tạo, không cần viết JOIN hay WHERE phức tạp
            sql = "SELECT * FROM VW_ThuNgan_TraCuuSanPham WHERE ma_vach = %s"
            sp = self.app.db.fetch_one(sql, (ma_vach,))

            if sp:
                # sp[0]: ma_san_pham, sp[2]: ten, sp[4]: gia, sp[5]: so_luong_ton
                ma_sp, _, ten_sp, _, gia_ban, ton_kho, _ = sp
                
                if so_luong > ton_kho:
                    messagebox.showerror("Hết hàng", f"Trong kho chỉ còn {ton_kho} {ten_sp}!")
                    return
                
                thanh_tien = gia_ban * so_luong
                self.gio_hang.append((ma_sp, ma_vach, ten_sp, so_luong, gia_ban, thanh_tien))
                self.cap_nhat_bang_gio_hang()
            else:
                messagebox.showerror("Lỗi", "Không tìm thấy sản phẩm hoặc đã ngừng kinh doanh!")
        except Exception as e:
            messagebox.showerror("Lỗi Database", str(e))

    def cap_nhat_bang_gio_hang(self):
        for row in self.tree_giohang.get_children():
            self.tree_giohang.delete(row)
        
        tong_tien_hoa_don = 0
        for item in self.gio_hang:
            self.tree_giohang.insert("", "end", values=(item[1], item[2], item[3], f"{item[4]:,.0f}", f"{item[5]:,.0f}"))
            tong_tien_hoa_don += item[5]
            
        self.lbl_tongtien.config(text=f"Tổng tiền: {tong_tien_hoa_don:,.0f} VNĐ")

    def xoa_khoi_gio(self):
        cac_dong_dc_chon = self.tree_giohang.selection()
        if not cac_dong_dc_chon:
            messagebox.showwarning("Cảnh báo", "Vui lòng click chọn một món hàng trên bảng để xóa!")
            return
            
        indices_to_remove = sorted([self.tree_giohang.index(dong) for dong in cac_dong_dc_chon], reverse=True)
        for vi_tri in indices_to_remove:
            self.gio_hang.pop(vi_tri)
            
        self.cap_nhat_bang_gio_hang()

    def thanh_toan(self):
        if not self.gio_hang:
            messagebox.showwarning("Trống", "Chưa có sản phẩm nào trong giỏ!")
            return
            
        try:
            # 1. Đóng gói giỏ hàng thành List Dictionary
            items_list = []
            for item in self.gio_hang:
                ma_sp, _, _, so_luong, gia_ban, _ = item
                items_list.append({
                    "ma_sp": int(ma_sp),
                    "so_luong": int(so_luong),
                    "gia_ban": float(gia_ban)
                })
            
            # Chuyển thành chuỗi JSON
            json_str = json.dumps(items_list)
            
            # 2. Gọi Procedure truyền JSON xuống Database
            self.app.db.execute_proc('Proc_Tao_Hoa_Don_JSON', [self.user_info['ma_nv'], json_str])
            
            messagebox.showinfo("Thành công", "Thanh toán thành công!\nHóa đơn đã được lưu và kho đã được trừ.")
            self.gio_hang.clear()
            self.cap_nhat_bang_gio_hang()
            self.entry_mavach.delete(0, tk.END)
            self.entry_soluong.delete(0, tk.END)
            self.entry_soluong.insert(0, "1")
            
        except Exception as e:
            messagebox.showerror("Lỗi Thanh Toán", f"Lỗi hệ thống hoặc kho hàng:\n{str(e)}")

    def huy_hd_vua_tao(self):
        self.app.huy_giao_dich_vua_tao('HD', self.user_info['ma_nv'])

# ==========================================
# 4. CLASS THỦ KHO
# ==========================================
class WarehouseScreen:
    def __init__(self, root, app, user_info):
        self.root = root
        self.app = app
        self.user_info = user_info
        
        self.root.title("Hệ Thống Quản Lý Kho")
        self.root.geometry("560x450")
        
        frame_header = tk.Frame(self.root)
        frame_header.pack(fill="x", padx=10, pady=10)
        
        tk.Label(frame_header, text="TẠO PHIẾU NHẬP KHO", font=("Helvetica", 14, "bold")).pack(side="left")
        tk.Button(frame_header, text="🚪 Đăng Xuất", command=self.app.logout, bg="#6c757d", fg="white").pack(side="right", padx=5)
        tk.Button(frame_header, text="🔍 Tra Cứu Phiếu Nhập", command=lambda: self.app.mo_form_tra_cuu("phieu_nhap"), bg="#17a2b8", fg="white").pack(side="right", padx=5)
        tk.Button(frame_header, text="↩ Hủy PN Vừa Tạo", command=self.huy_pn_vua_tao, bg="#dc3545", fg="white").pack(side="right", padx=5)
        tk.Label(self.root, text=f"Thủ kho: {self.user_info['ho_ten']}", fg="#0c5460").pack()

        tk.Label(self.root, text="Mã vạch sản phẩm:").pack(pady=5)
        self.entry_mavach_kho = tk.Entry(self.root, width=25)
        self.entry_mavach_kho.pack()
        
        tk.Button(self.root, text="🔍 Kiểm tra", command=self.lay_thong_tin_sp).pack(pady=5)
        
        self.lbl_thongtin_sp = tk.Label(self.root, text="Vui lòng quét mã vạch sản phẩm", font=("Helvetica", 10, "italic"))
        self.lbl_thongtin_sp.pack(pady=5)
        self.lbl_masp_an = tk.Label(self.root, text="")

        frame_nhap_kho = tk.Frame(self.root)
        frame_nhap_kho.pack(pady=10)
        
        tk.Label(frame_nhap_kho, text="Số lượng nhập:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_sl_nhap = tk.Entry(frame_nhap_kho, width=15)
        self.entry_sl_nhap.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(frame_nhap_kho, text="Giá nhập (VNĐ):").grid(row=1, column=0, padx=5, pady=5)
        self.entry_gianhap = tk.Entry(frame_nhap_kho, width=15)
        self.entry_gianhap.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(frame_nhap_kho, text="Mã NCC (Số):").grid(row=2, column=0, padx=5, pady=5)
        self.entry_mancc = tk.Entry(frame_nhap_kho, width=15)
        self.entry_mancc.grid(row=2, column=1, padx=5, pady=5)

        tk.Button(self.root, text="📦 LẬP PHIẾU NHẬP", command=self.tao_phieu_nhap, font=("Helvetica", 11, "bold"), bg="#28a745", fg="white").pack(pady=15)

    def lay_thong_tin_sp(self):
        ma_vach = self.entry_mavach_kho.get()
        try:
            sql = "SELECT ma_san_pham, ten_san_pham, so_luong_ton FROM SAN_PHAM WHERE ma_vach = %s AND trang_thai != 'Ngừng kinh doanh'"
            sp = self.app.db.fetch_one(sql, (ma_vach,))
            
            if sp:
                self.lbl_thongtin_sp.config(text=f"Sản phẩm: {sp[1]} | Tồn kho hiện tại: {sp[2]}", fg="green")
                self.lbl_masp_an.config(text=sp[0])
            else:
                self.lbl_thongtin_sp.config(text="Không tìm thấy mã vạch hoặc đã ngừng KD!", fg="red")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    def tao_phieu_nhap(self):
        ma_sp = self.lbl_masp_an.cget("text")
        so_luong = self.entry_sl_nhap.get()
        gia_nhap = self.entry_gianhap.get()
        ma_ncc = self.entry_mancc.get() 
        
        if not ma_sp or not so_luong.isdigit() or not gia_nhap.isdigit() or not ma_ncc.isdigit():
            messagebox.showwarning("Lỗi", "Vui lòng kiểm tra lại thông tin nhập liệu (Số lượng, Giá, Mã NCC)!")
            return
            
        try:
            self.app.db.execute_proc('Proc_Nhap_Kho', [
                int(ma_ncc),
                int(self.user_info['ma_nv']),
                int(ma_sp),
                int(so_luong),
                float(gia_nhap),
                "Nhập kho tự động từ GUI"
            ])
            
            messagebox.showinfo("Thành công", f"Nhập kho thành công!\nĐã cộng thêm {so_luong} sản phẩm.")
            self.entry_mavach_kho.delete(0, tk.END)
            self.entry_sl_nhap.delete(0, tk.END)
            self.entry_gianhap.delete(0, tk.END)
            self.lbl_thongtin_sp.config(text="Vui lòng quét mã vạch sản phẩm")
            
        except Exception as e:
            messagebox.showerror("Lỗi CSDL", "Có lỗi xảy ra:\n\n" + str(e))

    def huy_pn_vua_tao(self):
        self.app.huy_giao_dich_vua_tao('PN', self.user_info['ma_nv'])

# ==========================================
# 5. CLASS ADMIN
# ==========================================
class AdminScreen:
    def __init__(self, root, app, user_info):
        self.root = root
        self.app = app
        self.user_info = user_info
        
        self.root.title("Hệ Thống Quản Trị - Admin")
        self.root.geometry("500x560")
        
        frame_header = tk.Frame(self.root)
        frame_header.pack(fill="x", padx=10, pady=10)
        tk.Label(frame_header, text="MÀN HÌNH TỔNG QUAN", font=("Helvetica", 14, "bold")).pack(side="left")
        tk.Button(frame_header, text="🚪 Đăng Xuất", command=self.app.logout, bg="#6c757d", fg="white").pack(side="right")
        tk.Label(self.root, text=f"Admin: {self.user_info['ho_ten']}", font=("Helvetica", 11, "bold"), fg="red").pack()
        
        frame_baocao = tk.LabelFrame(self.root, text="Báo Cáo & Tra Cứu", padx=10, pady=10)
        frame_baocao.pack(pady=5, fill="x", padx=20)
        
        tk.Button(frame_baocao, text="📈 Xem Báo Cáo Tài Chính", command=self.xem_bao_cao_tai_chinh, bg="#28a745", fg="white", width=22).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(frame_baocao, text="⚠️ Hàng Cần Nhập", command=self.xem_hang_sap_het, bg="#d39e00", fg="white", width=22).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(frame_baocao, text="🔍 Tra Cứu Hóa Đơn", command=lambda: self.app.mo_form_tra_cuu("hoa_don"), bg="#6f42c1", fg="white", width=22).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(frame_baocao, text="🔍 Tra Cứu Phiếu Nhập", command=lambda: self.app.mo_form_tra_cuu("phieu_nhap"), bg="#17a2b8", fg="white", width=22).grid(row=1, column=1, padx=5, pady=5)
        
        frame_danhmuc = tk.LabelFrame(self.root, text="Quản Lý Danh Mục", padx=10, pady=10)
        frame_danhmuc.pack(pady=5, fill="x", padx=20)
        
        tk.Button(frame_danhmuc, text="💲 Cập Nhật Giá Bán", command=self.mo_form_cap_nhat_gia, bg="#dc3545", fg="white", width=45).pack(pady=5)
        tk.Button(frame_danhmuc, text="🏷️ Khai Báo Sản Phẩm Mới", command=self.mo_form_them_sp, bg="#007bff", fg="white", width=45).pack(pady=5)
        tk.Button(frame_danhmuc, text="🏢 Thêm Nhà Cung Cấp Mới", command=self.mo_form_them_ncc, bg="#007bff", fg="white", width=45).pack(pady=5)
        tk.Button(frame_danhmuc, text="👤 Cấp Tài Khoản Mới", command=self.mo_form_them_user, bg="#17a2b8", fg="white", width=45).pack(pady=5)
        
        self.lbl_kq_admin = tk.Label(self.root, text="", font=("Helvetica", 11, "bold"))
        self.lbl_kq_admin.pack(pady=10)

    # --- Các hàm chức năng Báo Cáo & Tra Cứu ---
    def xem_bao_cao_tai_chinh(self):
        form = tk.Toplevel(self.root)
        form.title("Tra Cứu Báo Cáo Tài Chính")
        form.geometry("380x300")
        
        tk.Label(form, text="Chọn ngày xem báo cáo (YYYY-MM-DD):", font=("Helvetica", 10)).pack(pady=10)
        
        from datetime import date
        today_str = date.today().strftime('%Y-%m-%d')
        ent_ngay = tk.Entry(form, width=20, font=("Helvetica", 12), justify="center")
        ent_ngay.insert(0, today_str)
        ent_ngay.pack(pady=5)
        
        lbl_kq = tk.Label(form, text="", font=("Helvetica", 11, "bold"))
        
        def tra_cuu():
            ngay = ent_ngay.get()
            try:
                import datetime
                datetime.datetime.strptime(ngay, '%Y-%m-%d')
            except ValueError:
                messagebox.showwarning("Lỗi", "Vui lòng nhập ngày đúng định dạng YYYY-MM-DD\nVí dụ: 2024-10-15")
                return
                
            try:
                # Gọi Procedure thay vì View
                result = self.app.db.fetch_proc_one('Proc_Bao_Cao_Tai_Chinh_Ngay', (ngay,))
                
                if result:
                    _, doanh_thu, chi_phi = result
                else:
                    doanh_thu, chi_phi = 0, 0
                    
                doanh_thu = float(doanh_thu) if doanh_thu else 0.0
                chi_phi = float(chi_phi) if chi_phi else 0.0
                loi_nhuan = doanh_thu - chi_phi
                mau_sac = "green" if loi_nhuan >= 0 else "red"
                
                thong_bao = (
                    f"📊 Báo Cáo Ngày: {ngay}\n\n"
                    f"📈 Doanh thu: {doanh_thu:,.0f} VNĐ\n"
                    f"📉 Chi phí:   {chi_phi:,.0f} VNĐ\n"
                    "-----------------------------------\n"
                    f"💰 Lợi nhuận: {loi_nhuan:,.0f} VNĐ"
                )
                lbl_kq.config(text=thong_bao, fg=mau_sac, justify="left")
            except Exception as e:
                messagebox.showerror("Lỗi CSDL", str(e))
                
        tk.Button(form, text="🔍 Tra Cứu", command=tra_cuu, bg="#28a745", fg="white", font=("Helvetica", 10, "bold"), width=15).pack(pady=10)
        lbl_kq.pack(pady=10)

    def xem_hang_sap_het(self):
        try:
            # Sử dụng View VW_ThuKho_HangSapHet đã tạo trong DB
            danh_sach = self.app.db.fetch_all("SELECT ma_vach, ten_san_pham, so_luong_ton, muc_ton_toi_thieu FROM VW_ThuKho_HangSapHet")
            if not danh_sach:
                self.lbl_kq_admin.config(text="✅ Kho hàng ổn định!", fg="green", justify="center")
                return

            self.lbl_kq_admin.config(text=f"⚠️ Có {len(danh_sach)} sản phẩm cần nhập gấp!", fg="#d39e00", justify="center")
            popup = tk.Toplevel(self.root)
            popup.title("Hàng Sắp Hết")
            popup.geometry("550x300")
            
            tree = ttk.Treeview(popup, columns=("MaVach", "TenSP", "TonKho", "MucToiThieu"), show="headings")
            for col, text in zip(("MaVach", "TenSP", "TonKho", "MucToiThieu"), ["Mã Vạch", "Tên SP", "Tồn", "Mức Tối Thiểu"]):
                tree.heading(col, text=text)           
            for row in danh_sach:
                tree.insert("", "end", values=row)
            tree.pack(fill="both", expand=True, padx=10, pady=10)
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    # (mo_form_tra_cuu & xu_ly_huy_don are moved to AppController to be shared by all screens)

    # --- Các hàm chức năng Quản Lý Danh Mục (4 Nút) ---
    def mo_form_cap_nhat_gia(self):
        form = tk.Toplevel(self.root)
        form.title("Cập Nhật Giá Bán")
        form.geometry("380x200")
        
        tk.Label(form, text="Mã vạch SP:").pack(pady=5)
        ent_mavach = tk.Entry(form, width=25)
        ent_mavach.pack()
        
        tk.Label(form, text="Giá bán mới (VNĐ):").pack(pady=5)
        ent_gia = tk.Entry(form, width=25)
        ent_gia.pack()

        def luu_gia():
            mv = ent_mavach.get()
            gia = ent_gia.get()
            if mv and gia.isdigit():
                try:
                    self.app.db.execute_proc('Proc_Cap_Nhat_Gia_Ban', [mv, float(gia)])
                    messagebox.showinfo("Thành công", "Đã cập nhật giá bán mới!")
                    form.destroy()
                except Exception as e:
                    messagebox.showerror("Lỗi CSDL", str(e))
            else:
                messagebox.showwarning("Lỗi", "Vui lòng nhập đúng mã vạch và giá hợp lệ!")

        tk.Button(form, text="Lưu Cập Nhật", command=luu_gia, bg="#dc3545", fg="white").pack(pady=15)

    def mo_form_them_sp(self):
        form = tk.Toplevel(self.root)
        form.title("Khai Báo Sản Phẩm Mới")
        form.geometry("350x450") # Tăng chiều cao lên 1 chút

        # Đã bổ sung "Mã NCC (ID):" vào danh sách
        fields = ["Mã vạch:", "Tên SP:", "Mã loại (ID):", "Thương hiệu:", "Đơn vị tính:", "Giá bán:", "Mức tồn tối thiểu:", "Mã NCC (ID):"]
        entries = {}
        for i, text in enumerate(fields):
            tk.Label(form, text=text).grid(row=i, column=0, padx=10, pady=10, sticky="e")
            ent = tk.Entry(form, width=25)
            ent.grid(row=i, column=1, padx=10)
            entries[text] = ent

        def luu_sp():
            try:
                # GỌI PROCEDURE VỚI ĐẦY ĐỦ 8 THAM SỐ
                self.app.db.execute_proc('Proc_Them_San_Pham', [
                    entries["Mã vạch:"].get(),
                    entries["Tên SP:"].get(),
                    int(entries["Mã loại (ID):"].get()),
                    entries["Thương hiệu:"].get(),
                    entries["Đơn vị tính:"].get(),
                    float(entries["Giá bán:"].get()),
                    int(entries["Mức tồn tối thiểu:"].get()),
                    int(entries["Mã NCC (ID):"].get()) # Truyền thêm Mã NCC
                ])
                messagebox.showinfo("Thành công", "Đã thêm sản phẩm và cấp quyền cho Nhà cung cấp!")
                form.destroy()
            except Exception as e:
                messagebox.showerror("Lỗi CSDL", str(e))

        tk.Button(form, text="Lưu Sản Phẩm", command=luu_sp, bg="#007bff", fg="white").grid(row=len(fields), columnspan=2, pady=20)

    def mo_form_them_ncc(self):
        form = tk.Toplevel(self.root)
        form.title("Thêm Nhà Cung Cấp Mới")
        form.geometry("350x250")

        fields = ["Tên NCC:", "Người đại diện:", "Số điện thoại:", "Địa chỉ:"]
        entries = {}
        for i, text in enumerate(fields):
            tk.Label(form, text=text).grid(row=i, column=0, padx=10, pady=10, sticky="e")
            ent = tk.Entry(form, width=25)
            ent.grid(row=i, column=1, padx=10)
            entries[text] = ent

        def luu_ncc():
            try:
                self.app.db.execute_proc('Proc_Them_Nha_Cung_Cap', [
                    entries["Tên NCC:"].get(), entries["Người đại diện:"].get(),
                    entries["Số điện thoại:"].get(), entries["Địa chỉ:"].get()
                ])
                messagebox.showinfo("Thành công", "Đã thêm nhà cung cấp mới!")
                form.destroy()
            except Exception as e:
                messagebox.showerror("Lỗi CSDL", str(e))

        tk.Button(form, text="Lưu NCC", command=luu_ncc, bg="#007bff", fg="white").grid(row=len(fields), columnspan=2, pady=15)

    def mo_form_them_user(self):
        form = tk.Toplevel(self.root)
        form.title("Cấp Tài Khoản Mới")
        form.geometry("350x250")

        tk.Label(form, text="Tài khoản:").grid(row=0, column=0, pady=10, sticky="e")
        ent_user = tk.Entry(form)
        ent_user.grid(row=0, column=1)

        tk.Label(form, text="Mật khẩu:").grid(row=1, column=0, pady=10, sticky="e")
        ent_pass = tk.Entry(form, show="*")
        ent_pass.grid(row=1, column=1)

        tk.Label(form, text="Họ Tên:").grid(row=2, column=0, pady=10, sticky="e")
        ent_ten = tk.Entry(form)
        ent_ten.grid(row=2, column=1)

        tk.Label(form, text="Vai trò:").grid(row=3, column=0, pady=10, sticky="e")
        vai_tro_cbo = ttk.Combobox(form, values=["Admin", "Thu Ngan", "Thu Kho"], state="readonly")
        vai_tro_cbo.current(1)
        vai_tro_cbo.grid(row=3, column=1)

        def luu_user():
            try:
                self.app.db.execute_proc('Proc_Them_Tai_Khoan', [
                    ent_user.get(), ent_pass.get(), ent_ten.get(), vai_tro_cbo.get()
                ])
                messagebox.showinfo("Thành công", "Đã tạo tài khoản mới!")
                form.destroy()
            except Exception as e:
                messagebox.showerror("Lỗi CSDL", str(e))

        tk.Button(form, text="Tạo Tài Khoản", command=luu_user, bg="#17a2b8", fg="white").grid(row=4, columnspan=2, pady=15)

# ==========================================
# 6. APP CONTROLLER (Điều hướng luồng chạy)
# ==========================================
class AppController:
    def __init__(self, root):
        self.root = root
        self.db = DatabaseManager()
        self.current_screen = None
        self.current_role = None
        self.show_login()

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_screen()
        self.current_screen = LoginScreen(self.root, self)

    def switch_screen(self, role, user_info):
        self.clear_screen()
        self.current_role = role
        self.current_user_info = user_info
        if role == 'Thu Ngan':
            self.current_screen = CashierScreen(self.root, self, user_info)
        elif role == 'Thu Kho':
            self.current_screen = WarehouseScreen(self.root, self, user_info)
        elif role == 'Admin':
            self.current_screen = AdminScreen(self.root, self, user_info)

    def logout(self):
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn đăng xuất?"):
            self.show_login()

    def huy_giao_dich_vua_tao(self, loai_gd, ma_nv):
        ten_loai = "Hóa đơn" if loai_gd == 'HD' else "Phiếu nhập"
        try:
            if loai_gd == 'HD':
                sql_find = "SELECT ma_hoa_don, trang_thai FROM HOA_DON WHERE ma_nguoi_dung = %s ORDER BY ma_hoa_don DESC LIMIT 1"
            else:
                sql_find = "SELECT ma_phieu_nhap, trang_thai FROM PHIEU_NHAP WHERE ma_nguoi_dung = %s ORDER BY ma_phieu_nhap DESC LIMIT 1"
                
            result = self.db.fetch_one(sql_find, (ma_nv,))
            if not result:
                messagebox.showwarning("Trống", f"Bạn chưa tạo {ten_loai.lower()} nào!")
                return
                
            ma_id, trang_thai = result
            if trang_thai == 'Đã hủy':
                messagebox.showinfo("Thông báo", f"{ten_loai} gần nhất (#{ma_id}) đã bị hủy trước đó rồi!")
                return
                
            xac_nhan = messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn hủy {ten_loai.lower()} vừa tạo (Mã số: {ma_id}) không?\n\n(Hệ thống sẽ tự động hoàn lại tồn kho)")
            if xac_nhan:
                sql_cancel = "CALL Proc_Huy_Giao_Dich(%s, %s)"
                self.db.execute_query(sql_cancel, (ma_id, loai_gd))
                messagebox.showinfo("Thành công", f"Đã hủy thành công {ten_loai} #{ma_id}!")
        except Exception as e:
            messagebox.showerror("Lỗi CSDL", str(e))

    def mo_form_tra_cuu(self, loai_tra_cuu):
        tieu_de_master = "Lịch Sử Phiếu Nhập Kho" if loai_tra_cuu == "phieu_nhap" else "Lịch Sử Hóa Đơn Bán Hàng"
        tieude_cot_doitac = "Nhà Cung Cấp" if loai_tra_cuu == "phieu_nhap" else "Thu Ngân"
        
        form_master = tk.Toplevel(self.root)
        form_master.title(tieu_de_master)
        
        is_admin = getattr(self, 'current_role', '') == 'Admin'
        if is_admin:
            form_master.geometry("650x420")
        else:
            form_master.geometry("650x485")
        
        tk.Label(form_master, text=tieu_de_master.upper(), font=("Helvetica", 14, "bold")).pack(pady=10)
        tk.Label(form_master, text="Nhấp đúp chuột (Double-click) vào một dòng để xem chi tiết từng mặt hàng", fg="#d39e00", font=("Helvetica", 10, "italic")).pack(pady=5)
        
        cols_master = ("Ma", "Ngay", "DoiTac", "TongTien", "TrangThai")
        tree_master = ttk.Treeview(form_master, columns=cols_master, show="headings", height=12)
        tree_master.heading("Ma", text="Mã Số")
        tree_master.heading("Ngay", text="Ngày Lập")
        tree_master.heading("DoiTac", text=tieude_cot_doitac)
        tree_master.heading("TongTien", text="Tổng Tiền (VNĐ)")
        tree_master.heading("TrangThai", text="Trạng Thái")
        
        tree_master.column("Ma", width=80, anchor="center")
        tree_master.column("Ngay", width=150, anchor="center")
        tree_master.column("DoiTac", width=180)
        tree_master.column("TongTien", width=120, anchor="e")
        tree_master.column("TrangThai", width=100, anchor="center")
        tree_master.pack(pady=10)

        try:
            if loai_tra_cuu == "phieu_nhap":
                if is_admin:
                    sql = "SELECT pn.ma_phieu_nhap, pn.ngay_nhap, ncc.ten_nha_cung_cap, pn.tong_tien, pn.trang_thai FROM PHIEU_NHAP pn JOIN NHA_CUNG_CAP ncc ON pn.ma_nha_cung_cap = ncc.ma_nha_cung_cap ORDER BY pn.ma_phieu_nhap DESC"
                    params = ()
                else:
                    sql = "SELECT pn.ma_phieu_nhap, pn.ngay_nhap, ncc.ten_nha_cung_cap, pn.tong_tien, pn.trang_thai FROM PHIEU_NHAP pn JOIN NHA_CUNG_CAP ncc ON pn.ma_nha_cung_cap = ncc.ma_nha_cung_cap WHERE pn.ma_nguoi_dung = %s ORDER BY pn.ma_phieu_nhap DESC"
                    params = (self.current_user_info['ma_nv'],)
            else:
                if is_admin:
                    sql = "SELECT h.ma_hoa_don, h.ngay_lap, n.ho_ten, h.tong_tien, h.trang_thai FROM HOA_DON h JOIN NGUOI_DUNG n ON h.ma_nguoi_dung = n.ma_nguoi_dung ORDER BY h.ma_hoa_don DESC"
                    params = ()
                else:
                    sql = "SELECT h.ma_hoa_don, h.ngay_lap, n.ho_ten, h.tong_tien, h.trang_thai FROM HOA_DON h JOIN NGUOI_DUNG n ON h.ma_nguoi_dung = n.ma_nguoi_dung WHERE h.ma_nguoi_dung = %s ORDER BY h.ma_hoa_don DESC"
                    params = (self.current_user_info['ma_nv'],)
            
            for item in self.db.fetch_all(sql, params):
                tree_master.insert("", "end", values=(item[0], item[1], item[2], f"{item[3]:,.0f}", item[4]))
        except Exception as e:
            messagebox.showerror("Lỗi CSDL", str(e))

        def on_double_click(event):
            dong = tree_master.selection()
            if not dong: return
            ma_id = tree_master.item(dong, 'values')[0]
            
            popup = tk.Toplevel(form_master)
            popup.title(f"Chi tiết mã số: {ma_id}")
            popup.geometry("550x350")
            
            tree_detail = ttk.Treeview(popup, columns=("TenSP", "SL", "Gia", "Tien"), show="headings")
            for c, t in zip(("TenSP", "SL", "Gia", "Tien"), ["Tên SP", "SL", "Đơn Giá", "Thành Tiền"]):
                tree_detail.heading(c, text=t)
            tree_detail.pack(fill="both", expand=True, padx=10, pady=10)
            
            try:
                if loai_tra_cuu == "phieu_nhap":
                    sql = "SELECT s.ten_san_pham, c.so_luong, c.don_gia_nhap, c.thanh_tien FROM CHI_TIET_PHIEU_NHAP c JOIN SAN_PHAM s ON c.ma_san_pham = s.ma_san_pham WHERE c.ma_phieu_nhap = %s"
                else:
                    sql = "SELECT s.ten_san_pham, c.so_luong, c.don_gia_luc_ban, c.thanh_tien FROM CHI_TIET_HOA_DON c JOIN SAN_PHAM s ON c.ma_san_pham = s.ma_san_pham WHERE c.ma_hoa_don = %s"
                
                for item in self.db.fetch_all(sql, (ma_id,)):
                    tree_detail.insert("", "end", values=(item[0], item[1], f"{item[2]:,.0f}", f"{item[3]:,.0f}"))
            except Exception as e:
                messagebox.showerror("Lỗi", str(e))

        tree_master.bind("<Double-1>", on_double_click)

# Chạy ứng dụng
if __name__ == "__main__":
    root = tk.Tk()
    app = AppController(root)
    root.mainloop()