/* =====================================================================
   DỮ LIỆU: THƯ VIỆN TÀI LIỆU  (trang thu-vien.html)
   ---------------------------------------------------------------------
   Thêm tài liệu: copy một khối { ... } và sửa.
   danhMuc : "Tiêu chuẩn & quy chuẩn" | "Tài liệu BIM" | "Tài liệu thiết kế" | "CAD"
             | "Revit Family" | "Template" | "Biểu mẫu" | "Ebook" | "Video hướng dẫn"
   dinhDang: "PDF" | "DOCX" | "XLSX" | "DWG" | "RVT" | "ZIP" | "Video"
   phi     : "Miễn phí" | "Trả phí" | "Thành viên"
   phanMem : phần mềm liên quan (Revit, Civil 3D...)
   thongTin: dung lượng, phiên bản...
   link    : đường dẫn tải (Google Drive, OneDrive...) hoặc trang liên hệ
   ngay    : ngày cập nhật (năm-tháng-ngày)

   ⚠️ DỮ LIỆU MẪU — thay bằng tài liệu thật trước khi đưa lên mạng.
   ⚠️ Chỉ đăng tài liệu công ty có quyền chia sẻ (xem lưu ý bản quyền).
   ===================================================================== */

window.DATA.thuVien = [
  {
    tieuDe: "Mẫu kế hoạch thực hiện BIM (BEP)",
    danhMuc: "Tài liệu BIM", dinhDang: "DOCX", phi: "Miễn phí", phanMem: "Chung",
    moTa: "Khung BIM Execution Plan: mục tiêu, vai trò, quy trình trao đổi dữ liệu, LOD.",
    thongTin: ["Phiên bản 1.0"],
    ngay: "2026-12-01",
    nut: [{ text: "Nhận tài liệu", href: "lien-he.html?loai=tu-van&sanpham=M%E1%BA%ABu%20BEP" }],
  },
  {
    tieuDe: "Template Civil 3D cơ bản",
    danhMuc: "Template", dinhDang: "ZIP", phi: "Thành viên", phanMem: "Civil 3D",
    moTa: "Bộ style, label và cài đặt bản vẽ dùng cho thiết kế đường.",
    thongTin: ["Civil 3D 2024+"],
    ngay: "2026-11-20",
    nut: [{ text: "Nhận tài liệu", href: "lien-he.html?loai=tu-van&sanpham=Template%20Civil%203D" }],
  },
  {
    tieuDe: "Video hướng dẫn trên kênh YouTube",
    danhMuc: "Video hướng dẫn", dinhDang: "Video", phi: "Miễn phí", phanMem: "Revit",
    moTa: "Các video chia sẻ kiến thức xây dựng 4.0, BIM và phần mềm.",
    ngay: "2026-11-01",
    nut: [{ text: "Xem video", href: "https://www.youtube.com/@kienthucxaydung4.0" }],
  },
];
