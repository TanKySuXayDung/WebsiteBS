/* =====================================================================
   MENU CHÍNH — sửa ở đây, tất cả các trang tự cập nhật
   ---------------------------------------------------------------------
   text  : chữ hiển thị
   href  : đường dẫn (tính từ thư mục gốc), có thể kèm #id để nhảy tới mục
   sub   : (không bắt buộc) danh sách menu con
   button: true  -> hiển thị dạng nút nổi bật
   ===================================================================== */

window.MENU = [
  { text: "Trang chủ", href: "index.html" },

  { text: "Giới thiệu", href: "gioi-thieu.html", sub: [
    { text: "Tổng quan", href: "gioi-thieu.html#tong-quan" },
    { text: "Tầm nhìn – Sứ mệnh – Giá trị", href: "gioi-thieu.html#tam-nhin" },
    { text: "Năng lực nhân sự", href: "gioi-thieu.html#nhan-su" },
    { text: "Chứng chỉ & Hồ sơ năng lực", href: "gioi-thieu.html#ho-so" },
  ]},

  { text: "Giải pháp BIM", href: "giai-phap-bim.html", sub: [
    { text: "Tổng quan giải pháp", href: "giai-phap-bim.html" },
    { text: "Bộ công cụ BSVN BIM", href: "cung-cap-bsvn-bim.html" },
    { text: "Nền tảng CDE", href: "cung-cap-cde.html" },
    { text: "BIM GIS 3D", href: "bim-gis-3d.html" },
    { text: "Phần mềm & Công cụ API", href: "giai-phap-bim.html#cong-cu-khac" },
  ]},

  { text: "Dịch vụ", href: "dich-vu.html", sub: [
    { text: "Tư vấn & triển khai BIM", href: "dich-vu.html#trien-khai" },
    { text: "BIM Kiến trúc – Kết cấu – MEP", href: "dich-vu.html#mo-hinh" },
    { text: "BIM Coordination & Clash Detection", href: "dich-vu.html#phoi-hop" },
    { text: "BIM 4D / 5D", href: "dich-vu.html#bim-4d5d" },
    { text: "Scan to BIM", href: "dich-vu.html#scan-to-bim" },
    { text: "BIM Management", href: "dich-vu.html#quan-ly" },
    { text: "Đào tạo & chuyển giao", href: "dich-vu.html#dao-tao" },
  ]},

  { text: "Thư viện", href: "thu-vien.html", sub: [
    { text: "Tất cả tài liệu", href: "thu-vien.html" },
    { text: "Bảng tính", href: "thu-vien.html?phanMem=B%E1%BA%A3ng%20t%C3%ADnh#danh-sach" },
    { text: "AutoCAD", href: "thu-vien.html?phanMem=AutoCAD#danh-sach" },
    { text: "Revit", href: "thu-vien.html?phanMem=Revit#danh-sach" },
    { text: "Civil 3D", href: "thu-vien.html?phanMem=Civil%203D#danh-sach" },
    { text: "InfraWorks", href: "thu-vien.html?phanMem=InfraWorks#danh-sach" },
    { text: "Navisworks", href: "thu-vien.html?phanMem=Navisworks#danh-sach" },
    { text: "BIM & CDE chung", href: "thu-vien.html?phanMem=Chung#danh-sach" },
  ]},
  { text: "Dự án", href: "du-an.html" },
  { text: "Tin tức", href: "tin-tuc.html" },
  { text: "Đối tác", href: "doi-tac.html" },
  { text: "Liên hệ", href: "lien-he.html", button: true },
];
