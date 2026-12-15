import importlib.util
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path

import httpx
import uvicorn


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _ensure_frontend_dist(dist_path: Path) -> None:
    if (dist_path / "index.html").is_file():
        return
    frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
    npm = shutil.which("npm")
    if npm and frontend_dir.is_dir():
        if not (frontend_dir / "node_modules").is_dir():
            subprocess.run([npm, "install"], cwd=str(frontend_dir), check=True)
        subprocess.run([npm, "run", "build"], cwd=str(frontend_dir), check=True)


def test_AC_002_04_empty_events_shows_empty_message(db_path):
    if importlib.util.find_spec("playwright") is not None:
        from playwright.sync_api import sync_playwright
        from app.main import app, dist_dir

        _ensure_frontend_dist(dist_dir())
        assert (dist_dir() / "index.html").is_file()

        port = _find_free_port()
        config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
        server = uvicorn.Server(config)
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()

        base_url = f"http://127.0.0.1:{port}"
        try:
            deadline = time.monotonic() + 10.0
            while time.monotonic() < deadline:
                if not thread.is_alive():
                    raise RuntimeError("테스트 서버가 시작되지 않았습니다")
                try:
                    resp = httpx.get(f"{base_url}/health", timeout=0.5)
                    if resp.status_code == 200:
                        break
                except httpx.HTTPError:
                    time.sleep(0.1)
            else:
                raise TimeoutError("테스트 서버 준비 시간이 초과되었습니다")

            with sync_playwright() as p:
                browser = p.chromium.launch()
                try:
                    page = browser.new_page()
                    page.goto(f"{base_url}/", wait_until="domcontentloaded")
                    empty_message = page.get_by_text("예정된 행사가 없습니다")
                    empty_message.wait_for(state="visible", timeout=10000)
                    assert empty_message.is_visible()
                    assert page.locator(".event-card").count() == 0
                finally:
                    browser.close()
        finally:
            server.should_exit = True
            thread.join(timeout=5)
    else:
        frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
        npx = shutil.which("npx")
        assert npx is not None, "Playwright 또는 Node/npx가 필요합니다"
        result = subprocess.run(
            [npx, "vitest", "run", "src/__tests__/EventListPage.test.jsx", "-t", "AC-002-04"],
            cwd=str(frontend_dir),
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"
