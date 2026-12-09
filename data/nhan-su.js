/* =====================================================================
   DỮ LIỆU: BAN LÃNH ĐẠO & NHÂN SỰ (trang gioi-thieu.html#nhan-su)
   ---------------------------------------------------------------------
   - Có thể thêm / thay người vào các ô dấu (+) tự động tại http://127.0.0.1:8090/?tab=team
   - placeholder: true -> hiển thị dạng ô dấu (+) chờ cập nhật người thật
   ===================================================================== */

window.DATA.nhanSu = [
  {
    id: "pham-van-tam",
    ten: "Phạm Văn Tâm",
    chucVu: "Giám đốc – BIM Manager",
    anh: "assets/images/tam.jpg",
    kyNang: ["BIM Management", "InfraWorks", "Civil 3D"],
    moTa: "Kỹ sư Xây dựng công trình giao thông, ĐH Giao thông Vận tải. Dẫn dắt chiến lược phát triển, chuẩn hóa quy trình BEP và điều phối triển khai các dự án hạ tầng quy mô lớn.",
    placeholder: false,
  },
  {
    id: "nguyen-duy-tan",
    ten: "Nguyễn Duy Tân",
    chucVu: "Phó Giám đốc – BIM Coordinator & Tech Lead",
    anh: "assets/images/tan.jpg",
    kyNang: ["Civil 3D API", "Revit API", "BIM–GIS"],
    moTa: "Kỹ sư Xây dựng công trình giao thông, ĐH Giao thông Vận tải. Trực tiếp phụ trách kiến trúc giải pháp lập trình tự động hóa, tích hợp BIM–GIS và tối ưu quy trình thiết kế – thi công.",
    placeholder: false,
  },
  {
    id: "vi-tri-1",
    ten: "Vị trí nhân sự mới",
    chucVu: "Kỹ sư Mô hình BIM / Kết cấu / Hạ tầng",
    anh: "",
    kyNang: ["Revit", "Civil 3D", "Navisworks"],
    moTa: "Ô chờ cập nhật thành viên mới — sẽ bổ sung ảnh chân dung, chức danh và kinh nghiệm thực tế khi hoàn thiện hồ sơ nhân sự.",
    placeholder: true,
  },
  {
    id: "vi-tri-2",
    ten: "Vị trí nhân sự mới",
    chucVu: "Kỹ sư R&D Phần mềm & API",
    anh: "",
    kyNang: ["C# Revit API", "Civil 3D API", "Web 3D"],
    moTa: "Ô chờ cập nhật thành viên mới — sẽ bổ sung ảnh chân dung và thông tin phụ trách chuyên môn khi mở rộng đội ngũ.",
    placeholder: true,
  },
];
