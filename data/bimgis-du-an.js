/* =====================================================================
   DỮ LIỆU: DỰ ÁN BIM GIS 3D & DỰ ÁN TRỌNG ĐIỂM (trang bim-gis-3d.html)
   ---------------------------------------------------------------------
   - Thêm / sửa ảnh, mô tả tự động tại http://127.0.0.1:8090/?tab=bimgis
   - Danh sách công khai đồng bộ với bimgis/published/projects.json (nếu có).
   ===================================================================== */

window.DATA.bimGisFallback = [
  {
    id: "vinh-hy",
    name: "Vĩnh Hy",
    anh: "assets/images/hero-bim-tech.jpg",
    model_count: 1,
    created_at: "2026-12-08T12:08:06.078444+00:00",
    moTa: "Mô hình công trình hạ tầng khu vực Vĩnh Hy tích hợp trên nền bản đồ địa hình 3D CesiumJS.",
    heToaDo: "WGS84 / VN-2000",
  },
  {
    id: "mac-dinh",
    name: "Dự án tổng hợp (Tan)",
    anh: "assets/images/Model.png",
    model_count: 5,
    created_at: "2026-12-08T11:40:54.0218762Z",
    moTa: "Tổ hợp 5 mô hình BIM/IFC trực quan hóa trên nền GIS 3D với ghim vị trí và thuộc tính đối tượng.",
    heToaDo: "WGS84 / VN-2000",
  },
];

window.DATA.bimGisTrongDiem = [
  {
    id: "trong-diem-1",
    tieuDe: "Tuyến giao thông & Nút giao tích hợp BIM–GIS",
    anh: "assets/images/bsvn-modules/bsvn-gt.jpg",
    khuVuc: "Hạ tầng giao thông",
    nhan: "Trọng điểm",
    moTa: "Liên thông mô hình đường, cầu, thoát nước từ Civil 3D & Revit lên bản đồ 3D phục vụ rà soát hướng tuyến và mặt bằng.",
    duAnId: "vinh-hy",
    thongTin: ["IFC / GLB 3D", "Hệ tọa độ VN-2000", "Thuộc tính BIM đầy đủ"],
  },
  {
    id: "trong-diem-2",
    tieuDe: "Khu phức hợp công trình đa hạng mục",
    anh: "assets/images/Model.png",
    khuVuc: "Dân dụng & Hạ tầng kỹ thuật",
    nhan: "Trọng điểm",
    moTa: "Hiển thị đồng thời nhiều mô hình IFC trên cùng một dự án, bật/tắt theo lớp dữ liệu, cắt mặt và kiểm tra cao độ thực tế.",
    duAnId: "mac-dinh",
    thongTin: ["5 mô hình thành phần", "Ghim vị trí 3D", "Chỉ xem (Read-only) trên Web"],
  },
];

window.DATA.bimGisBaoMat = {
  tieuDe: "Dự án Bảo mật & Phân quyền riêng",
  moTa: "Các dự án trọng điểm quy mô lớn, dự án vốn đầu tư công hoặc hồ sơ có yêu cầu bảo mật cao của chủ đầu tư và cơ quan quản lý nhà nước không được công khai trên danh sách chung.",
  dacDiem: [
    {
      icon: "fas fa-lock",
      tieuDe: "Tách biệt khỏi kho công khai",
      moTa: "Dữ liệu mô hình của dự án bảo mật không đưa lên danh sách công khai trên GitHub Pages mà lưu tại kho riêng hoặc máy chủ nội bộ.",
    },
    {
      icon: "fas fa-key",
      tieuDe: "Truy cập theo mã / đường dẫn riêng",
      moTa: "Chỉ chủ đầu tư, tư vấn giám sát hoặc cơ quan quản lý được cấp mã dự án / đường dẫn riêng mới mở được mô hình.",
    },
    {
      icon: "fas fa-eye-slash",
      tieuDe: "Chế độ chỉ xem, khóa tải dữ liệu gốc",
      moTa: "Người xem trên trình duyệt chỉ thao tác xoay, đo, kiểm tra thuộc tính và mặt cắt; không cho phép tải xuống file nguồn thiết kế.",
    },
  ],
};
