"""Local admin + CLI tool for BSVN-WEBSITE:
- Manage general software list (data/phan-mem.js)
- Manage BSVN BIM Tools suite modules: BSVN-GT, SN, TN, ATGT, HG, CAU (data/bsvn-modules.js)
- Auto commit & push changes to GitHub (WebsiteBS)
"""

import argparse
import base64
import http.server
import json
import mimetypes
import re
import shutil
import socketserver
import subprocess
import sys
import time
import unicodedata
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT_DIR / "data" / "phan-mem.js"
MODULES_FILE = ROOT_DIR / "data" / "bsvn-modules.js"
CDE_FILE = ROOT_DIR / "data" / "cde.js"
TEAM_FILE = ROOT_DIR / "data" / "nhan-su.js"
PROJECTS_FILE = ROOT_DIR / "data" / "du-an.js"
LIBRARY_FILE = ROOT_DIR / "data" / "thu-vien.js"
NEWS_FILE = ROOT_DIR / "data" / "tin-tuc.js"
BIMGIS_FILE = ROOT_DIR / "data" / "bimgis-du-an.js"
BIMGIS_PUBLISHED_JSON = ROOT_DIR / "bimgis" / "published" / "projects.json"
IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "phan-mem"
MODULE_IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "bsvn-modules"
TEAM_IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "nhan-su"
PROJECT_IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "du-an"
NEWS_IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "tin-tuc"
BIMGIS_IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "bimgis-projects"
DOITAC_FILE = ROOT_DIR / "data" / "doi-tac.js"
DOITAC_IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "doi-tac"
PORT = 8090

HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: PHẦN MỀM  (hiển thị ở trang phan-mem.html và trang chủ)
   ---------------------------------------------------------------------
   Thêm tự động bằng Them-Phan-Mem.bat hoặc sửa trực tiếp tại đây.
   ===================================================================== */

"""

MODULES_HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: BỘ SẢN PHẨM CON TRONG BSVN BIM TOOLS
   (BSVN-GT, BSVN-SN, BSVN-TN, BSVN-ATGT, BSVN-HG, BSVN-CAU...)
   ---------------------------------------------------------------------
   Thêm hoặc sửa tự động bằng http://127.0.0.1:8090/ hoặc lệnh --module.
   ===================================================================== */

"""

CDE_HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: CUNG CẤP CDE (Môi trường dữ liệu chung chuẩn ISO 19650)
   ---------------------------------------------------------------------
   Chỉnh giới thiệu, chi tiết và thêm/xóa các video hướng dẫn CDE tại
   http://127.0.0.1:8090/ (mục Cung cấp CDE) hoặc sửa trực tiếp tại đây.
   ===================================================================== */

"""

TEAM_HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: BAN LÃNH ĐẠO & NHÂN SỰ (trang gioi-thieu.html#nhan-su)
   ---------------------------------------------------------------------
   - Có thể thêm / thay người vào các ô dấu (+) tự động tại http://127.0.0.1:8090/?tab=team
   - placeholder: true -> hiển thị dạng ô dấu (+) chờ cập nhật người thật
   ===================================================================== */

"""

PROJECTS_HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: DỰ ÁN  (trang du-an.html, du-an-chi-tiet.html và trang chủ)
   ---------------------------------------------------------------------
   Thêm / sửa tự động tại http://127.0.0.1:8090/?tab=projects hoặc sửa tại đây.
   ===================================================================== */

"""

LIBRARY_HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: THƯ VIỆN TÀI LIỆU MIỄN PHÍ  (trang thu-vien.html)
   ---------------------------------------------------------------------
   Thêm tài liệu / gắn link tải tự động tại http://127.0.0.1:8090/?tab=library
   ===================================================================== */

"""

NEWS_HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: TIN TỨC & KIẾN THỨC BIM  (trang tin-tuc.html, tin-tuc-chi-tiet.html)
   ---------------------------------------------------------------------
   Thêm / sửa tự động tại http://127.0.0.1:8090/?tab=news hoặc sửa tại đây.
   ===================================================================== */

"""

BIMGIS_HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: DỰ ÁN BIM GIS 3D & DỰ ÁN TRỌNG ĐIỂM (trang bim-gis-3d.html)
   ---------------------------------------------------------------------
   - Thêm / sửa ảnh, mô tả tự động tại http://127.0.0.1:8090/?tab=bimgis
   - Danh sách công khai đồng bộ với bimgis/published/projects.json (nếu có).
   ===================================================================== */

"""

BADGE_COLOR_MAP = {
    "Tự phát triển": "do",
    "Phân phối": "xanh",
    "Hãng – tư vấn & đào tạo": "xam",
}


def _find_exe(candidates: List[str]) -> Optional[str]:
    for c in candidates:
        found = shutil.which(c)
        if found:
            return found
        if Path(c).is_file():
            return c
    return None


def _slugify_vi(text: str) -> str:
    s = text.strip().replace("đ", "d").replace("Đ", "d")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", s.lower()).strip("-_")
    return slug or f"item-{int(time.time())}"


