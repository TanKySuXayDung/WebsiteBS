/* =====================================================================
   DỮ LIỆU: PHẦN MỀM  (hiển thị ở trang phan-mem.html và trang chủ)
   ---------------------------------------------------------------------
   Thêm phần mềm: copy một khối { ... }, dán xuống dưới, sửa nội dung.
   Xóa phần mềm : xóa cả khối { ... } (kể cả dấu phẩy sau nó).

   tieuDe   : tên phần mềm
   anh      : ảnh/logo (đặt trong assets/images/)
   anhLogo  : true nếu ảnh là logo (hiển thị nguyên, không cắt)
   danhMuc  : 1 trong các danh mục: "Phần mềm BIM", "Phần mềm thiết kế",
              "Phần mềm dự toán", "Phần mềm quản lý", "Plugin & Add-in"
   nhan     : loại nguồn → "Tự phát triển" | "Phân phối" | "Hãng – tư vấn & đào tạo"
   mauNhan  : màu nhãn  → "do" (tự phát triển) | "xanh" (phân phối) | "xam" (hãng)
   moTa     : mô tả ngắn 1–2 câu
   the      : "Dùng cho" — các từ khóa ngắn
   link     : trang chi tiết HTML riêng (nếu không điền sẽ tự dùng phan-mem/chi-tiet.html?id=...)
   youtube  : link video YouTube giới thiệu (mọi dạng link youtube.com / youtu.be)
   gioiThieu: bài giới thiệu chi tiết (nhiều đoạn xuống dòng)
   hinhAnh  : danh sách ảnh minh họa bổ sung ["assets/images/..."]
   tinhNang : danh sách tính năng nổi bật ["Tính năng 1", ...]
   nut      : các nút bấm [{ text, href }]
   noiBat   : true → hiện ở trang chủ
   ===================================================================== */

