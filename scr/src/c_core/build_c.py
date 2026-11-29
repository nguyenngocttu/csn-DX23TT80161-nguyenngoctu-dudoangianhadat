"""
Script tự động biên dịch lõi thuật toán C (gd_core.c) thành thư viện động:
- Windows: gd_core.dll (hỗ trợ MSVC vcvars64, Visual Studio ScopeCppSDK, gcc, clang, zig cc)
- Linux/macOS: libgd_core.so / libgd_core.dylib (gcc/clang)
"""

import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from typing import Optional


def find_vcvars64() -> Optional[Path]:
    """Tìm script vcvars64.bat hợp lệ (có kèm vcvarsall.bat) của Visual Studio trên Windows."""
    vs_roots = [
        Path(r"C:\Program Files\Microsoft Visual Studio"),
        Path(r"C:\Program Files (x86)\Microsoft Visual Studio"),
    ]
    for root in vs_roots:
        if not root.exists():
            continue
        for vcvars in sorted(root.glob("*/*/VC/Auxiliary/Build/vcvars64.bat"), reverse=True):
            if (vcvars.parent / "vcvarsall.bat").exists():
                return vcvars
    return None


def find_scope_cpp_sdk() -> Optional[Path]:
    """Tìm bộ ScopeCppSDK tự đóng gói (có sẵn cl.exe x64, VC/include, VC/lib, SDK/include, SDK/lib)."""
    vs_roots = [
        Path(r"C:\Program Files\Microsoft Visual Studio"),
        Path(r"C:\Program Files (x86)\Microsoft Visual Studio"),
    ]
    for root in vs_roots:
        if not root.exists():
            continue
        for sdk_vc in sorted(root.glob("*/*/SDK/ScopeCppSDK/vc*"), reverse=True):
            cl_exe = sdk_vc / "VC" / "bin" / "cl.exe"
            if cl_exe.exists() and (sdk_vc / "VC" / "include").exists() and (sdk_vc / "SDK" / "lib").exists():
                return sdk_vc
    return None


def _cleanup_msvc_artifacts(core_dir: Path) -> None:
    for ext in (".obj", ".exp", ".lib"):
        tmp = core_dir / f"gd_core{ext}"
        if tmp.exists():
            tmp.unlink()


def build_c_library() -> Path:
    core_dir = Path(__file__).resolve().parent
    src_file = core_dir / "gd_core.c"
    system = platform.system()

    if system == "Windows":
        out_file = core_dir / "gd_core.dll"

        # Cách 1: MSVC tiêu chuẩn qua vcvars64.bat
        vcvars = find_vcvars64()
        if vcvars is not None:
            cmd = (
                f'call "{vcvars}" >nul && '
                f'cl /nologo /O2 /LD "{src_file}" /Fe:"{out_file}" /Fo:"{core_dir / "gd_core.obj"}"'
            )
            print(f"[Build C] Đang biên dịch bằng MSVC ({vcvars})...")
            res = subprocess.run(cmd, shell=True, cwd=str(core_dir), capture_output=True, text=True)
            if res.returncode == 0 and out_file.exists():
                _cleanup_msvc_artifacts(core_dir)
                print(f"[Build C] Thành công: {out_file}")
                return out_file
            print(f"[Build C] MSVC (vcvars64) thất bại:\n{res.stdout}\n{res.stderr}")

        # Cách 2: Visual Studio ScopeCppSDK (x64 tự đóng gói đầy đủ UCRT + VC)
        scope_sdk = find_scope_cpp_sdk()
        if scope_sdk is not None:
            cl_exe = scope_sdk / "VC" / "bin" / "cl.exe"
            env = os.environ.copy()
            env["PATH"] = f"{scope_sdk / 'VC' / 'bin'};{env.get('PATH', '')}"
            env["INCLUDE"] = ";".join(
                [
                    str(scope_sdk / "VC" / "include"),
                    str(scope_sdk / "SDK" / "include" / "ucrt"),
                    str(scope_sdk / "SDK" / "include" / "um"),
                    str(scope_sdk / "SDK" / "include" / "shared"),
                ]
            )
            env["LIB"] = ";".join(
                [
                    str(scope_sdk / "VC" / "lib"),
                    str(scope_sdk / "SDK" / "lib"),
                ]
            )
            cmd_list = [
                str(cl_exe),
                "/nologo",
                "/O2",
                "/MT",
                "/LD",
                str(src_file),
                f"/Fe:{out_file}",
                f"/Fo:{core_dir / 'gd_core.obj'}",
            ]
            print(f"[Build C] Đang biên dịch bằng MSVC ScopeCppSDK ({cl_exe})...")
            res = subprocess.run(cmd_list, cwd=str(core_dir), env=env, capture_output=True, text=True)
            if res.returncode == 0 and out_file.exists():
                _cleanup_msvc_artifacts(core_dir)
                print(f"[Build C] Thành công: {out_file}")
                return out_file
            print(f"[Build C] ScopeCppSDK thất bại:\n{res.stdout}\n{res.stderr}")

        # Cách 3: gcc / clang / zig cc
        for compiler in ("gcc", "clang"):
            if shutil.which(compiler):
                cmd_list = [compiler, "-O3", "-shared", str(src_file), "-o", str(out_file)]
                print(f"[Build C] Đang biên dịch bằng {compiler}...")
                res = subprocess.run(cmd_list, cwd=str(core_dir), capture_output=True, text=True)
                if res.returncode == 0 and out_file.exists():
                    print(f"[Build C] Thành công: {out_file}")
                    return out_file
                print(f"[Build C] {compiler} thất bại:\n{res.stderr}")

        if shutil.which("zig"):
            cmd_list = ["zig", "cc", "-O3", "-shared", str(src_file), "-o", str(out_file)]
            print("[Build C] Đang biên dịch bằng zig cc...")
            res = subprocess.run(cmd_list, cwd=str(core_dir), capture_output=True, text=True)
            if res.returncode == 0 and out_file.exists():
                print(f"[Build C] Thành công: {out_file}")
                return out_file

        raise RuntimeError(
            "Không tìm thấy trình biên dịch C (MSVC, gcc, clang hoặc zig) trên Windows."
        )
    else:
        ext = ".dylib" if system == "Darwin" else ".so"
        out_file = core_dir / f"libgd_core{ext}"
        compiler = shutil.which("gcc") or shutil.which("clang")
        if not compiler:
            raise RuntimeError("Không tìm thấy gcc hoặc clang.")
        cmd_list = [compiler, "-O3", "-shared", "-fPIC", str(src_file), "-o", str(out_file), "-lm"]
        res = subprocess.run(cmd_list, cwd=str(core_dir), capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Biên dịch thất bại:\n{res.stderr}")
        print(f"[Build C] Thành công: {out_file}")
        return out_file


if __name__ == "__main__":
    try:
        build_c_library()
    except Exception as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        sys.exit(1)
