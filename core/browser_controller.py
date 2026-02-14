"""浏览器控制器 - 在独立线程中运行Playwright以兼容Streamlit"""
import asyncio
import threading
import time
from pathlib import Path
from typing import Dict, Optional


class BrowserController:
    """控制Playwright浏览器进行自动化测试

    使用独立线程+asyncio事件循环运行Playwright，
    避免与Streamlit的事件循环冲突。
    """

    def __init__(self, platform_config: Dict):
        self.config = platform_config
        self._playwright = None
        self._browser = None
        self._page = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._thread: Optional[threading.Thread] = None

    def _run_loop(self):
        """在独立线程中运行asyncio事件循环"""
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._loop.run_forever()

    def _run_async(self, coro):
        """在Playwright线程的事件循环中执行异步操作"""
        future = asyncio.run_coroutine_threadsafe(coro, self._loop)
        return future.result(timeout=120)

    def launch(self, headless: bool = False) -> None:
        """启动浏览器（在独立线程中）"""
        # 启动独立的事件循环线程
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

        # 等待事件循环就绪
        while self._loop is None or not self._loop.is_running():
            time.sleep(0.05)

        # 在独立线程中启动Playwright
        async def _launch():
            from playwright.async_api import async_playwright
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=headless,
                args=['--start-maximized']
            )
            context = await self._browser.new_context(
                viewport={'width': 1920, 'height': 1080}
            )
            self._page = await context.new_page()

        self._run_async(_launch())

    def navigate(self) -> None:
        """导航到平台页面"""
        if not self._page:
            raise RuntimeError("浏览器未启动，请先调用launch()")

        async def _nav():
            await self._page.goto(self.config['url'], wait_until='networkidle')

        self._run_async(_nav())

    def enable_web_search(self) -> bool:
        """启用联网搜索功能"""
        if not self._page:
            return False

        async def _enable():
            try:
                selector = self.config['selectors']['web_search_toggle']
                toggle = self._page.locator(selector).first
                if await toggle.is_visible(timeout=5000):
                    if not await toggle.is_checked():
                        await toggle.click()
                    return True
            except Exception as e:
                print(f"启用联网搜索失败: {e}")
                return False
            return False

        return self._run_async(_enable())

    def send_question(self, question: str) -> bool:
        """发送询问"""
        if not self._page:
            return False

        async def _send():
            try:
                input_selector = self.config['selectors']['input']
                input_box = self._page.locator(input_selector).first
                await input_box.fill(question)
                await asyncio.sleep(0.5)

                send_selector = self.config['selectors']['send_button']
                send_button = self._page.locator(send_selector).first
                await send_button.click()
                return True
            except Exception as e:
                print(f"发送询问失败: {e}")
                return False

        return self._run_async(_send())

    def wait_for_response(self, timeout: int = 60) -> bool:
        """等待AI回答完成"""
        if not self._page:
            return False

        async def _wait():
            try:
                loading_selector = self.config['selectors']['loading_indicator']
                await self._page.wait_for_selector(
                    loading_selector,
                    state='hidden',
                    timeout=timeout * 1000
                )
                await asyncio.sleep(2)
                return True
            except Exception:
                await asyncio.sleep(10)
                return True

        return self._run_async(_wait())

    def get_response_text(self) -> str:
        """获取AI回答文本"""
        if not self._page:
            return ""

        async def _get():
            try:
                response_selector = self.config['selectors']['response_container']
                responses = await self._page.locator(response_selector).all()
                if responses:
                    return await responses[-1].inner_text()
            except Exception as e:
                print(f"获取回答文本失败: {e}")
            return ""

        return self._run_async(_get())

    def take_screenshot(self, save_path: Path) -> bool:
        """截图"""
        if not self._page:
            return False

        async def _screenshot():
            try:
                save_path.parent.mkdir(parents=True, exist_ok=True)
                await self._page.screenshot(path=str(save_path), full_page=True)
                return True
            except Exception as e:
                print(f"截图失败: {e}")
                return False

        return self._run_async(_screenshot())

    def close(self) -> None:
        """关闭浏览器"""
        if not self._loop or not self._loop.is_running():
            return

        async def _close():
            if self._browser:
                await self._browser.close()
            if self._playwright:
                await self._playwright.stop()

        try:
            self._run_async(_close())
        except Exception:
            pass

        # 停止事件循环
        self._loop.call_soon_threadsafe(self._loop.stop)
