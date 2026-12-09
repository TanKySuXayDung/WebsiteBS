/* =====================================================================
   DỮ LIỆU: THƯ VIỆN TÀI LIỆU  (trang thu-vien.html)
   ---------------------------------------------------------------------
   Thêm tài liệu: copy một khối { ... } và sửa.
   phanMem : "AutoCAD" | "Revit" | "Civil 3D" | "InfraWorks" | "Navisworks" | "Chung"
   danhMuc : "Lisp & Block" | "CAD" | "Revit Family" | "Template" | "Tài liệu BIM"
             | "Tài liệu thiết kế" | "Biểu mẫu" | "Ebook" | "Video hướng dẫn"
   dinhDang: "PDF" | "DOCX" | "XLSX" | "DWG" | "RVT" | "LSP" | "ZIP" | "Video"
   phi     : "Miễn phí" | "Trả phí" | "Thành viên"
   thongTin: dung lượng, phiên bản...
   ngay    : ngày cập nhật (năm-tháng-ngày)

   ⚠️ DỮ LIỆU MẪU — thay link tải thật (Google Drive / OneDrive) khi sẵn sàng.
   ===================================================================== */

window.DATA.thuVien = [
  {
    tieuDe: "Bộ Lisp & Tiện ích AutoCAD tăng tốc bản vẽ",
    danhMuc: "CAD", dinhDang: "ZIP", phi: "Miễn phí", phanMem: "AutoCAD",
    nhan: "AutoCAD", mauNhan: "do",
    moTa: "Tổng hợp Lisp đánh số thứ tự, tính tổng chiều dài/diện tích, xuất bảng khối lượng nhanh sang Excel.",
    the: ["AutoLISP", "Xuất Excel", "Bản vẽ 2D"],
    thongTin: ["AutoCAD 2018+", "LSP / VLX"],
    ngay: "2026-12-08",
    nut: [{ text: "Nhận bộ Lisp", href: "lien-he.html?loai=tu-van&sanpham=Bo%20Lisp%20AutoCAD" }],
  },
  {
    tieuDe: "Thư viện Dynamic Block & Hatch hạ tầng",
    danhMuc: "CAD", dinhDang: "DWG", phi: "Miễn phí", phanMem: "AutoCAD",
    nhan: "AutoCAD", mauNhan: "do",
    moTa: "Bộ Block động biển báo giao thông, hố ga, cây xanh, khung tên TCVN và Hatch vật liệu dùng chung.",
    the: ["Dynamic Block", "Hatch", "Template DWT"],
    thongTin: ["DWG / DWT"],
    ngay: "2026-12-06",
    nut: [{ text: "Nhận tài liệu", href: "lien-he.html?loai=tu-van&sanpham=Dynamic%20Block%20AutoCAD" }],
  },
  {
    tieuDe: "Thư viện Revit Family Kết cấu & Hạ tầng",
    danhMuc: "Revit Family", dinhDang: "RVT", phi: "Thành viên", phanMem: "Revit",
    nhan: "Revit", mauNhan: "xanh",
    moTa: "Bộ Family hố ga, cống hộp, lan can cầu, trụ chiếu sáng và cấu kiện bê tông có tham biến kích thước.",
    the: ["RFA", "Tham biến", "Hạ tầng & KC"],
    thongTin: ["Revit 2022+"],
    ngay: "2026-12-05",
    nut: [{ text: "Nhận Family", href: "lien-he.html?loai=tu-van&sanpham=Revit%20Family%20Ha%20Tang" }],
  },
  {
    tieuDe: "Template Revit chuẩn TCVN & Video hướng dẫn",
    danhMuc: "Video hướng dẫn", dinhDang: "Video", phi: "Miễn phí", phanMem: "Revit",
    nhan: "Revit", mauNhan: "xanh",
    moTa: "Các video chia sẻ kiến thức xây dựng 4.0, thiết lập Template Revit, Family và quy trình BIM thực chiến.",
    the: ["YouTube", "Template RTE", "BIM 4.0"],
    thongTin: ["Kênh YouTube"],
    ngay: "2026-12-04",
    nut: [{ text: "Xem video", href: "https://www.youtube.com/@kienthucxaydung4.0" }],
  },
  {
    tieuDe: "Template Civil 3D cơ bản (Đường & San nền)",
    danhMuc: "Template", dinhDang: "ZIP", phi: "Thành viên", phanMem: "Civil 3D",
    nhan: "Civil 3D", mauNhan: "vang",
    moTa: "Bộ style, label, bảng trắc dọc/trắc ngang và cài đặt bản vẽ theo tiêu chuẩn thiết kế đường Việt Nam.",
    the: ["DWT", "Style & Label", "TCVN"],
    thongTin: ["Civil 3D 2024+"],
    ngay: "2026-12-03",
    nut: [{ text: "Nhận Template", href: "lien-he.html?loai=tu-van&sanpham=Template%20Civil%203D" }],
  },
  {
    tieuDe: "Bộ Subassembly (PKT) thiết kế đường & nút giao",
    danhMuc: "Tài liệu thiết kế", dinhDang: "ZIP", phi: "Thành viên", phanMem: "Civil 3D",
    nhan: "Civil 3D", mauNhan: "vang",
    moTa: "Thư viện mặt cắt điển hình .pkt tùy biến taluy đào/đắp, rãnh dọc, vỉa hè và bó vỉa trong Subassembly Composer.",
    the: ["PKT", "Corridor", "Mặt cắt"],
    thongTin: ["Civil 3D 2022+"],
    ngay: "2026-12-02",
    nut: [{ text: "Nhận bộ PKT", href: "lien-he.html?loai=tu-van&sanpham=Subassembly%20PKT" }],
  },
  {
    tieuDe: "Bộ mẫu phối cảnh & địa hình BIM-GIS InfraWorks",
    danhMuc: "Tài liệu thiết kế", dinhDang: "ZIP", phi: "Miễn phí", phanMem: "InfraWorks",
    nhan: "InfraWorks", mauNhan: "xanh",
    moTa: "Hướng dẫn nhập dữ liệu DEM/GIS, dựng mô hình tuyến đường – cầu 3D nhanh và xuất sang Civil 3D / Web GIS.",
    the: ["Model Builder", "Component Road", "BIM-GIS"],
    thongTin: ["InfraWorks 2024+"],
    ngay: "2026-12-01",
    nut: [{ text: "Nhận tài liệu", href: "lien-he.html?loai=tu-van&sanpham=Tai%20lieu%20InfraWorks" }],
  },
  {
    tieuDe: "Quy trình kết nối InfraWorks ↔ Civil 3D ↔ Revit",
    danhMuc: "Tài liệu BIM", dinhDang: "PDF", phi: "Miễn phí", phanMem: "InfraWorks",
    nhan: "InfraWorks", mauNhan: "xanh",
    moTa: "Tài liệu hướng dẫn trao đổi hệ tọa độ VN-2000, mô hình cầu đường và xuất mô hình nhẹ trình diễn chủ đầu tư.",
    the: ["VN-2000", "Liên thông BIM", "Hạ tầng"],
    thongTin: ["PDF hướng dẫn"],
    ngay: "2026-11-28",
    nut: [{ text: "Nhận tài liệu", href: "lien-he.html?loai=tu-van&sanpham=Quy%20trinh%20InfraWorks%20Civil3D" }],
  },
  {
    tieuDe: "Bộ Rule Clash Detection & Search Set Navisworks",
    danhMuc: "Tài liệu BIM", dinhDang: "ZIP", phi: "Thành viên", phanMem: "Navisworks",
    nhan: "Navisworks", mauNhan: "xam",
    moTa: "Tập hợp Search Set và quy tắc kiểm tra va chạm giữa Kết cấu – MEP – Hạ tầng kèm mẫu báo cáo BCF/HTML.",
    the: ["Clash Test", "Search Set", "4D Timeliner"],
    thongTin: ["Navisworks Manage"],
    ngay: "2026-11-25",
    nut: [{ text: "Nhận bộ Rule", href: "lien-he.html?loai=tu-van&sanpham=Clash%20Navisworks" }],
  },
  {
    tieuDe: "Mẫu kế hoạch thực hiện BIM (BEP)",
    danhMuc: "Tài liệu BIM", dinhDang: "DOCX", phi: "Miễn phí", phanMem: "Chung",
    nhan: "BIM chung", mauNhan: "xam",
    moTa: "Khung BIM Execution Plan chuẩn theo ISO 19650: mục tiêu, vai trò, quy trình trao đổi dữ liệu, bảng LOD/LOI.",
    the: ["BEP", "ISO 19650", "LOD"],
    thongTin: ["Phiên bản 1.0"],
    ngay: "2026-12-01",
    nut: [{ text: "Nhận tài liệu", href: "lien-he.html?loai=tu-van&sanpham=M%E1%BA%ABu%20BEP" }],
  },
];
