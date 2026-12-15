import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_for_server(base_url: str, proc: subprocess.Popen, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            stderr = proc.stderr.read() if proc.stderr else ""
            raise RuntimeError(f"서버가 비정상 종료되었습니다: {stderr}")
        try:
            res = httpx.get(f"{base_url}/health", timeout=1.0)
            if res.status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.1)
    raise TimeoutError("서버 시작 대기 시간이 초과되었습니다")


def _ensure_frontend_dist() -> None:
    dist_path = Path(os.environ.get("FRONTEND_DIST", str(PROJECT_ROOT / "frontend" / "dist")))
    if (dist_path / "index.html").is_file():
        return
    frontend_dir = PROJECT_ROOT / "frontend"
    npm = shutil.which("npm")
    if npm and (frontend_dir / "node_modules").is_dir():
        subprocess.run([npm, "run", "build"], cwd=str(frontend_dir), check=True)


def test_AC_002_04_empty_events_message_displayed(db_path):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        frontend_dir = PROJECT_ROOT / "frontend"
        npx = shutil.which("npx")
        assert npx is not None, "playwright 또는 npx(vitest)가 필요합니다"
        res = subprocess.run(
            [npx, "vitest", "run", "src/__tests__/EventListPage.test.jsx", "-t", "AC-002-04"],
            cwd=str(frontend_dir),
            capture_output=True,
            text=True,
        )
        assert res.returncode == 0, res.stdout + res.stderr
        return

    _ensure_frontend_dist()
    port = _find_free_port()
    base_url = f"http://127.0.0.1:{port}"
    env = os.environ.copy()
    env["DB_PATH"] = db_path
    existing_pythonpath = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = (
        f"{PROJECT_ROOT}{os.pathsep}{existing_pythonpath}"
        if existing_pythonpath
        else str(PROJECT_ROOT)
    )

    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=str(PROJECT_ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        _wait_for_server(base_url, proc)
        events_res = httpx.get(f"{base_url}/api/events", timeout=2.0)
        assert events_res.status_code == 200
        assert events_res.json() == {"events": []}

        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(base_url, wait_until="domcontentloaded")
                empty_message = page.get_by_text("예정된 행사가 없습니다")
                empty_message.wait_for(state="visible", timeout=10000)
                assert empty_message.is_visible()
                assert page.locator(".event-card").count() == 0
            finally:
                browser.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
