"""浏览器控制器"""
import time
from pathlib import Path
from typing import Dict
from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PlaywrightTimeout


class BrowserController:
    """控制Playwright浏览器进行自动化测试"""

    def __init__(self, platform_config: Dict):
        """
        初始化浏览器控制器

        Args:
            platform_config: 平台配置信息
        """
        self.config = platform_config
        self.playwright = None
        self.browser = None
        self.page = None

    def launch(self, headless: bool = False) -> None:
        """启动浏览器"""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=headless,
            args=['--start-maximized']
        )
        context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080}
        )
        self.page = context.new_page()

    def navigate(self) -> None:
        """导航到平台页面"""
        if not self.page:
            raise RuntimeError("浏览器未启动，请先调用launch()")
        self.page.goto(self.config['url'], wait_until='networkidle')

    def wait_for_login(self, timeout: int = 300) -> bool:
        """等待用户手动登录"""
        time.sleep(2)
        return True

    def enable_web_search(self) -> bool:
        """启用联网搜索功能"""
        if not self.page:
            return False

        try:
            selector = self.config['selectors']['web_search_toggle']
            toggle = self.page.locator(selector).first
            if toggle.is_visible(timeout=5000):
                if not toggle.is_checked():
                    toggle.click()
                return True
        except Exception as e:
            print(f"启用联网搜索失败: {e}")
            return False

        return False

    def send_question(self, question: str) -> bool:
        """发送询问"""
        if not self.page:
            return False

        try:
            input_selector = self.config['selectors']['input']
            input_box = self.page.locator(input_selector).first
            input_box.fill(question)
            time.sleep(0.5)

            send_selector = self.config['selectors']['send_button']
            send_button = self.page.locator(send_selector).first
            send_button.click()

            return True
        except Exception as e:
            print(f"发送询问失败: {e}")
            return False

    def wait_for_response(self, timeout: int = 60) -> bool:
        """等待AI回答完成"""
        if not self.page:
            return False

        try:
            loading_selector = self.config['selectors']['loading_indicator']
            self.page.wait_for_selector(
                loading_selector,
                state='hidden',
                timeout=timeout * 1000
            )
            time.sleep(2)
            return True
        except PlaywrightTimeout:
            print(f"等待回答超时（{timeout}秒）")
            return False
        except Exception:
            time.sleep(10)
            return True

    def get_response_text(self) -> str:
        """获取AI回答文本"""
        if not self.page:
            return ""

        try:
            response_selector = self.config['selectors']['response_container']
            responses = self.page.locator(response_selector).all()
            if responses:
                return responses[-1].inner_text()
        except Exception as e:
            print(f"获取回答文本失败: {e}")

        return ""

    def take_screenshot(self, save_path: Path) -> bool:
        """截图"""
        if not self.page:
            return False

        try:
            save_path.parent.mkdir(parents=True, exist_ok=True)
            self.page.screenshot(path=str(save_path), full_page=True)
            return True
        except Exception as e:
            print(f"截图失败: {e}")
            return False

    def close(self) -> None:
        """关闭浏览器"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
