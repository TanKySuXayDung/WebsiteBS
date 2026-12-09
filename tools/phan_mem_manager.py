"""Local admin + CLI tool for BSVN-WEBSITE:
- Manage general software list (data/phan-mem.js)
- Manage BSVN BIM Tools suite modules: BSVN-GT, SN, TN, ATGT, HG, THEP (data/bsvn-modules.js)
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
IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "phan-mem"
MODULE_IMAGES_ROOT = ROOT_DIR / "assets" / "images" / "bsvn-modules"
PORT = 8090

HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: PHẦN MỀM  (hiển thị ở trang phan-mem.html và trang chủ)
   ---------------------------------------------------------------------
   Thêm tự động bằng Them-Phan-Mem.bat hoặc sửa trực tiếp tại đây.
   ===================================================================== */

"""

MODULES_HEADER_COMMENT = """/* =====================================================================
   DỮ LIỆU: BỘ SẢN PHẨM CON TRONG BSVN BIM TOOLS
   (BSVN-GT, BSVN-SN, BSVN-TN, BSVN-ATGT, BSVN-HG, BSVN-THEP...)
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
      <p>Thêm hoặc sửa nhanh BSVN-GT, SN, TN, ATGT, HG, THEP (Giới thiệu · Link Video · Giá cả) và đẩy tự động lên GitHub</p>
    </div>
    <div class="head-actions">
      <a class="btn btn-ghost" href="/site/phan-mem.html" target="_blank">Xem thử Tab Phần mềm</a>
      <button class="btn btn-success" type="button" onclick="pushOnly()">Đẩy toàn bộ Web lên GitHub</button>
    </div>
  </header>

  <div class="mode-bar">
    <div class="mode-tabs">
      <button type="button" class="mode-tab active" id="tab-btn-modules" onclick="switchMode('modules')">
        Bộ sản phẩm BSVN BIM Tools (GT · SN · TN · ATGT · HG · THEP)
      </button>
      <button type="button" class="mode-tab" id="tab-btn-software" onclick="switchMode('software')">
        Danh sách Phần mềm chung
      </button>
      <button type="button" class="mode-tab" id="tab-btn-cde" onclick="switchMode('cde')">
        Cung cấp CDE (Giới thiệu &amp; Video)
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
            Giá cả *
            <input type="text" id="mod-gia" value="Liên hệ" placeholder="VD: 2.500.000đ / năm hoặc Liên hệ" />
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
        <a class="btn btn-ghost btn-mini" href="/site/phan-mem/chi-tiet.html?id=bsvn-bim-tools" target="_blank">Xem trang BSVN BIM Tools</a>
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

    function switchMode(mode) {
      document.getElementById("pane-modules").classList.toggle("hidden", mode !== "modules");
      document.getElementById("pane-software").classList.toggle("hidden", mode !== "software");
      document.getElementById("pane-cde").classList.toggle("hidden", mode !== "cde");
      document.getElementById("tab-btn-modules").classList.toggle("active", mode === "modules");
      document.getElementById("tab-btn-software").classList.toggle("active", mode === "software");
      document.getElementById("tab-btn-cde").classList.toggle("active", mode === "cde");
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
        const thumb = m.anh ? `/site/${m.anh}` : "/site/assets/images/TKXTools.png";
        return `
          <div class="sw-row">
            <img src="${thumb}" alt="" />
            <div class="sw-row-info">
              <strong><span class="mod-pill">${m.ma}</span>${m.ten}</strong>
              <span>Giá: ${m.gia || "Liên hệ"} ${m.youtube ? "· Có video YouTube" : "· Chưa có video"}</span>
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
          : "status-box";
      showStatus(activeMode, "Đang đồng bộ và đẩy toàn bộ Website lên GitHub...", true);
      const res = await fetch("/api/git-push", { method: "POST" });
      const data = await res.json();
      showStatus(activeMode, data.log || data.message || "", Boolean(data.ok));
    }

    loadModules();
    loadList();
    loadCde();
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
                )
                msg = f"Đã lưu sản phẩm '{saved['ma']} - {saved['ten']}'! Xem thử tại /site/phan-mem.html#bsvn-bim-tools"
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