window.DATA.phanMem = [
  {
    id: "bsvn-bim-tools",
    tieuDe: "BSVN BIM Tools",
    anh: "assets/images/BSVNTools.jpg",
    danhMuc: "Plugin & Add-in",
    nhan: "Tự phát triển",
    mauNhan: "do",
    nhaPhatTrien: "BIMTECH",
    moTa: "Bộ công cụ hỗ trợ thiết kế xây dựng BIM (BSVN-GT, SN, TN, ATGT, HG, CAU) trong Civil 3D & Revit, tự động hóa thao tác lặp lại.",
    gioiThieu: "BSVN BIM Tools là bộ giải pháp phần mềm chuyên ngành hạ tầng và công trình do BIMTECH trực tiếp phát triển, bao gồm nhiều module chuyên sâu như BSVN-GT (Giao thông), BSVN-SN (San nền), BSVN-TN (Thoát nước), BSVN-ATGT (An toàn giao thông), BSVN-HG (Hố ga) và BSVN-CAU (Thiết kế Cầu & Kết cấu).\n\nMỗi công cụ được thiết kế bám sát tiêu chuẩn thiết kế và quy trình hồ sơ tại Việt Nam, giúp kỹ sư rút ngắn đáng kể thời gian dựng mô hình, kiểm soát khối lượng và xuất bản vẽ kỹ thuật.",
    tinhNang: [
      "BSVN-GT: Tự động hóa thiết kế tuyến, trắc dọc, trắc ngang và hồ sơ đường bộ",
      "BSVN-SN: Chia lưới ô vuông, nội suy cao độ và tính khối lượng đào đắp san nền",
      "BSVN-TN & BSVN-HG: Thiết kế mạng lưới cống, hố ga và xuất trắc dọc thoát nước",
      "BSVN-ATGT: Bố trí biển báo, vạch sơn kẻ đường, hộ lan và thống kê ATGT",
      "BSVN-CAU: Tự động hóa thiết kế cầu, kết cấu mố trụ, bố trí cốt thép và thống kê TCVN",
    ],
    the: ["Civil 3D", "Revit", "Kỹ sư thiết kế"],
    link: "phan-mem/chi-tiet.html?id=bsvn-bim-tools",
    nut: [
      { text: "Xem sản phẩm & Giá", href: "phan-mem/chi-tiet.html?id=bsvn-bim-tools" },
      { text: "Đăng ký demo", href: "lien-he.html?loai=demo&sanpham=BSVN%20BIM%20Tools" },
    ],
    noiBat: true,
  },
  {
    id: "tool-api-theo-yeu-cau",
    tieuDe: "Tool Revit API & Civil 3D API theo yêu cầu",
    anh: "assets/images/Laptrinh.png",
    danhMuc: "Plugin & Add-in",
    nhan: "Tự phát triển", mauNhan: "do",
    moTa: "Lập trình công cụ riêng theo quy trình của doanh nghiệp: tự động hóa, giảm sai sót, tăng tốc độ làm việc.",
    the: ["Revit API", "Civil 3D API", "C#"],
    nut: [{ text: "Yêu cầu báo giá", href: "lien-he.html?loai=bao-gia&sanpham=Tool%20API%20theo%20y%C3%AAu%20c%E1%BA%A7u" }],
    noiBat: true,
  },
  {
    id: "autodesk-revit",
    tieuDe: "Autodesk Revit",
    anh: "assets/images/Revit.jpg", anhLogo: true,
    danhMuc: "Phần mềm BIM",
    nhan: "Hãng – tư vấn & đào tạo", mauNhan: "xam",
    moTa: "Mô hình BIM kiến trúc – kết cấu – MEP với độ chi tiết LOD cao.",
    the: ["Kiến trúc", "Kết cấu", "MEP"],
    nut: [{ text: "Nhận tư vấn", href: "lien-he.html?loai=tu-van&sanpham=Revit" }],
    noiBat: true,
  },
  {
    id: "autodesk-civil-3d",
    tieuDe: "Autodesk Civil 3D",
    anh: "assets/images/C3d.jpg", anhLogo: true,
    danhMuc: "Phần mềm thiết kế",
    nhan: "Hãng – tư vấn & đào tạo", mauNhan: "xam",
    moTa: "Mô hình và thiết kế kỹ thuật công trình hạ tầng, giao thông.",
    the: ["Hạ tầng", "Giao thông", "San nền"],
    nut: [{ text: "Nhận tư vấn", href: "lien-he.html?loai=tu-van&sanpham=Civil%203D" }],
  },
  {
    id: "autodesk-infraworks",
    tieuDe: "Autodesk InfraWorks",
    anh: "assets/images/Infra.jpg", anhLogo: true,
    danhMuc: "Phần mềm thiết kế",
    nhan: "Hãng – tư vấn & đào tạo", mauNhan: "xam",
    moTa: "Lên phương án ý tưởng (Concept Design) cho dự án hạ tầng quy mô lớn.",
    the: ["Concept", "Quy hoạch", "Hạ tầng"],
    nut: [{ text: "Nhận tư vấn", href: "lien-he.html?loai=tu-van&sanpham=InfraWorks" }],
  },
  {
    id: "autodesk-navisworks",
    tieuDe: "Autodesk Navisworks",
    anh: "assets/images/Navis.jpg", anhLogo: true,
    danhMuc: "Phần mềm quản lý",
    nhan: "Hãng – tư vấn & đào tạo", mauNhan: "xam",
    moTa: "Phối hợp mô hình, kiểm tra va chạm và mô phỏng tiến độ thi công.",
    the: ["Clash Detection", "4D", "Phối hợp"],
    nut: [{ text: "Nhận tư vấn", href: "lien-he.html?loai=tu-van&sanpham=Navisworks" }],
  },
  {
    id: "dynamo",
    tieuDe: "Dynamo",
    anh: "assets/images/Dynamo.jpg", anhLogo: true,
    danhMuc: "Plugin & Add-in",
    nhan: "Hãng – tư vấn & đào tạo", mauNhan: "xam",
    moTa: "Lập trình trực quan (visual programming) để tự động hóa trong Revit, Civil 3D.",
    the: ["Tự động hóa", "Revit", "Civil 3D"],
    nut: [{ text: "Nhận tư vấn", href: "lien-he.html?loai=tu-van&sanpham=Dynamo" }],
  },
  {
    id: "autodesk-inventor",
    tieuDe: "Autodesk Inventor",
    anh: "assets/images/Inventor.jpg", anhLogo: true,
    danhMuc: "Phần mềm thiết kế",
    nhan: "Hãng – tư vấn & đào tạo", mauNhan: "xam",
    moTa: "Tạo các định hình, thư viện cấu kiện phục vụ mô hình BIM.",
    the: ["Thư viện cấu kiện", "Cơ khí"],
    nut: [{ text: "Nhận tư vấn", href: "lien-he.html?loai=tu-van&sanpham=Inventor" }],
  },
  {
    id: "lumion",
    tieuDe: "Lumion",
    anh: "assets/images/Lumion.jpg", anhLogo: true,
    danhMuc: "Phần mềm thiết kế",
    nhan: "Hãng – tư vấn & đào tạo", mauNhan: "xam",
    moTa: "Diễn họa, render mô hình BIM thành hình ảnh và video trình chiếu.",
    the: ["Render", "Diễn họa"],
    nut: [{ text: "Nhận tư vấn", href: "lien-he.html?loai=tu-van&sanpham=Lumion" }],
  },
];