def _read_js_array(file_path: Path, var_name: str) -> List[Dict[str, Any]]:
    if not file_path.exists():
        return []
    node_exe = _find_exe(
        [
            "node",
            r"C:\Program Files\nodejs\node.exe",
            r"C:\Program Files (x86)\nodejs\node.exe",
        ]
    )
    if node_exe:
        js = (
            "globalThis.window = { DATA: {} };"
            f"require({json.dumps(str(file_path))});"
            f"console.log(JSON.stringify(window.DATA[{json.dumps(var_name)}] || []));"
        )
        proc = subprocess.run(
            [node_exe, "-e", js],
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=str(ROOT_DIR),
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return json.loads(proc.stdout.strip())

    raw = file_path.read_text(encoding="utf-8")
    idx = raw.find("[")
    end = raw.rfind("]")
    if idx != -1 and end > idx:
        return json.loads(raw[idx : end + 1])
    return []


def _write_js_array(
    file_path: Path, header: str, var_name: str, items: List[Dict[str, Any]]
) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    body = f"window.DATA.{var_name} = " + json.dumps(items, ensure_ascii=False, indent=2) + ";\n"
    file_path.write_text(header + body, encoding="utf-8")


def _read_software_list() -> List[Dict[str, Any]]:
    return _read_js_array(DATA_FILE, "phanMem")


def _write_software_list(items: List[Dict[str, Any]]) -> None:
    _write_js_array(DATA_FILE, HEADER_COMMENT, "phanMem", items)


def _read_modules_list() -> List[Dict[str, Any]]:
    return _read_js_array(MODULES_FILE, "bsvnModules")


def _write_modules_list(items: List[Dict[str, Any]]) -> None:
    _write_js_array(MODULES_FILE, MODULES_HEADER_COMMENT, "bsvnModules", items)


def _read_projects_list() -> List[Dict[str, Any]]:
    return _read_js_array(PROJECTS_FILE, "duAn")


def _write_projects_list(items: List[Dict[str, Any]]) -> None:
    _write_js_array(PROJECTS_FILE, PROJECTS_HEADER_COMMENT, "duAn", items)


def _read_cde_data() -> Dict[str, Any]:
    if not CDE_FILE.exists():
        return {}
    node_exe = _find_exe(
        [
            "node",
            r"C:\Program Files\nodejs\node.exe",
            r"C:\Program Files (x86)\nodejs\node.exe",
        ]
    )
    if node_exe:
        js = (
            "globalThis.window = { DATA: {} };"
            f"require({json.dumps(str(CDE_FILE))});"
            "console.log(JSON.stringify(window.DATA.cde || {}));"
        )
        proc = subprocess.run(
            [node_exe, "-e", js],
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=str(ROOT_DIR),
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return json.loads(proc.stdout.strip())
    return {}


def _write_cde_data(data: Dict[str, Any]) -> None:
    CDE_FILE.parent.mkdir(parents=True, exist_ok=True)
    body = "window.DATA.cde = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n"
    CDE_FILE.write_text(CDE_HEADER_COMMENT + body, encoding="utf-8")


def _read_team_list() -> List[Dict[str, Any]]:
    return _read_js_array(TEAM_FILE, "nhanSu")


def _write_team_list(items: List[Dict[str, Any]]) -> None:
    _write_js_array(TEAM_FILE, TEAM_HEADER_COMMENT, "nhanSu", items)


DOITAC_HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: ĐỐI TÁC & KHÁCH HÀNG  (trang doi-tac.html)
   Thêm/sửa tự động bằng trình quản lý (tab Đối tác) hoặc sửa tại đây.
   danhMuc: "Khách hàng tiêu biểu" | "Đối tác công nghệ" | "Hãng phần mềm" | "Đối tác chuyên môn"
   ===================================================================== */"""


def _read_doitac_list() -> List[Dict[str, Any]]:
    return _read_js_array(DOITAC_FILE, "doiTac")


def _write_doitac_list(items: List[Dict[str, Any]]) -> None:
    _write_js_array(DOITAC_FILE, DOITAC_HEADER_COMMENT, "doiTac", items)


def _read_library_list() -> List[Dict[str, Any]]:
    return _read_js_array(LIBRARY_FILE, "thuVien")


def _write_library_list(items: List[Dict[str, Any]]) -> None:
    _write_js_array(LIBRARY_FILE, LIBRARY_HEADER_COMMENT, "thuVien", items)


def _read_news_list() -> List[Dict[str, Any]]:
    return _read_js_array(NEWS_FILE, "tinTuc")


def _write_news_list(items: List[Dict[str, Any]]) -> None:
    _write_js_array(NEWS_FILE, NEWS_HEADER_COMMENT, "tinTuc", items)


def _read_bimgis_data() -> Dict[str, Any]:
    out: Dict[str, Any] = {"bimGisFallback": [], "bimGisTrongDiem": [], "bimGisBaoMat": {}}
    if BIMGIS_FILE.exists():
        node_exe = _find_exe(
            [
                "node",
                r"C:\Program Files\nodejs\node.exe",
                r"C:\Program Files (x86)\nodejs\node.exe",
            ]
        )
        if node_exe:
            js = (
                "globalThis.window = { DATA: {} };"
                f"require({json.dumps(str(BIMGIS_FILE))});"
                "console.log(JSON.stringify({"
                "bimGisFallback: window.DATA.bimGisFallback || [],"
                "bimGisTrongDiem: window.DATA.bimGisTrongDiem || [],"
                "bimGisBaoMat: window.DATA.bimGisBaoMat || {}"
                "}));"
            )
            proc = subprocess.run(
                [node_exe, "-e", js],
                capture_output=True,
                text=True,
                encoding="utf-8",
                cwd=str(ROOT_DIR),
            )
            if proc.returncode == 0 and proc.stdout.strip():
                out = json.loads(proc.stdout.strip())
    return out


def _write_bimgis_data(data: Dict[str, Any]) -> None:
    BIMGIS_FILE.parent.mkdir(parents=True, exist_ok=True)
    parts = [
        "window.DATA.bimGisFallback = " + json.dumps(data.get("bimGisFallback", []), ensure_ascii=False, indent=2) + ";",
        "window.DATA.bimGisTrongDiem = " + json.dumps(data.get("bimGisTrongDiem", []), ensure_ascii=False, indent=2) + ";",
        "window.DATA.bimGisBaoMat = " + json.dumps(data.get("bimGisBaoMat", {}), ensure_ascii=False, indent=2) + ";",
    ]
    BIMGIS_FILE.write_text(BIMGIS_HEADER_COMMENT + "\n\n".join(parts) + "\n", encoding="utf-8")


def _merged_bimgis_payload() -> Dict[str, Any]:
    raw = _read_bimgis_data()
    published: List[Dict[str, Any]] = []
    if BIMGIS_PUBLISHED_JSON.exists():
        try:
            pj = json.loads(BIMGIS_PUBLISHED_JSON.read_text(encoding="utf-8-sig"))
            if isinstance(pj.get("projects"), list):
                published = pj["projects"]
        except Exception:
            pass
    pub_map = {str(p.get("id") or ""): p for p in published if p.get("id")}
    fallback = list(raw.get("bimGisFallback") or [])
    fb_map = {str(x.get("id") or ""): x for x in fallback if x.get("id")}
    seen = set()
    public_items: List[Dict[str, Any]] = []
    for pid, p in pub_map.items():
        seen.add(pid)
        c = fb_map.get(pid, {})
        public_items.append({
            "id": pid,
            "name": c.get("name") or p.get("name") or pid,
            "anh": c.get("anh") or "assets/images/hero-bim-tech.jpg",
            "model_count": p.get("model_count", c.get("model_count", 1)),
            "created_at": p.get("created_at") or c.get("created_at") or "",
            "moTa": c.get("moTa") or "Mô hình BIM/IFC hiển thị trực tiếp trên bản đồ số 3D (WGS84 / VN-2000).",
            "heToaDo": c.get("heToaDo") or "WGS84 / VN-2000",
            "linkUrl": c.get("linkUrl") or "",
        })
    for c in fallback:
        cid = str(c.get("id") or "")
        if cid and cid not in seen:
            public_items.append(c)
    return {"public": public_items, "key": list(raw.get("bimGisTrongDiem") or [])}


def _save_data_url_image(folder: Path, prefix: str, filename: str, data_url: str) -> str:
    folder.mkdir(parents=True, exist_ok=True)
    if "," not in data_url:
        raise ValueError("Dữ liệu ảnh không hợp lệ.")
    header, b64 = data_url.split(",", 1)
    ext = Path(filename).suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}:
        if "png" in header:
            ext = ".png"
        elif "webp" in header:
            ext = ".webp"
        else:
            ext = ".jpg"
    out_name = f"{prefix}-{int(time.time() * 1000)}{ext}"
    out_path = folder / out_name
    out_path.write_bytes(base64.b64decode(b64))
    return out_path.relative_to(ROOT_DIR).as_posix()


def _copy_local_image(folder: Path, prefix: str, src_path: Path) -> str:
    if not src_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file ảnh: {src_path}")
    folder.mkdir(parents=True, exist_ok=True)
    ext = src_path.suffix.lower() or ".png"
    out_path = folder / f"{prefix}-{int(time.time() * 1000)}{ext}"
    shutil.copy2(src_path, out_path)
    return out_path.relative_to(ROOT_DIR).as_posix()


def _git_exe() -> Optional[str]:
    return _find_exe(
        [
            "git",
            r"C:\Users\Admin\AppData\Local\Programs\Git\cmd\git.exe",
            r"C:\Program Files\Git\cmd\git.exe",
            r"C:\Program Files (x86)\Git\cmd\git.exe",
        ]
    )


def _run_git(args: List[str], stream_cli: bool = False) -> Tuple[int, str]:
    git = _git_exe()
    if not git:
        return 1, "Không tìm thấy git.exe trên máy."
    if stream_cli:
        proc = subprocess.run([git, *args], cwd=str(ROOT_DIR))
        return proc.returncode, ""
    proc = subprocess.run(
        [git, *args],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = "\n".join(x for x in [proc.stdout.strip(), proc.stderr.strip()] if x)
    return proc.returncode, out


def _ensure_git_identity() -> None:
    _, name_out = _run_git(["config", "user.name"])
    if not name_out.strip():
        _run_git(["config", "user.name", "TanKySuXayDung"])
    _, mail_out = _run_git(["config", "user.email"])
    if not mail_out.strip():
        _run_git(["config", "user.email", "TanKySuXayDung@users.noreply.github.com"])


def _git_push_changes(commit_msg: str, stream_cli: bool = False) -> Dict[str, Any]:
    logs: List[str] = []

    def step(msg: str) -> None:
        if stream_cli:
            print(msg, flush=True)
        else:
            logs.append(msg)

    _ensure_git_identity()
    step("[1/4] Dang dong goi cac file thay doi...")
    code, out = _run_git(["add", "-A"], stream_cli=stream_cli)
    if out:
        logs.append(out)
    if code != 0:
        return {"ok": False, "log": "\n".join(logs) or "Lỗi git add."}

    _, status_out = _run_git(["status", "--porcelain"])
    if status_out.strip():
        step("[2/4] Dang luu ban ghi (git commit)...")
        code, c_out = _run_git(["commit", "-m", commit_msg], stream_cli=stream_cli)
        if c_out:
            logs.append(c_out)
        if code != 0:
            return {"ok": False, "log": "\n".join(logs) or "Không thể git commit."}
    else:
        step("[2/4] Khong co thay doi moi can commit, kiem tra dong bo...")

    step("[3/4] Dang dong bo voi GitHub (origin/main)...")
    f_code, f_out = _run_git(["fetch", "origin"], stream_cli=stream_cli)
    if f_out:
        logs.append(f_out)
    if f_code == 0:
        anc_code, _ = _run_git(["merge-base", "--is-ancestor", "origin/main", "HEAD"])
        if anc_code != 0:
            m_code, m_out = _run_git(
                ["merge", "--no-edit", "-X", "ours", "--allow-unrelated-histories", "origin/main"],
                stream_cli=stream_cli,
            )
            if m_out:
                logs.append(m_out)
            if m_code != 0:
                _run_git(["merge", "--abort"])
                return {
                    "ok": False,
                    "log": "\n".join(logs)
                    + "\n\n[Lỗi]: Có xung đột khi gộp với GitHub. Hãy kiểm tra lại thay đổi trên nhánh main.",
                }

    step("[4/4] Dang day len GitHub (git push origin main)...")
    code, p_out = _run_git(["push", "--progress", "origin", "main"], stream_cli=stream_cli)
    if p_out:
        logs.append(p_out)
    if code == 0:
        return {"ok": True, "log": "\n".join(logs) or "Đã đẩy toàn bộ Website lên GitHub thành công!"}
    return {
        "ok": False,
        "log": "\n".join(logs)
        + "\n\n[Gợi ý]: Nếu GitHub yêu cầu đăng nhập lần đầu, hãy đăng nhập trong cửa sổ bật lên hoặc GitHub Desktop rồi bấm lại.",
    }


def upsert_bsvn_module(
    ma: str,
    ten: Optional[str] = None,
    gioi_thieu: Optional[str] = None,
    youtube: Optional[str] = None,
    gia: Optional[str] = None,
    anh_path: Optional[str] = None,
    edit_id: Optional[str] = None,
    link_tai: Optional[str] = None,
) -> Dict[str, Any]:
    """Create or update a child product in BSVN BIM Tools (data/bsvn-modules.js)."""
    modules = _read_modules_list()
    clean_ma = ma.strip().upper()
    if not clean_ma:
        raise ValueError("Mã sản phẩm không được để trống (ví dụ: BSVN-GT).")

    target_idx = -1
    for i, m in enumerate(modules):
        if edit_id and m.get("id") == edit_id:
            target_idx = i
            break
        if str(m.get("ma") or "").strip().upper() == clean_ma:
            target_idx = i
            break

    if target_idx >= 0:
        entry = dict(modules[target_idx])
        entry["ma"] = clean_ma
        if ten is not None and ten.strip():
            entry["ten"] = ten.strip()
        if gioi_thieu is not None:
            entry["gioiThieu"] = gioi_thieu.strip()
        if youtube is not None:
            entry["youtube"] = youtube.strip()
        if link_tai is not None:
            entry["linkTai"] = link_tai.strip()
        if gia is not None:
            entry["gia"] = gia.strip() or "Liên hệ"
        if anh_path is not None:
            entry["anh"] = anh_path
        modules[target_idx] = entry
    else:
        base_id = _slugify_vi(clean_ma)
        existing_ids = {str(x.get("id") or "") for x in modules}
        mod_id = base_id
        n = 2
        while mod_id in existing_ids:
            mod_id = f"{base_id}-{n}"
            n += 1
        entry = {
            "id": mod_id,
            "ma": clean_ma,
            "ten": (ten or clean_ma).strip(),
            "gioiThieu": (gioi_thieu or "").strip(),
            "youtube": (youtube or "").strip(),
            "linkTai": (link_tai or "").strip(),
            "gia": (gia or "Liên hệ").strip() or "Liên hệ",
            "anh": anh_path or "",
        }
        modules.append(entry)

    _write_modules_list(modules)
    return entry


def delete_bsvn_module(mod_id_or_ma: str) -> bool:
    modules = _read_modules_list()
    key = mod_id_or_ma.strip().lower()
    remaining = [
        m
        for m in modules
        if str(m.get("id") or "").lower() != key and str(m.get("ma") or "").lower() != key
    ]
    if len(remaining) == len(modules):
        return False
    _write_modules_list(remaining)
    img_dir = MODULE_IMAGES_ROOT / _slugify_vi(mod_id_or_ma)
    if img_dir.is_dir():
        shutil.rmtree(img_dir, ignore_errors=True)
    return True


ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Quản lý Tab Phần mềm & BSVN BIM Tools · BIMTechVN</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: "Segoe UI", Arial, sans-serif; background: #0f172a; color: #e2e8f0; }
    header {
      background: #1e293b; border-bottom: 1px solid #334155; padding: 14px 24px;
      display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    }
    header h1 { margin: 0; font-size: 18px; color: #f8fafc; }
    header p { margin: 2px 0 0; font-size: 12.5px; color: #94a3b8; }
    .head-actions { display: flex; gap: 10px; flex-wrap: wrap; }
    .mode-bar {
      max-width: 1220px; margin: 16px auto 0; padding: 0 18px;
      display: flex; gap: 10px; flex-wrap: wrap; align-items: center; justify-content: space-between;
    }
    .mode-tabs { display: flex; gap: 8px; flex-wrap: wrap; }
    .mode-tab {
      padding: 9px 16px; border-radius: 9px; border: 1px solid #334155;
      background: #1e293b; color: #cbd5e1; font-size: 13.5px; font-weight: 700; cursor: pointer;
    }
    .mode-tab.active { background: #2563eb; border-color: #3b82f6; color: #fff; }
    .wrap { max-width: 1220px; margin: 16px auto 28px; padding: 0 18px; display: grid; grid-template-columns: 1.2fr 1fr; gap: 20px; }
    .wrap.hidden { display: none; }
    @media (max-width: 960px) { .wrap { grid-template-columns: 1fr; } }
    .panel { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; }
    .panel h2 { margin: 0 0 14px; font-size: 16px; color: #f8fafc; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    @media (max-width: 640px) { .grid2 { grid-template-columns: 1fr; } }
    label { display: flex; flex-direction: column; gap: 5px; font-size: 13px; color: #cbd5e1; margin-bottom: 12px; }
    input[type="text"], input[type="url"], select, textarea {
      width: 100%; padding: 9px 11px; border-radius: 8px; border: 1px solid #475569;
      background: #0f172a; color: #f8fafc; font-size: 13.5px; font-family: inherit;
    }
    textarea { resize: vertical; line-height: 1.5; }
    .check-inline { flex-direction: row; align-items: center; gap: 8px; cursor: pointer; }
    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      padding: 9px 15px; border-radius: 8px; border: 1px solid transparent;
      font-size: 13.5px; font-weight: 600; cursor: pointer; text-decoration: none;
    }
    .btn-primary { background: #2563eb; color: #fff; }
    .btn-primary:hover { background: #1d4ed8; }
    .btn-success { background: #16a34a; color: #fff; }
    .btn-success:hover { background: #15803d; }
    .btn-ghost { background: #0f172a; color: #e2e8f0; border-color: #475569; }
    .btn-ghost:hover { border-color: #94a3b8; }
    .btn-danger { background: #dc2626; color: #fff; padding: 5px 10px; font-size: 12px; }
    .btn-mini { padding: 5px 10px; font-size: 12px; }
    .actions-bar { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 8px; }
    .status-box {
      margin-top: 14px; padding: 11px 14px; border-radius: 8px; font-size: 13px;
      background: #0f172a; border: 1px solid #334155; white-space: pre-wrap; display: none;
    }
    .status-box.ok { border-color: #16a34a; color: #86efac; display: block; }
    .status-box.err { border-color: #dc2626; color: #fca5a5; display: block; }
    .yt-preview { margin-top: 8px; border-radius: 8px; overflow: hidden; border: 1px solid #334155; aspect-ratio: 16/9; display: none; }
    .yt-preview iframe { width: 100%; height: 100%; border: 0; }
    .thumb-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; }
    .thumb-wrap { position: relative; width: 76px; height: 58px; border-radius: 6px; overflow: hidden; border: 1px solid #475569; }
    .thumb-wrap img { width: 100%; height: 100%; object-fit: cover; }
    .thumb-del {
      position: absolute; top: 2px; right: 2px; width: 18px; height: 18px; border-radius: 99px;
      border: 0; background: rgba(220,38,38,0.9); color: #fff; font-size: 11px; cursor: pointer;
    }
    .sw-list { display: flex; flex-direction: column; gap: 10px; max-height: 75vh; overflow-y: auto; }
    .sw-row {
      display: flex; gap: 12px; align-items: center; padding: 10px; border-radius: 9px;
      background: #0f172a; border: 1px solid #334155;
    }
    .sw-row img { width: 64px; height: 48px; object-fit: cover; border-radius: 6px; background: #1e293b; flex-shrink: 0; }
    .sw-row-info { flex: 1; min-width: 0; }
    .sw-row-info strong { display: block; font-size: 14px; color: #f8fafc; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .sw-row-info span { font-size: 12px; color: #94a3b8; display: block; }
    .sw-row-btns { display: flex; gap: 6px; flex-shrink: 0; }
    .mod-pill { display: inline-block; background: rgba(220,38,38,0.22); color: #fca5a5; padding: 2px 7px; border-radius: 5px; font-weight: 700; font-size: 11.5px; margin-right: 6px; }
    .cli-hint { margin-top: 12px; padding: 10px 12px; border-radius: 8px; background: #0f172a; border: 1px dashed #475569; font-size: 12px; color: #94a3b8; }
    .cli-hint code { color: #93c5fd; word-break: break-all; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Quản lý Phần mềm &amp; Bộ BSVN BIM Tools · BIMTechVN</h1>
      <p>Thêm hoặc sửa nhanh BSVN-GT, SN, TN, ATGT, HG, CAU (Giới thiệu · Link Video · Giá cả) và đẩy tự động lên GitHub</p>
    </div>
    <div class="head-actions">
      <a class="btn btn-ghost" href="/site/cung-cap-bsvn-bim.html" target="_blank">Xem thử Cung cấp BSVN BIM</a>
      <button class="btn btn-success" type="button" onclick="pushOnly()">Đẩy toàn bộ Web lên GitHub</button>
    </div>
  </header>

  <div class="mode-bar">
    <div class="mode-tabs">
      <button type="button" class="mode-tab active" id="tab-btn-modules" onclick="switchMode('modules')">
        Bộ sản phẩm BSVN BIM Tools (GT · SN · TN · ATGT · HG · CAU)
      </button>
      <button type="button" class="mode-tab" id="tab-btn-software" onclick="switchMode('software')">
        Danh sách Phần mềm chung
      </button>
      <button type="button" class="mode-tab" id="tab-btn-cde" onclick="switchMode('cde')">
        Cung cấp CDE (Giới thiệu &amp; Video)
      </button>
      <button type="button" class="mode-tab" id="tab-btn-team" onclick="switchMode('team')">
        Nhân sự (Ảnh · Nội dung)
      </button>
      <button type="button" class="mode-tab" id="tab-btn-projects" onclick="switchMode('projects')">
        Dự án (Ảnh · Video · Giới thiệu)
      </button>
      <button type="button" class="mode-tab" id="tab-btn-library" onclick="switchMode('library')">
        Thư viện Free (Link tải)
      </button>
      <button type="button" class="mode-tab" id="tab-btn-bimgis" onclick="switchMode('bimgis')">
        BIM GIS 3D (Ảnh · Mô tả)
      </button>
      <button type="button" class="mode-tab" id="tab-btn-news" onclick="switchMode('news')">
        Tin tức (Ảnh · Video · Bài viết)
      </button>
      <button type="button" class="mode-tab" id="tab-btn-doitac" onclick="switchMode('doitac')">
        Đối tác (Logo · Danh mục)
      </button>
    </div>
  </div>

  <!-- ========== MODE 1: BỘ SẢN PHẨM CON BSVN BIM TOOLS ========== -->
  <main class="wrap" id="pane-modules">
    <section class="panel">
      <h2>
        <span id="mod-heading">Thêm / Sửa sản phẩm BSVN BIM Tools</span>
        <button type="button" class="btn btn-primary btn-mini" onclick="resetModuleForm()">+ Thêm mới</button>
      </h2>
      <form id="mod-form">
        <input type="hidden" id="mod-edit-id" value="" />
        <div class="grid2">
          <label>
            Mã sản phẩm *
            <input type="text" id="mod-ma" required placeholder="VD: BSVN-GT" />
          </label>
          <label>
            Giá cả theo năm *
            <input type="text" id="mod-gia" value="Liên hệ" placeholder="VD: 2.500.000đ / năm hoặc Liên hệ" />
            <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:6px;">
              <button type="button" class="btn btn-ghost btn-mini" onclick="document.getElementById('mod-gia').value='1.500.000đ / năm'">1.500.000đ / năm</button>
              <button type="button" class="btn btn-ghost btn-mini" onclick="document.getElementById('mod-gia').value='2.500.000đ / năm'">2.500.000đ / năm</button>
              <button type="button" class="btn btn-ghost btn-mini" onclick="document.getElementById('mod-gia').value='3.500.000đ / năm'">3.500.000đ / năm</button>
              <button type="button" class="btn btn-ghost btn-mini" onclick="document.getElementById('mod-gia').value='5.000.000đ / năm'">5.000.000đ / năm</button>
              <button type="button" class="btn btn-ghost btn-mini" onclick="document.getElementById('mod-gia').value='Liên hệ'">Liên hệ</button>
            </div>
          </label>
        </div>

        <label>
          Tên sản phẩm *
          <input type="text" id="mod-ten" required placeholder="VD: Thiết kế Giao thông (Đường & Tuyến)" />
        </label>

        <label>
          Giới thiệu chức năng *
          <textarea id="mod-gioiThieu" rows="4" required placeholder="Mô tả ngắn gọn công dụng, điểm mạnh của module này..."></textarea>
        </label>

        <label>
          Link Video YouTube hướng dẫn / demo
          <input type="url" id="mod-youtube" placeholder="https://www.youtube.com/watch?v=... hoặc https://youtu.be/..." oninput="updateModYtPreview()" />
          <div id="mod-yt-preview" class="yt-preview"></div>
        </label>

        <label>
          Link tải ứng dụng / bộ cài (URL đi tới trang tải khác: Google Drive, OneDrive, Website khác...)
          <input type="url" id="mod-linkTai" placeholder="https://drive.google.com/... hoặc https://..." />
        </label>

        <label>
          Ảnh minh họa nhỏ (tùy chọn)
          <input type="file" id="mod-anhFile" accept="image/*" />
          <div id="mod-anh-preview" class="thumb-row"></div>
        </label>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitModule(false)">
            1. Lưu sản phẩm (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitModule(true)">
            2. Lưu &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="mod-status-box" class="status-box"></div>

        <div class="cli-hint">
          <strong>Lệnh thêm/sửa nhanh qua Terminal:</strong><br/>
          <code>Them-Sua-BSVN-Tools.bat --ma "BSVN-GT" --gioi-thieu "..." --youtube "https://youtu.be/..." --gia "2.500.000đ/năm" --push</code>
        </div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Danh sách sản phẩm BSVN (<span id="mod-count">0</span>)</span>
        <a class="btn btn-ghost btn-mini" href="/site/cung-cap-bsvn-bim.html#bsvn-bang-san-pham" target="_blank">Xem trang BSVN BIM</a>
      </h2>
      <div id="mod-list" class="sw-list"></div>
    </section>
  </main>

  <!-- ========== MODE 2: PHẦN MỀM CHUNG ========== -->
  <main class="wrap hidden" id="pane-software">
    <section class="panel">
      <h2>
        <span id="form-heading">Thêm phần mềm mới</span>
        <button class="btn btn-primary btn-mini" type="button" onclick="resetForm()">+ Thêm mới</button>
      </h2>
      <form id="sw-form">
        <input type="hidden" id="edit-id" value="" />
        <label>
          Tên phần mềm *
          <input type="text" id="tieuDe" required placeholder="VD: BSVN BIM Tools" />
        </label>

        <div class="grid2">
          <label>
            Danh mục
            <select id="danhMuc">
              <option>Plugin &amp; Add-in</option>
              <option>Phần mềm BIM</option>
              <option>Phần mềm thiết kế</option>
              <option>Phần mềm dự toán</option>
              <option>Phần mềm quản lý</option>
            </select>
          </label>
          <label>
            Nhãn loại
            <select id="nhan">
              <option>Tự phát triển</option>
              <option>Phân phối</option>
              <option>Hãng – tư vấn &amp; đào tạo</option>
            </select>
          </label>
        </div>

        <div class="grid2">
          <label>
            Nhà phát triển
            <input type="text" id="nhaPhatTrien" value="BIMTECH" />
          </label>
          <label>
            Phiên bản (tùy chọn)
            <input type="text" id="phienBan" placeholder="VD: v2.0" />
          </label>
        </div>

        <label>
          Từ khóa (cách nhau bằng dấu phẩy)
          <input type="text" id="the" placeholder="VD: Civil 3D, Revit, Hạ tầng" />
        </label>

        <label>
          Link Video YouTube
          <input type="url" id="youtube" placeholder="https://www.youtube.com/watch?v=..." oninput="updateYtPreview()" />
          <div id="yt-preview" class="yt-preview"></div>
        </label>

        <div class="grid2">
          <label>
            Ảnh đại diện (từ máy tính)
            <input type="file" id="coverFile" accept="image/*" />
            <div id="cover-preview" class="thumb-row"></div>
          </label>
          <label>
            Thêm nhiều ảnh minh họa (tùy chọn)
            <input type="file" id="galleryFiles" accept="image/*" multiple />
            <div id="gallery-preview" class="thumb-row"></div>
          </label>
        </div>

        <label>
          Mô tả ngắn *
          <textarea id="moTa" rows="2" required placeholder="1-2 câu tóm tắt công dụng của phần mềm..."></textarea>
        </label>

        <label>
          Bài giới thiệu chi tiết
          <textarea id="gioiThieu" rows="5" placeholder="Viết giới thiệu chi tiết, xuống dòng thành từng đoạn rõ ràng..."></textarea>
        </label>

        <label>
          Tính năng nổi bật (mỗi dòng 1 ý)
          <textarea id="tinhNang" rows="3" placeholder="Tính năng 1&#10;Tính năng 2"></textarea>
        </label>

        <label class="check-inline">
          <input type="checkbox" id="noiBat" checked />
          <span>Hiển thị nổi bật ngoài Trang chủ</span>
        </label>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitSoftware(false)">
            1. Lưu vào Website (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitSoftware(true)">
            2. Lưu &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="status-box" class="status-box"></div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Danh sách phần mềm (<span id="sw-count">0</span>)</span>
      </h2>
      <div id="sw-list" class="sw-list"></div>
    </section>
  </main>

  <!-- ========== MODE 3: CUNG CẤP CDE ========== -->
  <main class="wrap hidden" id="pane-cde">
    <section class="panel">
      <h2>
        <span>Nội dung trang Cung cấp CDE</span>
        <a class="btn btn-ghost btn-mini" href="/site/cung-cap-cde.html" target="_blank">Xem trang CDE</a>
      </h2>
      <form id="cde-form">
        <label>
          Tiêu đề chính
          <input type="text" id="cde-tieuDe" required />
        </label>
        <label>
          Link đăng nhập nền tảng CDE (URL)
          <input type="url" id="cde-loginUrl" placeholder="https://lachongcde.com/Login" />
        </label>
        <label>
          Mô tả ngắn đầu trang
          <textarea id="cde-moTaNgan" rows="2"></textarea>
        </label>
        <label>
          Bài giới thiệu chi tiết CDE
          <textarea id="cde-gioiThieu" rows="5"></textarea>
        </label>
        <label>
          Lợi ích triển khai (mỗi dòng 1 ý)
          <textarea id="cde-loiIch" rows="4"></textarea>
        </label>
        <label>
          Đổi ảnh minh họa CDE (tùy chọn)
          <input type="file" id="cde-anhFile" accept="image/*" />
          <div id="cde-anh-preview" class="thumb-row"></div>
        </label>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitCde(false)">
            1. Lưu CDE (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitCde(true)">
            2. Lưu CDE &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="cde-status-box" class="status-box"></div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Video hướng dẫn CDE (<span id="cde-vid-count">0</span>)</span>
      </h2>
      <div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px;margin-bottom:14px;">
        <label>
          Tiêu đề video *
          <input type="text" id="cde-vid-title" placeholder="VD: Hướng dẫn phân quyền 4 vùng CDE ISO 19650" />
        </label>
        <label>
          Link Video YouTube *
          <input type="url" id="cde-vid-url" placeholder="https://www.youtube.com/watch?v=..." />
        </label>
        <label>
          Mô tả ngắn (tùy chọn)
          <input type="text" id="cde-vid-desc" placeholder="Tóm tắt nội dung video..." />
        </label>
        <button type="button" class="btn btn-primary btn-mini" onclick="addCdeVideo()">+ Thêm video vào danh sách</button>
      </div>
      <div id="cde-vid-list" class="sw-list"></div>
    </section>
  </main>

  <!-- ========== MODE 4: QUẢN LÝ NHÂN SỰ ========== -->
  <main class="wrap hidden" id="pane-team">
    <section class="panel">
      <h2>
        <span id="team-heading">Thêm / Cập nhật Nhân sự</span>
        <button type="button" class="btn btn-primary btn-mini" onclick="resetTeamForm()">+ Thêm nhân sự mới</button>
      </h2>
      <form id="team-form">
        <input type="hidden" id="team-edit-id" value="" />
        <div class="grid2">
          <label>
            Họ và tên *
            <input type="text" id="team-ten" required placeholder="VD: Nguyễn Văn A" />
          </label>
          <label>
            Chức danh / Vai trò *
            <input type="text" id="team-chucVu" required placeholder="VD: Kỹ sư BIM Hạ tầng / Revit API" />
          </label>
        </div>

        <label>
          Kỹ năng nổi bật (cách nhau bởi dấu phẩy)
          <input type="text" id="team-kyNang" placeholder="VD: Revit, Civil 3D, Navisworks, C# API" />
        </label>

        <label>
          Nội dung giới thiệu *
          <textarea id="team-moTa" rows="4" required placeholder="Kinh nghiệm công tác, bằng cấp, dự án đã tham gia..."></textarea>
        </label>

        <label>
          Ảnh chân dung (tùy chọn)
          <input type="file" id="team-anhFile" accept="image/*" />
          <div id="team-anh-preview" class="thumb-row"></div>
        </label>

        <label class="inline-check">
          <input type="checkbox" id="team-placeholder" />
          Giữ dạng ô dấu (+) chờ bổ sung người thật sau
        </label>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitTeam(false)">
            1. Lưu Nhân sự (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitTeam(true)">
            2. Lưu Nhân sự &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="team-status-box" class="status-box"></div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Danh sách Nhân sự (<span id="team-count">0</span>)</span>
        <a class="btn btn-ghost btn-mini" href="/site/gioi-thieu.html#nhan-su" target="_blank">Xem trang Nhân sự</a>
      </h2>
      <div id="team-list" class="sw-list"></div>
    </section>
  </main>

  <!-- ========== MODE 5: QUẢN LÝ DỰ ÁN ========== -->
  <main class="wrap hidden" id="pane-projects">
    <section class="panel">
      <h2>
        <span id="proj-heading">Thêm / Sửa Dự án</span>
        <button type="button" class="btn btn-primary btn-mini" onclick="resetProjectForm()">+ Thêm dự án mới</button>
      </h2>
      <form id="proj-form">
        <input type="hidden" id="proj-edit-id" value="" />
        <div class="grid2">
          <label>
            Tên dự án *
            <input type="text" id="proj-tieuDe" required placeholder="VD: Cao tốc Bắc – Nam đoạn ..." />
          </label>
          <label>
            Danh mục *
            <select id="proj-danhMuc">
              <option value="Dự án BIM">Dự án BIM</option>
              <option value="Dự án thiết kế">Dự án thiết kế</option>
              <option value="Dự án tư vấn">Dự án tư vấn</option>
              <option value="Dự án công nghệ">Dự án công nghệ</option>
            </select>
          </label>
        </div>

        <div class="grid2">
          <label>
            Nhãn nổi bật (góc thẻ)
            <input type="text" id="proj-nhan" placeholder="VD: BIM Coordination, BIM 4D, Hạ tầng..." />
          </label>
          <label>
            Địa điểm / Năm
            <input type="text" id="proj-diaDiem" placeholder="VD: TP. Hồ Chí Minh · 2026" />
          </label>
        </div>

        <div class="grid2">
          <label>
            Chủ đầu tư / Quy mô
            <input type="text" id="proj-chuDauTu" placeholder="VD: Ban QLDA Giao thông..." />
          </label>
          <label>
            Link Video YouTube (tùy chọn)
            <input type="url" id="proj-youtube" placeholder="https://www.youtube.com/watch?v=..." oninput="updateProjYtPreview()" />
          </label>
        </div>
        <div id="proj-yt-preview" class="yt-box"></div>

        <label>
          Link mô hình BIM-GIS 3D (tùy chọn)
          <input type="text" id="proj-bimgisLink" placeholder="VD: bimgis/index.html?duan=vinh-hy" />
        </label>

        <label>
          Mô tả ngắn (hiện trên thẻ danh sách) *
          <textarea id="proj-moTa" rows="2" required placeholder="Tóm tắt phạm vi công việc và kết quả đạt được..."></textarea>
        </label>

        <label>
          Giới thiệu chi tiết (hiện ở trang chi tiết dự án, xuống dòng 2 lần để tách đoạn)
          <textarea id="proj-gioiThieu" rows="5" placeholder="Mô tả chi tiết bối cảnh dự án, giải pháp BIM/công nghệ áp dụng, kết quả nổi bật..."></textarea>
        </label>

        <label>
          Phạm vi &amp; Hạng mục thực hiện (mỗi dòng 1 ý)
          <textarea id="proj-phamVi" rows="4" placeholder="Mô hình hóa BIM đa bộ môn&#10;Kiểm tra va chạm Navisworks&#10;Bóc tách khối lượng 5D"></textarea>
        </label>

        <div class="grid2">
          <label>
            Ảnh đại diện dự án
            <input type="file" id="proj-coverFile" accept="image/*" />
            <div id="proj-cover-preview" class="thumb-row"></div>
          </label>
          <label>
            Thư viện nhiều hình ảnh dự án
            <input type="file" id="proj-galleryFiles" accept="image/*" multiple />
            <div id="proj-gallery-preview" class="thumb-row"></div>
          </label>
        </div>

        <label class="inline-check">
          <input type="checkbox" id="proj-noiBat" checked />
          Hiện nổi bật trên Trang chủ
        </label>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitProject(false)">
            1. Lưu Dự án (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitProject(true)">
            2. Lưu Dự án &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="proj-status-box" class="status-box"></div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Danh sách Dự án (<span id="proj-count">0</span>)</span>
        <a class="btn btn-ghost btn-mini" href="/site/du-an.html" target="_blank">Xem trang Dự án</a>
      </h2>
      <div id="proj-list" class="sw-list"></div>
    </section>
  </main>

  <!-- ========== MODE 6: QUẢN LÝ THƯ VIỆN FREE & LINK TẢI ========== -->
  <main class="wrap hidden" id="pane-library">
    <section class="panel">
      <h2>
        <span id="lib-heading">Thêm / Gắn Link tải Thư viện (Free Public)</span>
        <button type="button" class="btn btn-primary btn-mini" onclick="resetLibForm()">+ Thêm tài liệu mới</button>
      </h2>
      <form id="lib-form">
        <input type="hidden" id="lib-edit-id" value="" />
        <label>
          Tên tài liệu / Công cụ *
          <input type="text" id="lib-tieuDe" required placeholder="VD: Bộ Lisp AutoCAD xuất bảng tọa độ" />
        </label>

        <div class="grid2">
          <label>
            Phần mềm *
            <select id="lib-phanMem">
              <option value="Bảng tính">Bảng tính (Excel)</option>
              <option value="AutoCAD">AutoCAD</option>
              <option value="Revit">Revit</option>
              <option value="Civil 3D">Civil 3D</option>
              <option value="InfraWorks">InfraWorks</option>
              <option value="Navisworks">Navisworks</option>
              <option value="Chung">Chung (BIM / CDE)</option>
            </select>
          </label>
          <label>
            Danh mục *
            <select id="lib-danhMuc">
              <option value="CAD">CAD / Lisp &amp; Block</option>
              <option value="Bảng tính">Bảng tính Excel</option>
              <option value="Revit Family">Revit Family</option>
              <option value="Template">Template</option>
              <option value="Tài liệu thiết kế">Tài liệu thiết kế</option>
              <option value="Tài liệu BIM">Tài liệu BIM</option>
              <option value="Biểu mẫu">Biểu mẫu</option>
              <option value="Ebook">Ebook</option>
              <option value="Video hướng dẫn">Video hướng dẫn</option>
            </select>
          </label>
        </div>

        <div class="grid2">
          <label>
            Định dạng
            <select id="lib-dinhDang">
              <option value="ZIP">ZIP</option>
              <option value="DWG">DWG</option>
              <option value="RVT">RVT</option>
              <option value="LSP">LSP</option>
              <option value="PDF">PDF</option>
              <option value="DOCX">DOCX</option>
              <option value="XLSX">XLSX</option>
              <option value="Video">Video</option>
            </select>
          </label>
          <label>
            Thông tin phụ (phiên bản, dung lượng)
            <input type="text" id="lib-thongTin" placeholder="VD: Civil 3D 2024+ · 25 MB" />
          </label>
        </div>

        <div class="grid2">
          <label>
            Link tải trực tiếp / Google Drive / OneDrive / YouTube *
            <input type="url" id="lib-linkTai" placeholder="https://drive.google.com/... hoặc https://youtu.be/..." />
          </label>
          <label>
            Chữ trên nút bấm (mặc định: Tải về miễn phí)
            <input type="text" id="lib-nutText" value="Tải về miễn phí" placeholder="VD: Tải về miễn phí hoặc Xem video" />
          </label>
        </div>

        <label>
          Mô tả ngắn *
          <textarea id="lib-moTa" rows="3" required placeholder="Mô tả công dụng tài liệu / bộ file để mọi người tải về dùng ngay..."></textarea>
        </label>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitLib(false)">
            1. Lưu Thư viện (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitLib(true)">
            2. Lưu Thư viện &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="lib-status-box" class="status-box"></div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Danh sách Thư viện Free (<span id="lib-count">0</span>)</span>
        <a class="btn btn-ghost btn-mini" href="/site/thu-vien.html" target="_blank">Xem trang Thư viện</a>
      </h2>
      <div id="lib-list" class="sw-list"></div>
    </section>
  </main>

  <!-- ========== MODE 7: QUẢN LÝ DỰ ÁN BIM GIS 3D ========== -->
  <main class="wrap hidden" id="pane-bimgis">
    <section class="panel">
      <h2>
        <span id="bg-heading">Thêm / Sửa Dự án BIM GIS 3D</span>
        <button type="button" class="btn btn-primary btn-mini" onclick="resetBimgisForm()">+ Thêm dự án 3D mới</button>
      </h2>
      <form id="bg-form">
        <input type="hidden" id="bg-edit-id" value="" />
        <div class="grid2">
          <label>
            Nhóm hiển thị *
            <select id="bg-kind" onchange="toggleBimgisKind()">
              <option value="public">Danh sách dự án BIM GIS 3D công khai</option>
              <option value="key">Khu vực Các dự án trọng điểm</option>
            </select>
          </label>
          <label id="bg-id-wrap">
            Mã dự án 3D (?duan=...) *
            <input type="text" id="bg-id" placeholder="VD: vinh-hy hoặc cau-nhat-tan" />
          </label>
        </div>

        <div class="grid2">
          <label>
            Tên dự án *
            <input type="text" id="bg-name" required placeholder="VD: Cầu &amp; Tuyến đường Vĩnh Hy 3D" />
          </label>
          <label id="bg-meta2-wrap">
            Hệ tọa độ / Khu vực
            <input type="text" id="bg-meta2" value="WGS84 / VN-2000" placeholder="VD: WGS84 / VN-2000 hoặc Hạ tầng giao thông" />
          </label>
        </div>

        <div class="grid2">
          <label id="bg-count-wrap">
            Số lượng mô hình thành phần
            <input type="number" id="bg-count" value="1" min="0" />
          </label>
          <label id="bg-link-wrap">
            Link mở 3D tùy chọn (để trống sẽ tự mở bimgis/index.html?duan=...)
            <input type="text" id="bg-linkUrl" placeholder="VD: bimgis/index.html?duan=vinh-hy" />
          </label>
        </div>

        <label>
          Mô tả dự án BIM GIS 3D *
          <textarea id="bg-moTa" rows="4" required placeholder="Mô tả phạm vi mô hình IFC/BIM, tuyến đường, cầu, cao độ VN-2000 và tính năng trình diễn..."></textarea>
        </label>

        <label>
          Ảnh minh họa dự án 3D (tải từ máy tính)
          <input type="file" id="bg-anhFile" accept="image/*" />
          <div id="bg-anh-preview" class="thumb-row"></div>
        </label>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitBimgis(false)">
            1. Lưu BIM GIS 3D (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitBimgis(true)">
            2. Lưu &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="bg-status-box" class="status-box"></div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Danh sách BIM GIS 3D (<span id="bg-total-count">0</span>)</span>
        <a class="btn btn-ghost btn-mini" href="/site/bim-gis-3d.html" target="_blank">Xem trang BIM GIS 3D</a>
      </h2>
      <div id="bg-list" class="sw-list"></div>
    </section>
  </main>

  <!-- ========== MODE 8: QUẢN LÝ TIN TỨC & BÀI VIẾT ========== -->
  <main class="wrap hidden" id="pane-news">
    <section class="panel">
      <h2>
        <span id="news-heading">Thêm / Sửa Tin tức &amp; Bài viết</span>
        <button type="button" class="btn btn-primary btn-mini" onclick="resetNewsForm()">+ Thêm tin tức mới</button>
      </h2>
      <form id="news-form">
        <input type="hidden" id="news-edit-id" value="" />
        <div class="grid2">
          <label>
            Tiêu đề bài viết *
            <input type="text" id="news-tieuDe" required placeholder="VD: Phát hành BSVN-CAU hỗ trợ Civil 3D &amp; Revit" />
          </label>
          <label>
            Danh mục *
            <select id="news-danhMuc">
              <option value="Tin doanh nghiệp">Tin doanh nghiệp</option>
              <option value="Kiến thức BIM">Kiến thức BIM</option>
              <option value="Hướng dẫn phần mềm">Hướng dẫn phần mềm</option>
              <option value="Sự kiện &amp; Hội thảo">Sự kiện &amp; Hội thảo</option>
            </select>
          </label>
        </div>

        <div class="grid2">
          <label>
            Link Video YouTube (tùy chọn)
            <input type="url" id="news-youtube" placeholder="https://www.youtube.com/watch?v=..." oninput="updateNewsYtPreview()" />
          </label>
          <label>
            Link bài viết ngoài (nếu muốn bấm vào chuyển sang YouTube/trang khác)
            <input type="text" id="news-link" placeholder="Để trống nếu muốn mở trang chi tiết trên website" />
          </label>
        </div>
        <div id="news-yt-preview" class="yt-box"></div>

        <label>
          Mô tả ngắn (hiện trên thẻ tin tức) *
          <textarea id="news-moTa" rows="2" required placeholder="Tóm tắt nội dung chính của bài viết..."></textarea>
        </label>

        <label>
          Nội dung chi tiết bài viết (xuống dòng 2 lần để tách đoạn)
          <textarea id="news-noiDung" rows="6" placeholder="Nhập toàn bộ nội dung bài viết, hướng dẫn kỹ thuật hoặc thông báo chi tiết..."></textarea>
        </label>

        <div class="grid2">
          <label>
            Ảnh đại diện bài viết
            <input type="file" id="news-coverFile" accept="image/*" />
            <div id="news-cover-preview" class="thumb-row"></div>
          </label>
          <label>
            Thư viện hình ảnh đính kèm (tùy chọn)
            <input type="file" id="news-galleryFiles" accept="image/*" multiple />
            <div id="news-gallery-preview" class="thumb-row"></div>
          </label>
        </div>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitNews(false)">
            1. Lưu Tin tức (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitNews(true)">
            2. Lưu Tin tức &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="news-status-box" class="status-box"></div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Danh sách Tin tức (<span id="news-count">0</span>)</span>
        <a class="btn btn-ghost btn-mini" href="/site/tin-tuc.html" target="_blank">Xem trang Tin tức</a>
      </h2>
      <div id="news-list" class="sw-list"></div>
    </section>
  </main>

  <!-- ========== MODE: QUẢN LÝ ĐỐI TÁC ========== -->
  <main class="wrap hidden" id="pane-doitac">
    <section class="panel">
      <h2>
        <span id="doitac-heading">Thêm / Cập nhật Đối tác</span>
        <button type="button" class="btn btn-primary btn-mini" onclick="resetDoitacForm()">+ Thêm đối tác mới</button>
      </h2>
      <form id="doitac-form">
        <input type="hidden" id="doitac-edit-id" value="" />
        <div class="grid2">
          <label>
            Tên đơn vị *
            <input type="text" id="doitac-tieuDe" required placeholder="VD: Trường ĐH Giao thông Vận tải (UTC)" />
          </label>
          <label>
            Danh mục *
            <select id="doitac-danhMuc" required>
              <option value="Khách hàng tiêu biểu">Khách hàng tiêu biểu</option>
              <option value="Đối tác công nghệ">Đối tác công nghệ</option>
              <option value="Hãng phần mềm">Hãng phần mềm</option>
              <option value="Đối tác chuyên môn">Đối tác chuyên môn</option>
            </select>
          </label>
        </div>

        <label>
          Website đối tác (tùy chọn)
          <input type="text" id="doitac-link" placeholder="VD: https://utc.edu.vn" />
        </label>

        <label>
          Logo đơn vị *
          <input type="file" id="doitac-anhFile" accept="image/*" />
          <div id="doitac-anh-preview" class="thumb-row"></div>
        </label>

        <div class="actions-bar">
          <button type="button" class="btn btn-primary" onclick="submitDoitac(false)">
            1. Lưu Đối tác (Xem thử)
          </button>
          <button type="button" class="btn btn-success" onclick="submitDoitac(true)">
            2. Lưu Đối tác &amp; Tự động Đẩy lên GitHub
          </button>
        </div>
        <div id="doitac-status-box" class="status-box"></div>
      </form>
    </section>

    <section class="panel">
      <h2>
        <span>Danh sách Đối tác (<span id="doitac-count">0</span>)</span>
        <a class="btn btn-ghost btn-mini" href="/site/doi-tac.html" target="_blank">Xem trang Đối tác</a>
      </h2>
      <div id="doitac-list" class="sw-list"></div>
    </section>
  </main>

  <script>
    let allItems = [];
    let allModules = [];
    let currentCoverPath = "";
    let currentGallery = [];
    let pendingCoverData = null;
    let pendingGalleryData = [];
    let currentModImg = "";
    let pendingModImg = null;
    let cdeData = {};
    let pendingCdeImg = null;
    let allTeam = [];
    let currentTeamImg = "";
    let pendingTeamImg = null;
    let allDoitac = [];
    let currentDoitacImg = "";
    let pendingDoitacImg = null;
    let allProjects = [];
    let currentProjCover = "";
    let currentProjGallery = [];
    let pendingProjCover = null;
    let pendingProjGallery = [];
    let allLib = [];
    let allBimgisPublic = [];
    let allBimgisKey = [];
    let currentBgImg = "";
    let pendingBgImg = null;
    let allNews = [];
    let currentNewsCover = "";
    let currentNewsGallery = [];
    let pendingNewsCover = null;
    let pendingNewsGallery = [];

    function switchMode(mode) {
      document.getElementById("pane-modules").classList.toggle("hidden", mode !== "modules");
      document.getElementById("pane-software").classList.toggle("hidden", mode !== "software");
      document.getElementById("pane-cde").classList.toggle("hidden", mode !== "cde");
      document.getElementById("pane-team").classList.toggle("hidden", mode !== "team");
      document.getElementById("pane-projects").classList.toggle("hidden", mode !== "projects");
      document.getElementById("pane-library").classList.toggle("hidden", mode !== "library");
      document.getElementById("pane-bimgis").classList.toggle("hidden", mode !== "bimgis");
      document.getElementById("pane-news").classList.toggle("hidden", mode !== "news");
      document.getElementById("pane-doitac").classList.toggle("hidden", mode !== "doitac");
      document.getElementById("tab-btn-modules").classList.toggle("active", mode === "modules");
      document.getElementById("tab-btn-software").classList.toggle("active", mode === "software");
      document.getElementById("tab-btn-cde").classList.toggle("active", mode === "cde");
      document.getElementById("tab-btn-team").classList.toggle("active", mode === "team");
      document.getElementById("tab-btn-projects").classList.toggle("active", mode === "projects");
      document.getElementById("tab-btn-library").classList.toggle("active", mode === "library");
      document.getElementById("tab-btn-bimgis").classList.toggle("active", mode === "bimgis");
      document.getElementById("tab-btn-news").classList.toggle("active", mode === "news");
      document.getElementById("tab-btn-doitac").classList.toggle("active", mode === "doitac");
    }

    function extractYtId(raw) {
      const s = String(raw || "").trim();
      if (!s) return "";
      if (/^[a-zA-Z0-9_-]{11}$/.test(s)) return s;
      const m = s.match(/(?:v=|youtu\.be\/|embed\/|shorts\/|live\/)([a-zA-Z0-9_-]{11})/);
      return m ? m[1] : "";
    }

    function updatePreviewBox(inputId, boxId) {
      const box = document.getElementById(boxId);
      const id = extractYtId(document.getElementById(inputId).value);
      if (!id) {
        box.style.display = "none";
        box.innerHTML = "";
        return;
      }
      box.style.display = "block";
      box.innerHTML = `<iframe src="https://www.youtube.com/embed/${id}?rel=0" allowfullscreen></iframe>`;
    }
    const updateYtPreview = () => updatePreviewBox("youtube", "yt-preview");
    const updateModYtPreview = () => updatePreviewBox("mod-youtube", "mod-yt-preview");
    const updateProjYtPreview = () => updatePreviewBox("proj-youtube", "proj-yt-preview");

    function readFileAsDataUrl(file) {
      return new Promise((resolve, reject) => {
        const r = new FileReader();
        r.onload = () => resolve({ name: file.name, dataUrl: r.result });
        r.onerror = reject;
        r.readAsDataURL(file);
      });
    }

    document.getElementById("mod-anhFile").addEventListener("change", async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      pendingModImg = await readFileAsDataUrl(f);
      renderModThumb();
    });

    document.getElementById("team-anhFile").addEventListener("change", async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      pendingTeamImg = await readFileAsDataUrl(f);
      renderTeamThumb();
    });

    document.getElementById("doitac-anhFile").addEventListener("change", async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      pendingDoitacImg = await readFileAsDataUrl(f);
      renderDoitacThumb();
    });

    document.getElementById("news-coverFile").addEventListener("change", async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      pendingNewsCover = await readFileAsDataUrl(f);
      renderNewsThumbs();
    });

    document.getElementById("news-galleryFiles").addEventListener("change", async (e) => {
      const files = Array.from(e.target.files || []);
      for (const f of files) {
        pendingNewsGallery.push(await readFileAsDataUrl(f));
      }
      renderNewsThumbs();
    });

    document.getElementById("proj-coverFile").addEventListener("change", async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      pendingProjCover = await readFileAsDataUrl(f);
      renderProjectThumbs();
    });

    document.getElementById("proj-galleryFiles").addEventListener("change", async (e) => {
      const files = Array.from(e.target.files || []);
      for (const f of files) {
        pendingProjGallery.push(await readFileAsDataUrl(f));
      }
      renderProjectThumbs();
    });

    document.getElementById("coverFile").addEventListener("change", async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      pendingCoverData = await readFileAsDataUrl(f);
      renderThumbs();
    });

    document.getElementById("galleryFiles").addEventListener("change", async (e) => {
      const files = Array.from(e.target.files || []);
      for (const f of files) {
        pendingGalleryData.push(await readFileAsDataUrl(f));
      }
      renderThumbs();
    });

    function renderModThumb() {
      const box = document.getElementById("mod-anh-preview");
      const src = pendingModImg ? pendingModImg.dataUrl : (currentModImg ? `/site/${currentModImg}` : "");
      box.innerHTML = src ? `<div class="thumb-wrap"><img src="${src}"></div>` : "";
    }

    function renderThumbs() {
      const cBox = document.getElementById("cover-preview");
      const coverSrc = pendingCoverData ? pendingCoverData.dataUrl : (currentCoverPath ? `/site/${currentCoverPath}` : "");
      cBox.innerHTML = coverSrc ? `<div class="thumb-wrap"><img src="${coverSrc}"></div>` : "";

      const gBox = document.getElementById("gallery-preview");
      let html = "";
      currentGallery.forEach((p, idx) => {
        html += `<div class="thumb-wrap"><img src="/site/${p}"><button type="button" class="thumb-del" onclick="removeExistingGallery(${idx})">x</button></div>`;
      });
      pendingGalleryData.forEach((obj, idx) => {
        html += `<div class="thumb-wrap"><img src="${obj.dataUrl}"><button type="button" class="thumb-del" onclick="removePendingGallery(${idx})">x</button></div>`;
      });
      gBox.innerHTML = html;
    }

    function removeExistingGallery(idx) { currentGallery.splice(idx, 1); renderThumbs(); }
    function removePendingGallery(idx) { pendingGalleryData.splice(idx, 1); renderThumbs(); }

    function showStatus(boxId, msg, ok) {
      const box = document.getElementById(boxId);
      box.className = "status-box " + (ok ? "ok" : "err");
      box.textContent = msg;
    }

    async function loadModules() {
      const res = await fetch("/api/modules");
      const data = await res.json();
      allModules = data.items || [];
      document.getElementById("mod-count").textContent = allModules.length;
      const list = document.getElementById("mod-list");
      list.innerHTML = allModules.map((m) => {
        const thumb = m.anh ? `/site/${m.anh}` : "/site/assets/images/BSVNTools.jpg";
        return `
          <div class="sw-row">
            <img src="${thumb}" alt="" />
            <div class="sw-row-info">
              <strong><span class="mod-pill">${m.ma}</span>${m.ten}</strong>
              <span>Giá: ${m.gia || "Liên hệ"} · ${m.linkTai ? "Có link tải ↗" : "Chưa có link tải"} ${m.youtube ? "· Có video" : ""}</span>
            </div>
            <div class="sw-row-btns">
              <button type="button" class="btn btn-primary btn-mini" onclick="editModule('${m.id}')">Sửa</button>
              <button type="button" class="btn btn-danger" onclick="deleteModule('${m.id}', '${(m.ma || "").replace(/'/g, "")}')">Xóa</button>
            </div>
          </div>`;
      }).join("");
    }

    function resetModuleForm() {
      document.getElementById("mod-form").reset();
      document.getElementById("mod-edit-id").value = "";
      document.getElementById("mod-gia").value = "Liên hệ";
      document.getElementById("mod-heading").textContent = "Thêm sản phẩm BSVN BIM Tools mới";
      currentModImg = "";
      pendingModImg = null;
      renderModThumb();
      updateModYtPreview();
    }

    function editModule(id) {
      const m = allModules.find((x) => x.id === id);
      if (!m) return;
      document.getElementById("mod-edit-id").value = m.id || "";
      document.getElementById("mod-heading").textContent = "Đang sửa: " + (m.ma || m.ten);
      document.getElementById("mod-ma").value = m.ma || "";
      document.getElementById("mod-ten").value = m.ten || "";
      document.getElementById("mod-gioiThieu").value = m.gioiThieu || "";
      document.getElementById("mod-youtube").value = m.youtube || "";
      document.getElementById("mod-linkTai").value = m.linkTai || "";
      document.getElementById("mod-gia").value = m.gia || "Liên hệ";
      currentModImg = m.anh || "";
      pendingModImg = null;
      renderModThumb();
      updateModYtPreview();
      switchMode("modules");
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function deleteModule(id, ma) {
      if (!confirm(`Xóa sản phẩm "${ma}" khỏi bộ BSVN BIM Tools?`)) return;
      const res = await fetch("/api/modules/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id }),
      });
      const data = await res.json();
      showStatus("mod-status-box", data.message || "Đã xóa.", res.ok);
      if (document.getElementById("mod-edit-id").value === id) resetModuleForm();
      await loadModules();
    }

    async function submitModule(pushToGithub) {
      const ma = document.getElementById("mod-ma").value.trim();
      const ten = document.getElementById("mod-ten").value.trim();
      const gioiThieu = document.getElementById("mod-gioiThieu").value.trim();
      if (!ma || !ten || !gioiThieu) {
        showStatus("mod-status-box", "Vui lòng nhập Mã sản phẩm, Tên sản phẩm và Giới thiệu.", false);
        return;
      }
      showStatus("mod-status-box", pushToGithub ? "Đang lưu & đẩy lên GitHub..." : "Đang lưu...", true);
      const res = await fetch("/api/modules/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          editId: document.getElementById("mod-edit-id").value.trim(),
          ma,
          ten,
          gioiThieu,
          youtube: document.getElementById("mod-youtube").value.trim(),
          linkTai: document.getElementById("mod-linkTai").value.trim(),
          gia: document.getElementById("mod-gia").value.trim() || "Liên hệ",
          existingImg: currentModImg,
          anhImage: pendingModImg,
          pushToGithub,
        }),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        showStatus("mod-status-box", data.message, true);
        if (data.item) editModule(data.item.id);
        await loadModules();
      } else {
        showStatus("mod-status-box", data.message || "Có lỗi xảy ra.", false);
      }
    }

    async function loadList() {
      const res = await fetch("/api/software");
      const data = await res.json();
      allItems = data.items || [];
      document.getElementById("sw-count").textContent = allItems.length;
      const list = document.getElementById("sw-list");
      list.innerHTML = allItems.map((it) => {
        const href = it.link ? `/site/${it.link}` : `/site/phan-mem/chi-tiet.html?id=${encodeURIComponent(it.id || "")}`;
        const thumb = it.anh ? `/site/${it.anh}` : "/site/assets/images/BS-Logo.png";
        return `
          <div class="sw-row">
            <img src="${thumb}" alt="" />
            <div class="sw-row-info">
              <strong title="${it.tieuDe}">${it.tieuDe}</strong>
              <span>${it.danhMuc || ""} ${it.youtube ? "· Có YouTube" : ""}</span>
            </div>
            <div class="sw-row-btns">
              <a class="btn btn-ghost btn-mini" href="${href}" target="_blank">Xem</a>
              <button type="button" class="btn btn-primary btn-mini" onclick="editItem('${it.id || ""}')">Sửa</button>
              <button type="button" class="btn btn-danger" onclick="deleteItem('${it.id || ""}', '${(it.tieuDe || "").replace(/'/g, "")}')">Xóa</button>
            </div>
          </div>`;
      }).join("");
    }

    function resetForm() {
      document.getElementById("sw-form").reset();
      document.getElementById("edit-id").value = "";
      document.getElementById("form-heading").textContent = "Thêm phần mềm mới";
      document.getElementById("nhaPhatTrien").value = "BIMTECH";
      document.getElementById("noiBat").checked = true;
      currentCoverPath = "";
      currentGallery = [];
      pendingCoverData = null;
      pendingGalleryData = [];
      renderThumbs();
      updateYtPreview();
    }

    function editItem(id) {
      const it = allItems.find((x) => x.id === id);
      if (!it) return;
      document.getElementById("edit-id").value = it.id || "";
      document.getElementById("form-heading").textContent = "Đang sửa: " + it.tieuDe;
      document.getElementById("tieuDe").value = it.tieuDe || "";
      document.getElementById("danhMuc").value = it.danhMuc || "Plugin & Add-in";
      document.getElementById("nhan").value = it.nhan || "Tự phát triển";
      document.getElementById("nhaPhatTrien").value = it.nhaPhatTrien || "BIMTECH";
      document.getElementById("phienBan").value = it.phienBan || "";
      document.getElementById("the").value = (it.the || []).join(", ");
      document.getElementById("youtube").value = it.youtube || "";
      document.getElementById("moTa").value = it.moTa || "";
      document.getElementById("gioiThieu").value = it.gioiThieu || "";
      document.getElementById("tinhNang").value = (it.tinhNang || []).join("\n");
      document.getElementById("noiBat").checked = Boolean(it.noiBat);
      currentCoverPath = it.anh || "";
      currentGallery = Array.isArray(it.hinhAnh) ? it.hinhAnh.slice() : [];
      pendingCoverData = null;
      pendingGalleryData = [];
      renderThumbs();
      updateYtPreview();
      switchMode("software");
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function deleteItem(id, name) {
      if (!confirm(`Xóa phần mềm "${name}" khỏi website?`)) return;
      const res = await fetch("/api/software/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id }),
      });
      const data = await res.json();
      showStatus("status-box", data.message || "Đã xóa.", res.ok);
      if ((document.getElementById("edit-id").value || "") === id) resetForm();
      await loadList();
    }

    async function submitSoftware(pushToGithub) {
      const tieuDe = document.getElementById("tieuDe").value.trim();
      const moTa = document.getElementById("moTa").value.trim();
      if (!tieuDe || !moTa) {
        showStatus("status-box", "Vui lòng nhập Tên phần mềm và Mô tả ngắn.", false);
        return;
      }
      showStatus("status-box", pushToGithub ? "Đang lưu và đẩy lên GitHub..." : "Đang lưu vào Website...", true);

      const payload = {
        editId: document.getElementById("edit-id").value.trim(),
        tieuDe,
        danhMuc: document.getElementById("danhMuc").value,
        nhan: document.getElementById("nhan").value,
        nhaPhatTrien: document.getElementById("nhaPhatTrien").value.trim() || "BIMTECH",
        phienBan: document.getElementById("phienBan").value.trim(),
        the: document.getElementById("the").value.split(",").map((s) => s.trim()).filter(Boolean),
        youtube: document.getElementById("youtube").value.trim(),
        moTa,
        gioiThieu: document.getElementById("gioiThieu").value.trim(),
        tinhNang: document.getElementById("tinhNang").value.split("\n").map((s) => s.trim()).filter(Boolean),
        noiBat: document.getElementById("noiBat").checked,
        existingCover: currentCoverPath,
        existingGallery: currentGallery,
        coverImage: pendingCoverData,
        galleryImages: pendingGalleryData,
        pushToGithub,
      };

      const res = await fetch("/api/software/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        showStatus("status-box", data.message, true);
        if (data.item) editItem(data.item.id);
        await loadList();
      } else {
        showStatus("status-box", data.message || "Có lỗi xảy ra.", false);
      }
    }

    document.getElementById("cde-anhFile").addEventListener("change", async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      pendingCdeImg = await readFileAsDataUrl(f);
      renderCdeThumb();
    });

    function renderCdeThumb() {
      const box = document.getElementById("cde-anh-preview");
      const src = pendingCdeImg ? pendingCdeImg.dataUrl : (cdeData.anh ? `/site/${cdeData.anh}` : "");
      box.innerHTML = src ? `<div class="thumb-wrap"><img src="${src}"></div>` : "";
    }

    function renderCdeVideos() {
      const vids = Array.isArray(cdeData.videos) ? cdeData.videos : [];
      document.getElementById("cde-vid-count").textContent = vids.length;
      const box = document.getElementById("cde-vid-list");
      box.innerHTML = vids.length
        ? vids.map((v, idx) => `
            <div class="sw-row">
              <div class="sw-row-info">
                <strong>${v.tieuDe}</strong>
                <span>${v.youtube}</span>
              </div>
              <button type="button" class="btn btn-danger" onclick="removeCdeVideo(${idx})">Xóa</button>
            </div>`).join("")
        : `<p style="color:#94a3b8;font-size:13px;">Chưa có video nào. Thêm ở ô phía trên rồi bấm Lưu CDE.</p>`;
    }

    function addCdeVideo() {
      const title = document.getElementById("cde-vid-title").value.trim();
      const url = document.getElementById("cde-vid-url").value.trim();
      const desc = document.getElementById("cde-vid-desc").value.trim();
      if (!title || !url) {
        showStatus("cde-status-box", "Nhập Tiêu đề video và Link YouTube.", false);
        return;
      }
      if (!Array.isArray(cdeData.videos)) cdeData.videos = [];
      cdeData.videos.push({ tieuDe: title, youtube: url, moTa: desc });
      document.getElementById("cde-vid-title").value = "";
      document.getElementById("cde-vid-url").value = "";
      document.getElementById("cde-vid-desc").value = "";
      renderCdeVideos();
      showStatus("cde-status-box", "Đã thêm vào danh sách tạm — nhớ bấm '1. Lưu CDE' hoặc '2. Lưu CDE & Đẩy GitHub'!", true);
    }

    function removeCdeVideo(idx) {
      cdeData.videos.splice(idx, 1);
      renderCdeVideos();
    }

    async function loadCde() {
      const res = await fetch("/api/cde");
      const data = await res.json();
      cdeData = data.cde || {};
      document.getElementById("cde-tieuDe").value = cdeData.tieuDe || "";
      document.getElementById("cde-loginUrl").value = cdeData.loginUrl || "https://lachongcde.com/Login";
      document.getElementById("cde-moTaNgan").value = cdeData.moTaNgan || "";
      document.getElementById("cde-gioiThieu").value = cdeData.gioiThieu || "";
      document.getElementById("cde-loiIch").value = Array.isArray(cdeData.loiIch) ? cdeData.loiIch.join("\n") : "";
      renderCdeThumb();
      renderCdeVideos();
    }

    async function submitCde(pushToGithub) {
      showStatus("cde-status-box", pushToGithub ? "Đang lưu CDE & đẩy lên GitHub..." : "Đang lưu CDE...", true);
      const res = await fetch("/api/cde/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          tieuDe: document.getElementById("cde-tieuDe").value.trim(),
          loginUrl: document.getElementById("cde-loginUrl").value.trim(),
          moTaNgan: document.getElementById("cde-moTaNgan").value.trim(),
          gioiThieu: document.getElementById("cde-gioiThieu").value.trim(),
          loiIch: document.getElementById("cde-loiIch").value.split("\n").map((s) => s.trim()).filter(Boolean),
          videos: cdeData.videos || [],
          chiTiet: cdeData.chiTiet || [],
          existingImg: cdeData.anh || "",
          anhImage: pendingCdeImg,
          pushToGithub,
        }),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        cdeData = data.cde || cdeData;
        pendingCdeImg = null;
        renderCdeThumb();
        showStatus("cde-status-box", data.message, true);
      } else {
        showStatus("cde-status-box", data.message || "Có lỗi xảy ra.", false);
      }
    }

    async function pushOnly() {
      const activeMode = !document.getElementById("pane-modules").classList.contains("hidden")
        ? "mod-status-box"
        : !document.getElementById("pane-cde").classList.contains("hidden")
          ? "cde-status-box"
          : !document.getElementById("pane-team").classList.contains("hidden")
            ? "team-status-box"
            : !document.getElementById("pane-projects").classList.contains("hidden")
              ? "proj-status-box"
              : !document.getElementById("pane-library").classList.contains("hidden")
                ? "lib-status-box"
                : !document.getElementById("pane-bimgis").classList.contains("hidden")
                  ? "bg-status-box"
                  : !document.getElementById("pane-news").classList.contains("hidden")
                    ? "news-status-box"
                    : !document.getElementById("pane-doitac").classList.contains("hidden")
                      ? "doitac-status-box"
                      : "status-box";
      showStatus(activeMode, "Đang đồng bộ và đẩy toàn bộ Website lên GitHub...", true);
      const res = await fetch("/api/git-push", { method: "POST" });
      const data = await res.json();
      showStatus(activeMode, data.log || data.message || "", Boolean(data.ok));
    }

    // ---------- MODE 4: NHÂN SỰ ----------
    function renderTeamThumb() {
      const box = document.getElementById("team-anh-preview");
      const src = pendingTeamImg ? pendingTeamImg.dataUrl : (currentTeamImg ? `/site/${currentTeamImg}` : "");
      box.innerHTML = src ? `<div class="thumb-wrap"><img src="${src}"></div>` : "";
    }

    function resetTeamForm() {
      document.getElementById("team-form").reset();
      document.getElementById("team-edit-id").value = "";
      document.getElementById("team-heading").textContent = "Thêm nhân sự mới";
      document.getElementById("team-placeholder").checked = false;
      currentTeamImg = "";
      pendingTeamImg = null;
      renderTeamThumb();
    }

    function editTeam(id) {
      const it = allTeam.find((x) => x.id === id);
      if (!it) return;
      document.getElementById("team-edit-id").value = it.id || "";
      document.getElementById("team-heading").textContent = (it.placeholder ? "Thay người vào ô (+): " : "Sửa nhân sự: ") + (it.ten || "");
      document.getElementById("team-ten").value = it.placeholder ? "" : (it.ten || "");
      document.getElementById("team-chucVu").value = it.chucVu || "";
      document.getElementById("team-kyNang").value = Array.isArray(it.kyNang) ? it.kyNang.join(", ") : "";
      document.getElementById("team-moTa").value = it.placeholder ? "" : (it.moTa || "");
      document.getElementById("team-placeholder").checked = false;
      currentTeamImg = it.anh || "";
      pendingTeamImg = null;
      renderTeamThumb();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function loadTeam() {
      const res = await fetch("/api/team");
      const data = await res.json();
      allTeam = data.items || [];
      document.getElementById("team-count").textContent = allTeam.length;
      const box = document.getElementById("team-list");
      box.innerHTML = allTeam.map((it) => `
        <div class="sw-item">
          <div>
            <strong>${it.placeholder ? "[Ô + chờ] " : ""}${it.ten || ""}</strong>
            <small>${it.chucVu || ""} ${Array.isArray(it.kyNang) && it.kyNang.length ? " · " + it.kyNang.join(", ") : ""}</small>
          </div>
          <div style="display:flex;gap:6px;flex-shrink:0">
            <button type="button" class="btn btn-primary btn-mini" onclick='editTeam(${JSON.stringify(it.id)})'>${it.placeholder ? "Thay người" : "Sửa"}</button>
            <button type="button" class="btn btn-danger btn-mini" onclick='deleteTeam(${JSON.stringify(it.id)}, ${JSON.stringify(it.ten || "")})'>Xóa</button>
          </div>
        </div>
      `).join("");
    }

    async function submitTeam(pushToGithub) {
      const ten = document.getElementById("team-ten").value.trim();
      const chucVu = document.getElementById("team-chucVu").value.trim();
      const moTa = document.getElementById("team-moTa").value.trim();
      if (!ten || !chucVu || !moTa) {
        showStatus("team-status-box", "Vui lòng nhập đủ Họ tên, Chức danh và Nội dung giới thiệu.", false);
        return;
      }
      showStatus("team-status-box", pushToGithub ? "Đang lưu nhân sự & đẩy lên GitHub..." : "Đang lưu nhân sự...", true);
      const res = await fetch("/api/team/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          editId: document.getElementById("team-edit-id").value.trim(),
          ten,
          chucVu,
          kyNang: document.getElementById("team-kyNang").value,
          moTa,
          placeholder: document.getElementById("team-placeholder").checked,
          existingImg: currentTeamImg,
          anhImage: pendingTeamImg,
          pushToGithub,
        }),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        showStatus("team-status-box", data.message, true);
        pendingTeamImg = null;
        await loadTeam();
      } else {
        showStatus("team-status-box", data.message || "Có lỗi xảy ra.", false);
      }
    }

    async function deleteTeam(id, name) {
      if (!confirm(`Xóa nhân sự '${name}'?`)) return;
      const res = await fetch("/api/team/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id }),
      });
      const data = await res.json();
      showStatus("team-status-box", data.message || "", Boolean(res.ok && data.ok));
      await loadTeam();
    }

    // ---------- MODE: ĐỐI TÁC ----------
    function renderDoitacThumb() {
      const box = document.getElementById("doitac-anh-preview");
      const src = pendingDoitacImg ? pendingDoitacImg.dataUrl : (currentDoitacImg ? `/site/${currentDoitacImg}` : "");
      box.innerHTML = src ? `<div class="thumb-wrap"><img src="${src}"></div>` : "";
    }

    function resetDoitacForm() {
      document.getElementById("doitac-form").reset();
      document.getElementById("doitac-edit-id").value = "";
      document.getElementById("doitac-heading").textContent = "Thêm đối tác mới";
      currentDoitacImg = "";
      pendingDoitacImg = null;
      renderDoitacThumb();
    }

    function editDoitac(key) {
      const it = allDoitac.find((x) => (x.tieuDe || "") === key);
      if (!it) return;
      document.getElementById("doitac-edit-id").value = it.tieuDe || "";
      document.getElementById("doitac-heading").textContent = "Sửa đối tác: " + (it.tieuDe || "");
      document.getElementById("doitac-tieuDe").value = it.tieuDe || "";
      document.getElementById("doitac-danhMuc").value = it.danhMuc || "Khách hàng tiêu biểu";
      document.getElementById("doitac-link").value = it.link || "";
      currentDoitacImg = it.anh || "";
      pendingDoitacImg = null;
      renderDoitacThumb();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function loadDoitac() {
      const res = await fetch("/api/doitac");
      const data = await res.json();
      allDoitac = data.items || [];
      document.getElementById("doitac-count").textContent = allDoitac.length;
      const box = document.getElementById("doitac-list");
      box.innerHTML = allDoitac.map((it) => `
        <div class="sw-item">
          <div style="display:flex;align-items:center;gap:10px">
            ${it.anh ? `<img src="/site/${it.anh}" style="width:46px;height:46px;object-fit:contain;background:#fff;border-radius:6px;padding:3px">` : ""}
            <div>
              <strong>${it.tieuDe || ""}</strong>
              <small>${it.danhMuc || ""}${it.link ? " · " + it.link : ""}</small>
            </div>
          </div>
          <div style="display:flex;gap:6px;flex-shrink:0">
            <button type="button" class="btn btn-primary btn-mini" onclick='editDoitac(${JSON.stringify(it.tieuDe || "")})'>Sửa</button>
            <button type="button" class="btn btn-danger btn-mini" onclick='deleteDoitac(${JSON.stringify(it.tieuDe || "")})'>Xóa</button>
          </div>
        </div>
      `).join("");
    }

    async function submitDoitac(pushToGithub) {
      const tieuDe = document.getElementById("doitac-tieuDe").value.trim();
      const danhMuc = document.getElementById("doitac-danhMuc").value;
      if (!tieuDe || !danhMuc) {
        showStatus("doitac-status-box", "Vui lòng nhập Tên đơn vị và Danh mục.", false);
        return;
      }
      if (!currentDoitacImg && !pendingDoitacImg) {
        showStatus("doitac-status-box", "Vui lòng tải logo đơn vị lên.", false);
        return;
      }
      showStatus("doitac-status-box", pushToGithub ? "Đang lưu đối tác & đẩy lên GitHub..." : "Đang lưu đối tác...", true);
      const res = await fetch("/api/doitac/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          editId: document.getElementById("doitac-edit-id").value.trim(),
          tieuDe,
          danhMuc,
          link: document.getElementById("doitac-link").value,
          existingImg: currentDoitacImg,
          anhImage: pendingDoitacImg,
          pushToGithub,
        }),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        showStatus("doitac-status-box", data.message, true);
        pendingDoitacImg = null;
        resetDoitacForm();
        await loadDoitac();
      } else {
        showStatus("doitac-status-box", data.message || "Có lỗi xảy ra.", false);
      }
    }

    async function deleteDoitac(key) {
      if (!confirm(`Xóa đối tác '${key}'?`)) return;
      const res = await fetch("/api/doitac/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: key }),
      });
      const data = await res.json();
      showStatus("doitac-status-box", data.message || "", Boolean(res.ok && data.ok));
      await loadDoitac();
    }

    // ---------- MODE 5: DỰ ÁN ----------
    function renderProjectThumbs() {
      const cBox = document.getElementById("proj-cover-preview");
      const coverSrc = pendingProjCover ? pendingProjCover.dataUrl : (currentProjCover ? `/site/${currentProjCover}` : "");
      cBox.innerHTML = coverSrc ? `<div class="thumb-wrap"><img src="${coverSrc}"></div>` : "";

      const gBox = document.getElementById("proj-gallery-preview");
      let html = "";
      currentProjGallery.forEach((p, idx) => {
        html += `<div class="thumb-wrap"><img src="/site/${p}"><button type="button" class="thumb-del" onclick="removeExistingProjGallery(${idx})">x</button></div>`;
      });
      pendingProjGallery.forEach((obj, idx) => {
        html += `<div class="thumb-wrap"><img src="${obj.dataUrl}"><button type="button" class="thumb-del" onclick="removePendingProjGallery(${idx})">x</button></div>`;
      });
      gBox.innerHTML = html;
    }

    function removeExistingProjGallery(idx) { currentProjGallery.splice(idx, 1); renderProjectThumbs(); }
    function removePendingProjGallery(idx) { pendingProjGallery.splice(idx, 1); renderProjectThumbs(); }

    function resetProjectForm() {
      document.getElementById("proj-form").reset();
      document.getElementById("proj-edit-id").value = "";
      document.getElementById("proj-heading").textContent = "Thêm Dự án mới";
      document.getElementById("proj-noiBat").checked = true;
      currentProjCover = "";
      currentProjGallery = [];
      pendingProjCover = null;
      pendingProjGallery = [];
      updateProjYtPreview();
      renderProjectThumbs();
    }

    function editProject(id) {
      const it = allProjects.find((x) => x.id === id);
      if (!it) return;
      document.getElementById("proj-edit-id").value = it.id || "";
      document.getElementById("proj-heading").textContent = "Đang sửa dự án: " + (it.tieuDe || "");
      document.getElementById("proj-tieuDe").value = it.tieuDe || "";
      document.getElementById("proj-danhMuc").value = it.danhMuc || "Dự án BIM";
      document.getElementById("proj-nhan").value = it.nhan || "";
      document.getElementById("proj-diaDiem").value = [it.diaDiem, it.nam].filter(Boolean).join(" · ");
      document.getElementById("proj-chuDauTu").value = it.chuDauTu || "";
      document.getElementById("proj-youtube").value = it.youtube || "";
      document.getElementById("proj-bimgisLink").value = it.bimgisLink || "";
      document.getElementById("proj-moTa").value = it.moTa || "";
      document.getElementById("proj-gioiThieu").value = it.gioiThieu || "";
      document.getElementById("proj-phamVi").value = Array.isArray(it.phamVi) ? it.phamVi.join("\n") : "";
      document.getElementById("proj-noiBat").checked = Boolean(it.noiBat);
      currentProjCover = it.anh || "";
      currentProjGallery = Array.isArray(it.hinhAnh) ? it.hinhAnh.slice() : [];
      pendingProjCover = null;
      pendingProjGallery = [];
      updateProjYtPreview();
      renderProjectThumbs();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function loadProjects() {
      const res = await fetch("/api/projects");
      const data = await res.json();
      allProjects = data.items || [];
      document.getElementById("proj-count").textContent = allProjects.length;
      const box = document.getElementById("proj-list");
      box.innerHTML = allProjects.map((it) => `
        <div class="sw-item">
          <div>
            <strong>${it.tieuDe || ""}</strong>
            <small>${it.danhMuc || ""}${it.diaDiem ? " · " + it.diaDiem : ""}${it.youtube ? " · Video" : ""}${Array.isArray(it.hinhAnh) && it.hinhAnh.length ? " · " + it.hinhAnh.length + " ảnh" : ""}</small>
          </div>
          <div style="display:flex;gap:6px;flex-shrink:0">
            <a class="btn btn-ghost btn-mini" href="/site/du-an-chi-tiet.html?id=${encodeURIComponent(it.id || "")}" target="_blank">Xem</a>
            <button type="button" class="btn btn-primary btn-mini" onclick='editProject(${JSON.stringify(it.id || "")})'>Sửa</button>
            <button type="button" class="btn btn-danger btn-mini" onclick='deleteProject(${JSON.stringify(it.id || "")}, ${JSON.stringify(it.tieuDe || "")})'>Xóa</button>
          </div>
        </div>
      `).join("");
    }

    async function submitProject(pushToGithub) {
      const tieuDe = document.getElementById("proj-tieuDe").value.trim();
      const moTa = document.getElementById("proj-moTa").value.trim();
      if (!tieuDe || !moTa) {
        showStatus("proj-status-box", "Vui lòng nhập Tên dự án và Mô tả ngắn.", false);
        return;
      }
      showStatus("proj-status-box", pushToGithub ? "Đang lưu dự án & đẩy lên GitHub..." : "Đang lưu dự án...", true);
      const res = await fetch("/api/projects/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          editId: document.getElementById("proj-edit-id").value.trim(),
          tieuDe,
          danhMuc: document.getElementById("proj-danhMuc").value,
          nhan: document.getElementById("proj-nhan").value.trim(),
          diaDiemRaw: document.getElementById("proj-diaDiem").value.trim(),
          chuDauTu: document.getElementById("proj-chuDauTu").value.trim(),
          youtube: document.getElementById("proj-youtube").value.trim(),
          bimgisLink: document.getElementById("proj-bimgisLink").value.trim(),
          moTa,
          gioiThieu: document.getElementById("proj-gioiThieu").value.trim(),
          phamVi: document.getElementById("proj-phamVi").value.split("\n").map((s) => s.trim()).filter(Boolean),
          noiBat: document.getElementById("proj-noiBat").checked,
          existingCover: currentProjCover,
          existingGallery: currentProjGallery,
          coverImage: pendingProjCover,
          galleryImages: pendingProjGallery,
          pushToGithub,
        }),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        showStatus("proj-status-box", data.message, true);
        pendingProjCover = null;
        pendingProjGallery = [];
        await loadProjects();
      } else {
        showStatus("proj-status-box", data.message || "Có lỗi xảy ra.", false);
      }
    }

    async function deleteProject(id, name) {
      if (!confirm(`Xóa dự án '${name}'?`)) return;
      const res = await fetch("/api/projects/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id }),
      });
      const data = await res.json();
      showStatus("proj-status-box", data.message || "", Boolean(res.ok && data.ok));
      await loadProjects();
    }

    // ---------- MODE 6: THƯ VIỆN FREE ----------
    function resetLibForm() {
      document.getElementById("lib-form").reset();
      document.getElementById("lib-edit-id").value = "";
      document.getElementById("lib-heading").textContent = "Thêm / Gắn Link tải Thư viện (Free Public)";
      document.getElementById("lib-nutText").value = "Tải về miễn phí";
    }

    function editLib(id) {
      const it = allLib.find((x) => x.id === id);
      if (!it) return;
      document.getElementById("lib-edit-id").value = it.id || "";
      document.getElementById("lib-heading").textContent = "Đang sửa tài liệu: " + (it.tieuDe || "");
      document.getElementById("lib-tieuDe").value = it.tieuDe || "";
      document.getElementById("lib-phanMem").value = it.phanMem || "AutoCAD";
      document.getElementById("lib-danhMuc").value = it.danhMuc || "CAD";
      document.getElementById("lib-dinhDang").value = it.dinhDang || "ZIP";
      document.getElementById("lib-thongTin").value = Array.isArray(it.thongTin) ? it.thongTin.filter((v) => v !== "Tải tự do" && v !== "Xem tự do").join(" · ") : "";
      const btn = Array.isArray(it.nut) && it.nut[0] ? it.nut[0] : null;
      document.getElementById("lib-linkTai").value = btn && btn.href && btn.href !== "#danh-sach" ? btn.href : "";
      document.getElementById("lib-nutText").value = btn && btn.href && btn.href !== "#danh-sach" ? btn.text : "Tải về miễn phí";
      document.getElementById("lib-moTa").value = it.moTa || "";
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function loadLib() {
      const res = await fetch("/api/library");
      const data = await res.json();
      allLib = data.items || [];
      document.getElementById("lib-count").textContent = allLib.length;
      const box = document.getElementById("lib-list");
      box.innerHTML = allLib.map((it) => {
        const href = Array.isArray(it.nut) && it.nut[0] ? it.nut[0].href : "";
        const hasLink = href && href !== "#danh-sach";
        return `
          <div class="sw-item">
            <div>
              <strong>${it.tieuDe || ""}</strong>
              <small>${it.phanMem || ""} · ${it.danhMuc || ""} · ${hasLink ? "Đã gắn link tải" : "Chưa gắn link tải"}</small>
            </div>
            <div style="display:flex;gap:6px;flex-shrink:0">
              <button type="button" class="btn btn-primary btn-mini" onclick='editLib(${JSON.stringify(it.id || "")})'>Gắn link / Sửa</button>
              <button type="button" class="btn btn-danger btn-mini" onclick='deleteLib(${JSON.stringify(it.id || "")}, ${JSON.stringify(it.tieuDe || "")})'>Xóa</button>
            </div>
          </div>`;
      }).join("");
    }

    async function submitLib(pushToGithub) {
      const tieuDe = document.getElementById("lib-tieuDe").value.trim();
      const moTa = document.getElementById("lib-moTa").value.trim();
      if (!tieuDe || !moTa) {
        showStatus("lib-status-box", "Vui lòng nhập Tên tài liệu và Mô tả ngắn.", false);
        return;
      }
      showStatus("lib-status-box", pushToGithub ? "Đang lưu thư viện & đẩy lên GitHub..." : "Đang lưu thư viện...", true);
      const res = await fetch("/api/library/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          editId: document.getElementById("lib-edit-id").value.trim(),
          tieuDe,
          phanMem: document.getElementById("lib-phanMem").value,
          danhMuc: document.getElementById("lib-danhMuc").value,
          dinhDang: document.getElementById("lib-dinhDang").value,
          thongTinRaw: document.getElementById("lib-thongTin").value.trim(),
          linkTai: document.getElementById("lib-linkTai").value.trim(),
          nutText: document.getElementById("lib-nutText").value.trim(),
          moTa,
          pushToGithub,
        }),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        showStatus("lib-status-box", data.message, true);
        await loadLib();
      } else {
        showStatus("lib-status-box", data.message || "Có lỗi xảy ra.", false);
      }
    }

    async function deleteLib(id, name) {
      if (!confirm(`Xóa tài liệu '${name}'?`)) return;
      const res = await fetch("/api/library/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id }),
      });
      const data = await res.json();
      showStatus("lib-status-box", data.message || "", Boolean(res.ok && data.ok));
      await loadLib();
    }

    // ---------- MODE 7: DỰ ÁN BIM GIS 3D ----------
    document.getElementById("bg-anhFile").addEventListener("change", async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      pendingBgImg = await readFileAsDataUrl(f);
      renderBgThumb();
    });

    function renderBgThumb() {
      const box = document.getElementById("bg-anh-preview");
      const src = pendingBgImg ? pendingBgImg.dataUrl : (currentBgImg ? `/site/${currentBgImg}` : "");
      box.innerHTML = src ? `<div class="thumb-wrap"><img src="${src}"></div>` : "";
    }

    function toggleBimgisKind() {
      const kind = document.getElementById("bg-kind").value;
      document.getElementById("bg-count-wrap").style.display = kind === "public" ? "block" : "none";
      document.getElementById("bg-id").placeholder = kind === "public" ? "VD: vinh-hy hoặc du-an-moi" : "VD: vinh-hy (mã ?duan mở từ Trọng điểm)";
    }

    function resetBimgisForm() {
      document.getElementById("bg-form").reset();
      document.getElementById("bg-edit-id").value = "";
      document.getElementById("bg-heading").textContent = "Thêm Dự án BIM GIS 3D mới";
      document.getElementById("bg-meta2").value = "WGS84 / VN-2000";
      document.getElementById("bg-count").value = 1;
      currentBgImg = "";
      pendingBgImg = null;
      toggleBimgisKind();
      renderBgThumb();
    }

    function editBimgis(kind, id) {
      const list = kind === "key" ? allBimgisKey : allBimgisPublic;
      const it = list.find((x, idx) => (x.id || `trong-diem-${idx + 1}`) === id);
      if (!it) return;
      document.getElementById("bg-kind").value = kind;
      toggleBimgisKind();
      document.getElementById("bg-edit-id").value = id;
      document.getElementById("bg-heading").textContent = `Đang sửa (${kind === "key" ? "Trọng điểm" : "BIM-GIS"}): ` + (it.name || it.tieuDe || id);
      document.getElementById("bg-id").value = kind === "key" ? (it.duAnId || "") : (it.id || id);
      document.getElementById("bg-name").value = it.name || it.tieuDe || "";
      document.getElementById("bg-meta2").value = it.heToaDo || it.khuVuc || "WGS84 / VN-2000";
      document.getElementById("bg-count").value = Number(it.model_count ?? 1);
      document.getElementById("bg-linkUrl").value = it.linkUrl || "";
      document.getElementById("bg-moTa").value = it.moTa || "";
      currentBgImg = it.anh || "";
      pendingBgImg = null;
      renderBgThumb();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function loadBimgis() {
      const res = await fetch("/api/bimgis");
      const data = await res.json();
      allBimgisPublic = data.public || [];
      allBimgisKey = data.key || [];
      document.getElementById("bg-total-count").textContent = allBimgisPublic.length + allBimgisKey.length;
      const box = document.getElementById("bg-list");
      const rows = [
        ...allBimgisPublic.map((x) => ({ kind: "public", id: x.id, title: x.name || x.id, sub: `Công khai · ${x.model_count || 1} mô hình · ${x.heToaDo || "WGS84 / VN-2000"}`, img: x.anh || "assets/images/hero-bim-tech.jpg" })),
        ...allBimgisKey.map((x, idx) => ({ kind: "key", id: x.id || `trong-diem-${idx + 1}`, title: x.tieuDe || "", sub: `Trọng điểm · ${x.khuVuc || ""}`, img: x.anh || "assets/images/hero-bim-tech.jpg" })),
      ];
      box.innerHTML = rows.map((r) => `
        <div class="sw-item">
          <div style="display:flex;align-items:center;gap:12px;">
            <img src="/site/${r.img}" alt="" style="width:58px;height:42px;object-fit:cover;border-radius:6px;border:1px solid #334155;" />
            <div>
              <strong>${r.title}</strong>
              <small>${r.sub}</small>
            </div>
          </div>
          <div style="display:flex;gap:6px;flex-shrink:0">
            <button type="button" class="btn btn-primary btn-mini" onclick='editBimgis(${JSON.stringify(r.kind)}, ${JSON.stringify(r.id)})'>Sửa · Ảnh</button>
            <button type="button" class="btn btn-danger btn-mini" onclick='deleteBimgis(${JSON.stringify(r.kind)}, ${JSON.stringify(r.id)}, ${JSON.stringify(r.title)})'>Xóa</button>
          </div>
        </div>
      `).join("");
    }

    async function submitBimgis(pushToGithub) {
      const name = document.getElementById("bg-name").value.trim();
      const moTa = document.getElementById("bg-moTa").value.trim();
      if (!name || !moTa) {
        showStatus("bg-status-box", "Vui lòng nhập Tên dự án và Mô tả dự án.", false);
        return;
      }
      showStatus("bg-status-box", pushToGithub ? "Đang lưu BIM GIS 3D & đẩy lên GitHub..." : "Đang lưu BIM GIS 3D...", true);
      const res = await fetch("/api/bimgis/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          kind: document.getElementById("bg-kind").value,
          editId: document.getElementById("bg-edit-id").value.trim(),
          projectId: document.getElementById("bg-id").value.trim(),
          name,
          meta2: document.getElementById("bg-meta2").value.trim(),
          modelCount: Number(document.getElementById("bg-count").value || 1),
          linkUrl: document.getElementById("bg-linkUrl").value.trim(),
          moTa,
          existingImg: currentBgImg,
          anhImage: pendingBgImg,
          pushToGithub,
        }),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        showStatus("bg-status-box", data.message, true);
        pendingBgImg = null;
        await loadBimgis();
      } else {
        showStatus("bg-status-box", data.message || "Có lỗi xảy ra.", false);
      }
    }

    async function deleteBimgis(kind, id, title) {
      if (!confirm(`Xóa dự án BIM-GIS '${title}'?`)) return;
      const res = await fetch("/api/bimgis/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ kind, id }),
      });
      const data = await res.json();
      showStatus("bg-status-box", data.message || "", Boolean(res.ok && data.ok));
      await loadBimgis();
    }

    // ---------- MODE 8: TIN TỨC ----------
    function updateNewsYtPreview() {
      updatePreviewBox("news-youtube", "news-yt-preview");
    }

    function renderNewsThumbs() {
      const cBox = document.getElementById("news-cover-preview");
      const coverSrc = pendingNewsCover ? pendingNewsCover.dataUrl : (currentNewsCover ? `/site/${currentNewsCover}` : "");
      cBox.innerHTML = coverSrc ? `<div class="thumb-wrap"><img src="${coverSrc}"></div>` : "";

      const gBox = document.getElementById("news-gallery-preview");
      let html = "";
      currentNewsGallery.forEach((p, idx) => {
        html += `<div class="thumb-wrap"><img src="/site/${p}"><button type="button" class="thumb-del" onclick="removeExistingNewsGallery(${idx})">x</button></div>`;
      });
      pendingNewsGallery.forEach((obj, idx) => {
        html += `<div class="thumb-wrap"><img src="${obj.dataUrl}"><button type="button" class="thumb-del" onclick="removePendingNewsGallery(${idx})">x</button></div>`;
      });
      gBox.innerHTML = html;
    }

    function removeExistingNewsGallery(idx) { currentNewsGallery.splice(idx, 1); renderNewsThumbs(); }
    function removePendingNewsGallery(idx) { pendingNewsGallery.splice(idx, 1); renderNewsThumbs(); }

    function resetNewsForm() {
      document.getElementById("news-form").reset();
      document.getElementById("news-edit-id").value = "";
      document.getElementById("news-heading").textContent = "Thêm Tin tức & Bài viết mới";
      currentNewsCover = "";
      currentNewsGallery = [];
      pendingNewsCover = null;
      pendingNewsGallery = [];
      updateNewsYtPreview();
      renderNewsThumbs();
    }

    function editNews(id) {
      const it = allNews.find((x) => x.id === id);
      if (!it) return;
      document.getElementById("news-edit-id").value = it.id || "";
      document.getElementById("news-heading").textContent = "Đang sửa bài viết: " + (it.tieuDe || "");
      document.getElementById("news-tieuDe").value = it.tieuDe || "";
      document.getElementById("news-danhMuc").value = it.danhMuc || "Tin doanh nghiệp";
      document.getElementById("news-youtube").value = it.youtube || "";
      document.getElementById("news-link").value = it.link || "";
      document.getElementById("news-moTa").value = it.moTa || "";
      document.getElementById("news-noiDung").value = it.noiDung || "";
      currentNewsCover = it.anh || "";
      currentNewsGallery = Array.isArray(it.hinhAnh) ? it.hinhAnh.slice() : [];
      pendingNewsCover = null;
      pendingNewsGallery = [];
      updateNewsYtPreview();
      renderNewsThumbs();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    async function loadNews() {
      const res = await fetch("/api/news");
      const data = await res.json();
      allNews = data.items || [];
      document.getElementById("news-count").textContent = allNews.length;
      const box = document.getElementById("news-list");
      box.innerHTML = allNews.map((it) => {
        const href = it.link
          ? (/^https?:/.test(it.link) ? it.link : `/site/${it.link}`)
          : `/site/tin-tuc-chi-tiet.html?id=${encodeURIComponent(it.id || "")}`;
        return `
          <div class="sw-item">
            <div>
              <strong>${it.tieuDe || ""}</strong>
              <small>${it.danhMuc || ""}${it.ngay ? " · " + it.ngay : ""}${it.youtube ? " · Video" : ""}</small>
            </div>
            <div style="display:flex;gap:6px;flex-shrink:0">
              <a class="btn btn-ghost btn-mini" href="${href}" target="_blank">Xem</a>
              <button type="button" class="btn btn-primary btn-mini" onclick='editNews(${JSON.stringify(it.id || "")})'>Sửa</button>
              <button type="button" class="btn btn-danger btn-mini" onclick='deleteNews(${JSON.stringify(it.id || "")}, ${JSON.stringify(it.tieuDe || "")})'>Xóa</button>
            </div>
          </div>`;
      }).join("");
    }

    async function submitNews(pushToGithub) {
      const tieuDe = document.getElementById("news-tieuDe").value.trim();
      const moTa = document.getElementById("news-moTa").value.trim();
      if (!tieuDe || !moTa) {
        showStatus("news-status-box", "Vui lòng nhập Tiêu đề bài viết và Mô tả ngắn.", false);
        return;
      }
      showStatus("news-status-box", pushToGithub ? "Đang lưu tin tức & đẩy lên GitHub..." : "Đang lưu tin tức...", true);
      const res = await fetch("/api/news/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          editId: document.getElementById("news-edit-id").value.trim(),
          tieuDe,
          danhMuc: document.getElementById("news-danhMuc").value,
          youtube: document.getElementById("news-youtube").value.trim(),
          link: document.getElementById("news-link").value.trim(),
          moTa,
          noiDung: document.getElementById("news-noiDung").value.trim(),
          existingCover: currentNewsCover,
          existingGallery: currentNewsGallery,
          coverImage: pendingNewsCover,
          galleryImages: pendingNewsGallery,
          pushToGithub,
        }),
      });
      const data = await res.json();
      if (res.ok && data.ok) {
        showStatus("news-status-box", data.message, true);
        pendingNewsCover = null;
        pendingNewsGallery = [];
        await loadNews();
      } else {
        showStatus("news-status-box", data.message || "Có lỗi xảy ra.", false);
      }
    }

    async function deleteNews(id, name) {
      if (!confirm(`Xóa bài viết '${name}'?`)) return;
      const res = await fetch("/api/news/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id }),
      });
      const data = await res.json();
      showStatus("news-status-box", data.message || "", Boolean(res.ok && data.ok));
      await loadNews();
    }

    (async function initApp() {
      await Promise.all([loadModules(), loadList(), loadCde(), loadTeam(), loadProjects(), loadLib(), loadBimgis(), loadNews(), loadDoitac()]);
      const qp = new URLSearchParams(location.search);
      const tab = qp.get("tab");
      if (tab && ["modules", "software", "cde", "team", "projects", "library", "bimgis", "news", "doitac"].includes(tab)) {
        switchMode(tab);
      }
      const editId = qp.get("edit");
      const kind = qp.get("kind") || "public";
      const cat = qp.get("cat");
      if (tab === "modules" && editId) editModule(editId);
      if (tab === "team" && editId) editTeam(editId);
      if (tab === "projects" && editId) editProject(editId);
      if (tab === "doitac" && editId) editDoitac(editId);
      if (tab === "library" && cat) {
        const pmSel = document.getElementById("lib-phanMem");
        if (pmSel) pmSel.value = cat;
        if (cat === "Bảng tính") {
          const dmSel = document.getElementById("lib-danhMuc");
          const dfSel = document.getElementById("lib-dinhDang");
          if (dmSel) dmSel.value = "Bảng tính";
          if (dfSel) dfSel.value = "XLSX";
        }
      }
      if (tab === "library" && editId) editLib(editId);
      if (tab === "bimgis" && editId) editBimgis(kind, editId);
      if (tab === "news" && editId) editNews(editId);
    })();
  </script>
</body>
</html>
"""


class ManagerHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass

    def _send_json(self, status: int, data: Dict[str, Any]) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/":
            raw = ADMIN_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/api/cde":
            try:
                self._send_json(200, {"ok": True, "cde": _read_cde_data()})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/modules":
            try:
                self._send_json(200, {"ok": True, "items": _read_modules_list()})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/software":
            try:
                self._send_json(200, {"ok": True, "items": _read_software_list()})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/team":
            try:
                self._send_json(200, {"ok": True, "items": _read_team_list()})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/projects":
            try:
                self._send_json(200, {"ok": True, "items": _read_projects_list()})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/library":
            try:
                self._send_json(200, {"ok": True, "items": _read_library_list()})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/bimgis":
            try:
                self._send_json(200, {"ok": True, **_merged_bimgis_payload()})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/news":
            try:
                self._send_json(200, {"ok": True, "items": _read_news_list()})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/doitac":
            try:
                self._send_json(200, {"ok": True, "items": _read_doitac_list()})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/site" or path.startswith("/site/"):
            rel = urllib.parse.unquote(path[len("/site") :].lstrip("/")) or "index.html"
            target = (ROOT_DIR / rel).resolve()
            if not str(target).startswith(str(ROOT_DIR.resolve())) or not target.exists():
                self.send_error(404)
                return
            if target.is_dir():
                target = target / "index.html"
                if not target.exists():
                    self.send_error(404)
                    return
            ctype, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        self.send_error(404)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/cde/save":
            try:
                payload = self._read_json()
                existing = _read_cde_data()
                img_path = str(payload.get("existingImg") or existing.get("anh") or "assets/images/Model.png").strip()
                if payload.get("anhImage"):
                    ai = payload["anhImage"]
                    img_path = _save_data_url_image(ROOT_DIR / "assets" / "images" / "cde", "cde", ai["name"], ai["dataUrl"])

                updated = {
                    "tieuDe": str(payload.get("tieuDe") or existing.get("tieuDe") or "").strip(),
                    "loginUrl": str(payload.get("loginUrl") or existing.get("loginUrl") or "").strip(),
                    "moTaNgan": str(payload.get("moTaNgan") or "").strip(),
                    "anh": img_path,
                    "gioiThieu": str(payload.get("gioiThieu") or "").strip(),
                    "chiTiet": payload.get("chiTiet") if isinstance(payload.get("chiTiet"), list) else existing.get("chiTiet", []),
                    "loiIch": payload.get("loiIch") if isinstance(payload.get("loiIch"), list) else [],
                    "videos": payload.get("videos") if isinstance(payload.get("videos"), list) else [],
                }
                _write_cde_data(updated)
                msg = "Đã lưu trang Cung cấp CDE! Xem thử tại /site/cung-cap-cde.html"
                if payload.get("pushToGithub"):
                    push_res = _git_push_changes("Cap nhat trang Cung cap CDE")
                    self._send_json(
                        200,
                        {"ok": push_res["ok"], "cde": updated, "message": msg + "\n\n--- GITHUB ---\n" + push_res["log"]},
                    )
                    return
                self._send_json(200, {"ok": True, "cde": updated, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/modules/save":
            try:
                payload = self._read_json()
                ma = str(payload.get("ma") or "").strip()
                img_path = str(payload.get("existingImg") or "").strip()
                if payload.get("anhImage"):
                    ai = payload["anhImage"]
                    img_path = _save_data_url_image(
                        MODULE_IMAGES_ROOT / _slugify_vi(ma), "thumb", ai["name"], ai["dataUrl"]
                    )
                saved = upsert_bsvn_module(
                    ma=ma,
                    ten=payload.get("ten"),
                    gioi_thieu=payload.get("gioiThieu"),
                    youtube=payload.get("youtube"),
                    gia=payload.get("gia"),
                    anh_path=img_path,
                    edit_id=payload.get("editId"),
                    link_tai=payload.get("linkTai"),
                )
                msg = f"Đã lưu sản phẩm '{saved['ma']} - {saved['ten']}'! Xem thử tại /site/cung-cap-bsvn-bim.html"
                if payload.get("pushToGithub"):
                    push_res = _git_push_changes(f"Cap nhat BSVN BIM Tools: {saved['ma']}")
                    self._send_json(
                        200,
                        {"ok": push_res["ok"], "item": saved, "message": msg + "\n\n--- GITHUB ---\n" + push_res["log"]},
                    )
                    return
                self._send_json(200, {"ok": True, "item": saved, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/modules/delete":
            try:
                payload = self._read_json()
                del_id = str(payload.get("id") or "").strip()
                ok = delete_bsvn_module(del_id)
                self._send_json(
                    200 if ok else 404,
                    {"ok": ok, "message": f"Đã xóa '{del_id}'." if ok else "Không tìm thấy sản phẩm."},
                )
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/software/save":
            try:
                payload = self._read_json()
                items = _read_software_list()
                edit_id = str(payload.get("editId") or "").strip()
                tieu_de = str(payload.get("tieuDe") or "").strip()
                if not tieu_de:
                    self._send_json(400, {"ok": False, "message": "Thiếu tên phần mềm."})
                    return

                existing_ids = {str(x.get("id") or "") for x in items}
                if edit_id and edit_id in existing_ids:
                    item_id = edit_id
                else:
                    base_id = _slugify_vi(tieu_de)
                    item_id = base_id
                    n = 2
                    while item_id in existing_ids:
                        item_id = f"{base_id}-{n}"
                        n += 1

                img_folder = IMAGES_ROOT / item_id
                cover_path = str(payload.get("existingCover") or "").strip()
                if payload.get("coverImage"):
                    ci = payload["coverImage"]
                    cover_path = _save_data_url_image(img_folder, "cover", ci["name"], ci["dataUrl"])

                gallery: List[str] = [str(x) for x in (payload.get("existingGallery") or []) if x]
                for idx, gi in enumerate(payload.get("galleryImages") or []):
                    saved_rel = _save_data_url_image(img_folder, f"img-{idx + 1}", gi["name"], gi["dataUrl"])
                    gallery.append(saved_rel)

                nhan = str(payload.get("nhan") or "Tự phát triển").strip()
                existing_item = next((x for x in items if x.get("id") == item_id), None)

                new_item: Dict[str, Any] = {
                    "id": item_id,
                    "tieuDe": tieu_de,
                    "anh": cover_path or "assets/images/BS-Logo.png",
                    "danhMuc": str(payload.get("danhMuc") or "Plugin & Add-in").strip(),
                    "nhan": nhan,
                    "mauNhan": BADGE_COLOR_MAP.get(nhan, "xanh"),
                    "nhaPhatTrien": str(payload.get("nhaPhatTrien") or "BIMTECH").strip(),
                    "moTa": str(payload.get("moTa") or "").strip(),
                    "the": [str(t).strip() for t in (payload.get("the") or []) if str(t).strip()],
                    "noiBat": bool(payload.get("noiBat")),
                }
                if payload.get("phienBan"):
                    new_item["phienBan"] = str(payload["phienBan"]).strip()
                if payload.get("gioiThieu"):
                    new_item["gioiThieu"] = str(payload["gioiThieu"]).strip()
                if payload.get("youtube"):
                    new_item["youtube"] = str(payload["youtube"]).strip()
                if gallery:
                    new_item["hinhAnh"] = gallery
                tinh_nang = [str(x).strip() for x in (payload.get("tinhNang") or []) if str(x).strip()]
                if tinh_nang:
                    new_item["tinhNang"] = tinh_nang

                if existing_item:
                    if existing_item.get("anhLogo"):
                        new_item["anhLogo"] = True
                    if existing_item.get("link"):
                        new_item["link"] = existing_item["link"]
                    if existing_item.get("nut"):
                        new_item["nut"] = existing_item["nut"]
                    idx_pos = items.index(existing_item)
                    items[idx_pos] = new_item
                else:
                    items.insert(0, new_item)

                _write_software_list(items)
                msg = f"Đã lưu '{tieu_de}' vào data/phan-mem.js! Xem thử tại /site/phan-mem/chi-tiet.html?id={item_id}"

                if payload.get("pushToGithub"):
                    push_res = _git_push_changes(f"Cap nhat phan mem: {tieu_de}")
                    self._send_json(
                        200,
                        {
                            "ok": push_res["ok"],
                            "item": new_item,
                            "message": msg + "\n\n--- KẾT QUẢ GITHUB ---\n" + push_res["log"],
                        },
                    )
                    return

                self._send_json(200, {"ok": True, "item": new_item, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/software/delete":
            try:
                payload = self._read_json()
                del_id = str(payload.get("id") or "").strip()
                items = _read_software_list()
                remaining = [x for x in items if str(x.get("id") or "") != del_id]
                _write_software_list(remaining)
                img_dir = IMAGES_ROOT / del_id
                if img_dir.is_dir():
                    shutil.rmtree(img_dir, ignore_errors=True)
                self._send_json(200, {"ok": True, "message": f"Đã xóa phần mềm '{del_id}'."})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/team/save":
            try:
                payload = self._read_json()
                ten = str(payload.get("ten") or "").strip()
                chuc_vu = str(payload.get("chucVu") or "").strip()
                mo_ta = str(payload.get("moTa") or "").strip()
                if not ten or not chuc_vu or not mo_ta:
                    self._send_json(400, {"ok": False, "message": "Thiếu Họ tên, Chức danh hoặc Nội dung giới thiệu."})
                    return

                items = _read_team_list()
                edit_id = str(payload.get("editId") or "").strip()
                item_id = edit_id or _slugify_vi(ten)
                if not edit_id:
                    existing_ids = {str(x.get("id") or "") for x in items}
                    base_id = item_id
                    n = 2
                    while item_id in existing_ids:
                        item_id = f"{base_id}-{n}"
                        n += 1

                img_path = str(payload.get("existingImg") or "").strip()
                if payload.get("anhImage"):
                    ai = payload["anhImage"]
                    img_path = _save_data_url_image(
                        TEAM_IMAGES_ROOT / _slugify_vi(item_id), "avatar", ai["name"], ai["dataUrl"]
                    )

                ky_nang = [s.strip() for s in str(payload.get("kyNang") or "").split(",") if s.strip()]
                new_item: Dict[str, Any] = {
                    "id": item_id,
                    "ten": ten,
                    "chucVu": chuc_vu,
                    "anh": img_path,
                    "kyNang": ky_nang,
                    "moTa": mo_ta,
                    "placeholder": bool(payload.get("placeholder", False)),
                }

                idx_pos = next((i for i, x in enumerate(items) if str(x.get("id") or "") == edit_id), -1) if edit_id else -1
                if idx_pos >= 0:
                    items[idx_pos] = new_item
                else:
                    first_ph = next((i for i, x in enumerate(items) if x.get("placeholder")), -1)
                    if first_ph >= 0:
                        items.insert(first_ph, new_item)
                    else:
                        items.append(new_item)

                _write_team_list(items)
                msg = f"Đã lưu nhân sự '{ten}' vào data/nhan-su.js! Xem thử tại /site/gioi-thieu.html#nhan-su"

                if payload.get("pushToGithub"):
                    push_res = _git_push_changes(f"Cap nhat nhan su: {ten}")
                    self._send_json(
                        200,
                        {
                            "ok": push_res["ok"],
                            "item": new_item,
                            "message": msg + "\n\n--- KẾT QUẢ GITHUB ---\n" + push_res["log"],
                        },
                    )
                    return

                self._send_json(200, {"ok": True, "item": new_item, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/team/delete":
            try:
                payload = self._read_json()
                del_id = str(payload.get("id") or "").strip()
                items = _read_team_list()
                remaining = [x for x in items if str(x.get("id") or "") != del_id]
                _write_team_list(remaining)
                self._send_json(200, {"ok": True, "message": f"Đã xóa nhân sự '{del_id}'."})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/projects/save":
            try:
                payload = self._read_json()
                tieu_de = str(payload.get("tieuDe") or "").strip()
                mo_ta = str(payload.get("moTa") or "").strip()
                if not tieu_de or not mo_ta:
                    self._send_json(400, {"ok": False, "message": "Thiếu Tên dự án hoặc Mô tả ngắn."})
                    return

                items = _read_projects_list()
                edit_id = str(payload.get("editId") or "").strip()
                item_id = edit_id or _slugify_vi(tieu_de)
                if not edit_id:
                    existing_ids = {str(x.get("id") or "") for x in items}
                    base_id = item_id
                    n = 2
                    while item_id in existing_ids:
                        item_id = f"{base_id}-{n}"
                        n += 1

                img_folder = PROJECT_IMAGES_ROOT / _slugify_vi(item_id)
                cover_path = str(payload.get("existingCover") or "assets/images/background.jpg").strip()
                if payload.get("coverImage"):
                    ci = payload["coverImage"]
                    cover_path = _save_data_url_image(img_folder, "cover", ci["name"], ci["dataUrl"])

                gallery = [str(p).strip() for p in (payload.get("existingGallery") or []) if str(p).strip()]
                for idx_img, gi in enumerate(payload.get("galleryImages") or [], start=1):
                    gallery.append(_save_data_url_image(img_folder, f"gallery-{idx_img}", gi["name"], gi["dataUrl"]))

                loc_raw = str(payload.get("diaDiemRaw") or "").strip()
                loc_parts = [s.strip() for s in re.split(r"[·|]", loc_raw) if s.strip()]
                dia_diem = loc_parts[0] if loc_parts else ""
                nam = loc_parts[1] if len(loc_parts) > 1 else ""

                danh_muc = str(payload.get("danhMuc") or "Dự án BIM").strip()
                nhan = str(payload.get("nhan") or "").strip()
                mau_nhan = "do" if danh_muc == "Dự án BIM" else ("vang" if danh_muc == "Dự án tư vấn" else "xanh")
                pham_vi = [str(s).strip() for s in (payload.get("phamVi") or []) if str(s).strip()]

                thong_tin: List[str] = []
                if pham_vi:
                    thong_tin.append(f"Phạm vi: {pham_vi[0]}")
                if dia_diem:
                    thong_tin.append(dia_diem)

                new_item: Dict[str, Any] = {
                    "id": item_id,
                    "tieuDe": tieu_de,
                    "anh": cover_path,
                    "hinhAnh": gallery,
                    "danhMuc": danh_muc,
                    "nhan": nhan,
                    "mauNhan": mau_nhan,
                    "diaDiem": dia_diem,
                    "nam": nam,
                    "chuDauTu": str(payload.get("chuDauTu") or "").strip(),
                    "youtube": str(payload.get("youtube") or "").strip(),
                    "bimgisLink": str(payload.get("bimgisLink") or "").strip(),
                    "moTa": mo_ta,
                    "gioiThieu": str(payload.get("gioiThieu") or "").strip(),
                    "phamVi": pham_vi,
                    "thongTin": thong_tin,
                    "ngay": time.strftime("%Y-%m-%d"),
                    "noiBat": bool(payload.get("noiBat", True)),
                }

                idx_pos = next((i for i, x in enumerate(items) if str(x.get("id") or "") == edit_id), -1) if edit_id else -1
                if idx_pos >= 0:
                    items[idx_pos] = new_item
                else:
                    items.insert(0, new_item)

                _write_projects_list(items)
                msg = f"Đã lưu dự án '{tieu_de}' vào data/du-an.js! Xem thử tại /site/du-an-chi-tiet.html?id={item_id}"

                if payload.get("pushToGithub"):
                    push_res = _git_push_changes(f"Cap nhat du an: {tieu_de}")
                    self._send_json(
                        200,
                        {
                            "ok": push_res["ok"],
                            "item": new_item,
                            "message": msg + "\n\n--- KẾT QUẢ GITHUB ---\n" + push_res["log"],
                        },
                    )
                    return

                self._send_json(200, {"ok": True, "item": new_item, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/projects/delete":
            try:
                payload = self._read_json()
                del_id = str(payload.get("id") or "").strip()
                items = _read_projects_list()
                remaining = [x for x in items if str(x.get("id") or "") != del_id]
                _write_projects_list(remaining)
                img_dir = PROJECT_IMAGES_ROOT / del_id
                if img_dir.is_dir():
                    shutil.rmtree(img_dir, ignore_errors=True)
                self._send_json(200, {"ok": True, "message": f"Đã xóa dự án '{del_id}'."})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/library/save":
            try:
                payload = self._read_json()
                tieu_de = str(payload.get("tieuDe") or "").strip()
                mo_ta = str(payload.get("moTa") or "").strip()
                if not tieu_de or not mo_ta:
                    self._send_json(400, {"ok": False, "message": "Thiếu Tên tài liệu hoặc Mô tả ngắn."})
                    return

                items = _read_library_list()
                edit_id = str(payload.get("editId") or "").strip()
                item_id = edit_id or _slugify_vi(tieu_de)
                if not edit_id:
                    existing_ids = {str(x.get("id") or "") for x in items}
                    base_id = item_id
                    n = 2
                    while item_id in existing_ids:
                        item_id = f"{base_id}-{n}"
                        n += 1

                phan_mem = str(payload.get("phanMem") or "AutoCAD").strip()
                danh_muc = str(payload.get("danhMuc") or "CAD").strip()
                dinh_dang = str(payload.get("dinhDang") or "ZIP").strip()
                link_tai = str(payload.get("linkTai") or "").strip()
                nut_text = str(payload.get("nutText") or "").strip() or (
                    "Xem video miễn phí" if dinh_dang == "Video" else "Tải về miễn phí"
                )
                mau_nhan = "do" if phan_mem == "AutoCAD" else ("vang" if phan_mem == "Civil 3D" else ("xam" if phan_mem in ("Navisworks", "Chung") else "xanh"))
                thong_tin_raw = str(payload.get("thongTinRaw") or "").strip()
                thong_tin = [s.strip() for s in re.split(r"[·|]", thong_tin_raw) if s.strip()]
                thong_tin.append("Tải tự do")

                new_item: Dict[str, Any] = {
                    "id": item_id,
                    "tieuDe": tieu_de,
                    "danhMuc": danh_muc,
                    "dinhDang": dinh_dang,
                    "phi": "Miễn phí",
                    "phanMem": phan_mem,
                    "nhan": "Free · Public",
                    "mauNhan": mau_nhan,
                    "moTa": mo_ta,
                    "the": [phan_mem, dinh_dang, "Miễn phí"],
                    "thongTin": thong_tin,
                    "ngay": time.strftime("%Y-%m-%d"),
                    "nut": [{"text": nut_text if link_tai else "Đang cập nhật link tải", "href": link_tai or "#danh-sach"}],
                }

                idx_pos = next((i for i, x in enumerate(items) if str(x.get("id") or "") == edit_id), -1) if edit_id else -1
                if idx_pos >= 0:
                    items[idx_pos] = new_item
                else:
                    items.insert(0, new_item)

                _write_library_list(items)
                msg = f"Đã lưu tài liệu Free '{tieu_de}' vào data/thu-vien.js! Xem thử tại /site/thu-vien.html"

                if payload.get("pushToGithub"):
                    push_res = _git_push_changes(f"Cap nhat thu vien free: {tieu_de}")
                    self._send_json(
                        200,
                        {
                            "ok": push_res["ok"],
                            "item": new_item,
                            "message": msg + "\n\n--- KẾT QUẢ GITHUB ---\n" + push_res["log"],
                        },
                    )
                    return

                self._send_json(200, {"ok": True, "item": new_item, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/library/delete":
            try:
                payload = self._read_json()
                del_id = str(payload.get("id") or "").strip()
                items = _read_library_list()
                remaining = [x for x in items if str(x.get("id") or "") != del_id]
                _write_library_list(remaining)
                self._send_json(200, {"ok": True, "message": f"Đã xóa tài liệu '{del_id}'."})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/bimgis/save":
            try:
                payload = self._read_json()
                kind = str(payload.get("kind") or "public").strip()
                name = str(payload.get("name") or "").strip()
                mo_ta = str(payload.get("moTa") or "").strip()
                if not name or not mo_ta:
                    self._send_json(400, {"ok": False, "message": "Thiếu Tên dự án hoặc Mô tả."})
                    return

                data = _read_bimgis_data()
                edit_id = str(payload.get("editId") or "").strip()
                proj_id = str(payload.get("projectId") or "").strip()
                item_id = edit_id or proj_id or _slugify_vi(name)
                img_path = str(payload.get("existingImg") or "assets/images/hero-bim-tech.jpg").strip()
                if payload.get("anhImage"):
                    ai = payload["anhImage"]
                    img_path = _save_data_url_image(
                        BIMGIS_IMAGES_ROOT / _slugify_vi(item_id), "cover", ai["name"], ai["dataUrl"]
                    )

                if kind == "key":
                    arr = list(data.get("bimGisTrongDiem") or [])
                    item_obj = {
                        "id": item_id,
                        "tieuDe": name,
                        "anh": img_path,
                        "khuVuc": str(payload.get("meta2") or "Dự án trọng điểm").strip(),
                        "nhan": "Trọng điểm",
                        "moTa": mo_ta,
                        "duAnId": proj_id or "vinh-hy",
                        "thongTin": ["IFC / GLB 3D", "Hệ tọa độ VN-2000"],
                    }
                    idx_pos = next((i for i, x in enumerate(arr) if (x.get("id") or f"trong-diem-{i + 1}") == edit_id), -1) if edit_id else -1
                    if idx_pos >= 0:
                        existing_info = arr[idx_pos].get("thongTin")
                        if isinstance(existing_info, list) and existing_info:
                            item_obj["thongTin"] = existing_info
                        arr[idx_pos] = item_obj
                    else:
                        arr.insert(0, item_obj)
                    data["bimGisTrongDiem"] = arr
                else:
                    arr = list(data.get("bimGisFallback") or [])
                    pid = proj_id or item_id
                    item_obj = {
                        "id": pid,
                        "name": name,
                        "anh": img_path,
                        "model_count": int(payload.get("modelCount") or 1),
                        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                        "moTa": mo_ta,
                        "heToaDo": str(payload.get("meta2") or "WGS84 / VN-2000").strip(),
                        "linkUrl": str(payload.get("linkUrl") or "").strip(),
                    }
                    idx_pos = next((i for i, x in enumerate(arr) if str(x.get("id") or "") == (edit_id or pid)), -1)
                    if idx_pos >= 0:
                        if arr[idx_pos].get("created_at"):
                            item_obj["created_at"] = arr[idx_pos]["created_at"]
                        arr[idx_pos] = item_obj
                    else:
                        arr.insert(0, item_obj)
                    data["bimGisFallback"] = arr

                _write_bimgis_data(data)
                msg = f"Đã lưu dự án BIM-GIS '{name}'! Xem thử tại /site/bim-gis-3d.html"
                if payload.get("pushToGithub"):
                    push_res = _git_push_changes(f"Cap nhat du an BIM-GIS: {name}")
                    self._send_json(
                        200,
                        {"ok": push_res["ok"], "message": msg + "\n\n--- KẾT QUẢ GITHUB ---\n" + push_res["log"]},
                    )
                    return
                self._send_json(200, {"ok": True, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/bimgis/delete":
            try:
                payload = self._read_json()
                kind = str(payload.get("kind") or "public").strip()
                del_id = str(payload.get("id") or "").strip()
                data = _read_bimgis_data()
                if kind == "key":
                    arr = list(data.get("bimGisTrongDiem") or [])
                    data["bimGisTrongDiem"] = [
                        x for i, x in enumerate(arr) if (x.get("id") or f"trong-diem-{i + 1}") != del_id
                    ]
                else:
                    arr = list(data.get("bimGisFallback") or [])
                    data["bimGisFallback"] = [x for x in arr if str(x.get("id") or "") != del_id]
                _write_bimgis_data(data)
                self._send_json(200, {"ok": True, "message": f"Đã xóa '{del_id}' khỏi danh sách hiển thị."})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/news/save":
            try:
                payload = self._read_json()
                tieu_de = str(payload.get("tieuDe") or "").strip()
                mo_ta = str(payload.get("moTa") or "").strip()
                if not tieu_de or not mo_ta:
                    self._send_json(400, {"ok": False, "message": "Thiếu Tiêu đề bài viết hoặc Mô tả ngắn."})
                    return

                items = _read_news_list()
                edit_id = str(payload.get("editId") or "").strip()
                item_id = edit_id or _slugify_vi(tieu_de)
                if not edit_id:
                    existing_ids = {str(x.get("id") or "") for x in items}
                    base_id = item_id
                    n = 2
                    while item_id in existing_ids:
                        item_id = f"{base_id}-{n}"
                        n += 1

                img_folder = NEWS_IMAGES_ROOT / _slugify_vi(item_id)
                cover_path = str(payload.get("existingCover") or "assets/images/background1.png").strip()
                if payload.get("coverImage"):
                    ci = payload["coverImage"]
                    cover_path = _save_data_url_image(img_folder, "cover", ci["name"], ci["dataUrl"])

                gallery = [str(p).strip() for p in (payload.get("existingGallery") or []) if str(p).strip()]
                for idx_img, gi in enumerate(payload.get("galleryImages") or [], start=1):
                    gallery.append(_save_data_url_image(img_folder, f"gallery-{idx_img}", gi["name"], gi["dataUrl"]))

                new_item: Dict[str, Any] = {
                    "id": item_id,
                    "tieuDe": tieu_de,
                    "anh": cover_path,
                    "hinhAnh": gallery,
                    "danhMuc": str(payload.get("danhMuc") or "Tin doanh nghiệp").strip(),
                    "moTa": mo_ta,
                    "noiDung": str(payload.get("noiDung") or "").strip(),
                    "youtube": str(payload.get("youtube") or "").strip(),
                    "link": str(payload.get("link") or "").strip(),
                    "ngay": time.strftime("%Y-%m-%d"),
                }

                idx_pos = next((i for i, x in enumerate(items) if str(x.get("id") or "") == edit_id), -1) if edit_id else -1
                if idx_pos >= 0:
                    items[idx_pos] = new_item
                else:
                    items.insert(0, new_item)

                _write_news_list(items)
                msg = f"Đã lưu bài viết '{tieu_de}' vào data/tin-tuc.js! Xem thử tại /site/tin-tuc-chi-tiet.html?id={item_id}"

                if payload.get("pushToGithub"):
                    push_res = _git_push_changes(f"Cap nhat tin tuc: {tieu_de}")
                    self._send_json(
                        200,
                        {
                            "ok": push_res["ok"],
                            "item": new_item,
                            "message": msg + "\n\n--- KẾT QUẢ GITHUB ---\n" + push_res["log"],
                        },
                    )
                    return

                self._send_json(200, {"ok": True, "item": new_item, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/news/delete":
            try:
                payload = self._read_json()
                del_id = str(payload.get("id") or "").strip()
                items = _read_news_list()
                remaining = [x for x in items if str(x.get("id") or "") != del_id]
                _write_news_list(remaining)
                img_dir = NEWS_IMAGES_ROOT / del_id
                if img_dir.is_dir():
                    shutil.rmtree(img_dir, ignore_errors=True)
                self._send_json(200, {"ok": True, "message": f"Đã xóa bài viết '{del_id}'."})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/doitac/save":
            try:
                payload = self._read_json()
                tieu_de = str(payload.get("tieuDe") or "").strip()
                danh_muc = str(payload.get("danhMuc") or "").strip()
                link = str(payload.get("link") or "").strip()
                if not tieu_de or not danh_muc:
                    self._send_json(400, {"ok": False, "message": "Thiếu Tên đơn vị hoặc Danh mục."})
                    return

                items = _read_doitac_list()
                edit_key = str(payload.get("editId") or "").strip()  # tieuDe gốc khi sửa

                img_path = str(payload.get("existingImg") or "").strip()
                if payload.get("anhImage"):
                    ai = payload["anhImage"]
                    img_path = _save_data_url_image(
                        DOITAC_IMAGES_ROOT, _slugify_vi(tieu_de), ai["name"], ai["dataUrl"]
                    )
                if not img_path:
                    self._send_json(400, {"ok": False, "message": "Cần có logo (tải ảnh lên hoặc giữ ảnh cũ khi sửa)."})
                    return

                new_item: Dict[str, Any] = {"tieuDe": tieu_de, "anh": img_path, "danhMuc": danh_muc}
                if link:
                    new_item["link"] = link

                idx_pos = next((i for i, x in enumerate(items) if str(x.get("tieuDe") or "") == edit_key), -1) if edit_key else -1
                if idx_pos >= 0:
                    items[idx_pos] = new_item
                else:
                    items.append(new_item)

                _write_doitac_list(items)
                msg = f"Đã lưu đối tác '{tieu_de}' vào data/doi-tac.js! Xem thử tại /site/doi-tac.html"

                if payload.get("pushToGithub"):
                    push_res = _git_push_changes(f"Cap nhat doi tac: {tieu_de}")
                    self._send_json(
                        200,
                        {
                            "ok": push_res["ok"],
                            "item": new_item,
                            "message": msg + "\n\n--- KẾT QUẢ GITHUB ---\n" + push_res["log"],
                        },
                    )
                    return

                self._send_json(200, {"ok": True, "item": new_item, "message": msg})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": f"Lỗi: {exc}"})
            return

        if path == "/api/doitac/delete":
            try:
                payload = self._read_json()
                del_key = str(payload.get("id") or "").strip()  # tieuDe
                items = _read_doitac_list()
                remaining = [x for x in items if str(x.get("tieuDe") or "") != del_key]
                _write_doitac_list(remaining)
                self._send_json(200, {"ok": True, "message": f"Đã xóa đối tác '{del_key}'."})
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if path == "/api/git-push":
            res = _git_push_changes("Cap nhat website BIMTechVN")
            self._send_json(200 if res["ok"] else 500, res)
            return

        self.send_error(404)


class ReusableServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def _run_module_cli(args: argparse.Namespace) -> int:
    if not args.ma:
        print("[LOI] Can truyen --ma (vi du: --ma BSVN-GT)")
        return 1

    if args.delete:
        deleted = delete_bsvn_module(args.ma)
        print(f"Da xoa '{args.ma}'." if deleted else f"Khong tim thay '{args.ma}'.")
        if not deleted:
            return 1
    else:
        img_rel = None
        if args.anh:
            img_rel = _copy_local_image(
                MODULE_IMAGES_ROOT / _slugify_vi(args.ma), "thumb", Path(args.anh)
            )
        entry = upsert_bsvn_module(
            ma=args.ma,
            ten=args.ten,
            gioi_thieu=args.gioi_thieu,
            youtube=args.youtube,
            gia=args.gia,
            anh_path=img_rel,
            link_tai=args.link_tai,
        )
        print(f"Da luu san pham: {entry['ma']} | {entry['ten']} | Gia: {entry['gia']}")

    if args.push:
        res = _git_push_changes(f"Cap nhat BSVN BIM Tools: {args.ma}", stream_cli=True)
        if res.get("log"):
            print(res["log"])
        return 0 if res.get("ok") else 1
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--push", action="store_true", help="Day toan bo website len GitHub")
    parser.add_argument("--module", action="store_true", help="Them/sua san pham BSVN BIM Tools qua dong lenh")
    parser.add_argument("--ma", help="Ma san pham (vi du: BSVN-GT)")
    parser.add_argument("--ten", help="Ten san pham")
    parser.add_argument("--gioi-thieu", dest="gioi_thieu", help="Noi dung gioi thieu")
    parser.add_argument("--youtube", help="Link video YouTube")
    parser.add_argument("--link-tai", dest="link_tai", help="Link tai ung dung / bo cai")
    parser.add_argument("--gia", help="Gia ban (vi du: 2.500.000d/nam hoac Lien he)")
    parser.add_argument("--anh", help="Duong dan file anh tren may (tuy chon)")
    parser.add_argument("--delete", action="store_true", help="Xoa san pham theo --ma")
    args = parser.parse_args()

    if args.module:
        sys.exit(_run_module_cli(args))

    if args.push:
        res = _git_push_changes("Cap nhat website BIMTechVN", stream_cli=True)
        if res.get("log"):
            print(res["log"])
        sys.exit(0 if res.get("ok") else 1)

    server = ReusableServer(("127.0.0.1", PORT), ManagerHandler)
    print(f"Quan ly Tab Phan Mem dang chay tai http://127.0.0.1:{PORT}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
