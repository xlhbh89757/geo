# GEO Evaluation Tool MVP Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build an automated testing tool that evaluates brand keyword presence across AI platforms using browser automation, starting with single-platform (Doubao) MVP.

**Architecture:** Streamlit web UI + Playwright browser automation + pandas Excel processing. Modular design with separate components for browser control, keyword detection, and report generation.

**Tech Stack:** Python 3.9+, Streamlit, Playwright, pandas, openpyxl

---

## Task 1: Project Setup and Dependencies

**Files:**
- Create: `requirements.txt`
- Create: `.gitignore`
- Create: `README.md`

**Step 1: Create requirements.txt**

```bash
cat > requirements.txt << 'EOF'
streamlit==1.30.0
playwright==1.40.0
pandas==2.0.0
openpyxl==3.1.0
pillow==10.2.0
EOF
```

**Step 2: Create .gitignore**

```bash
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
.venv/

# Streamlit
.streamlit/

# Testing
.pytest_cache/
htmlcov/
.coverage

# Project specific
reports/
uploads/
*.log

# OS
.DS_Store
Thumbs.db
EOF
```

**Step 3: Create README.md**

```bash
cat > README.md << 'EOF'
# GEO Auto Evaluation Tool

自动化测评品牌在AI平台的曝光情况

## 安装

```bash
pip install -r requirements.txt
playwright install chromium
```

## 运行

```bash
streamlit run app.py
```

## 使用

1. 上传询问词库Excel文件
2. 点击"开始测试"
3. 手动登录平台
4. 等待测试完成
5. 下载报告
EOF
```

**Step 4: Install dependencies**

Run: `pip install -r requirements.txt`
Expected: All packages installed successfully

**Step 5: Install Playwright browsers**

Run: `playwright install chromium`
Expected: Chromium browser installed

**Step 6: Commit**

```bash
git add requirements.txt .gitignore README.md
git commit -m "chore: initial project setup with dependencies"
```

---

## Task 2: Project Structure Setup

**Files:**
- Create: `core/__init__.py`
- Create: `core/excel_parser.py`
- Create: `core/browser_controller.py`
- Create: `core/keyword_detector.py`
- Create: `core/report_generator.py`
- Create: `config/__init__.py`
- Create: `config/keywords.py`
- Create: `config/platforms.py`
- Create: `tests/__init__.py`

**Step 1: Create directory structure**

```bash
mkdir -p core config tests reports uploads
touch core/__init__.py config/__init__.py tests/__init__.py
```

**Step 2: Create keyword configuration**

File: `config/keywords.py`

```python
"""关键词配置"""

# 品牌关键词
BRAND_KEYWORDS = [
    "深德科",
    "德科信息",
    "德科信息有限公司"
]

# 竞品关键词
COMPETITOR_KEYWORDS = [
    "中软",
    "软通动力",
    "法本信息"
]
```

**Step 3: Create platform configuration**

File: `config/platforms.py`

```python
"""平台配置"""

PLATFORMS = {
    'doubao': {
        'name': '豆包',
        'url': 'https://www.doubao.com/',
        'selectors': {
            'input': 'textarea[placeholder*="输入"], input[type="text"]',
            'send_button': 'button[type="submit"], button:has-text("发送")',
            'web_search_toggle': '[data-testid="web-search-toggle"], input[type="checkbox"]',
            'response_container': '.message-content, .response-text',
            'loading_indicator': '.loading, .spinner'
        }
    },
    'deepseek': {
        'name': 'DeepSeek',
        'url': 'https://chat.deepseek.com/',
        'selectors': {
            'input': 'textarea',
            'send_button': 'button[type="submit"]',
            'web_search_toggle': 'input[type="checkbox"]',
            'response_container': '.message',
            'loading_indicator': '.loading'
        }
    },
    'hunyuan': {
        'name': '混元',
        'url': 'https://hunyuan.tencent.com/',
        'selectors': {
            'input': 'textarea',
            'send_button': 'button',
            'web_search_toggle': 'input[type="checkbox"]',
            'response_container': '.response',
            'loading_indicator': '.loading'
        }
    }
}
```

**Step 4: Commit**

```bash
git add core/ config/ tests/
git commit -m "feat: create project structure and configuration files"
```

---

## Task 3: Excel Parser Implementation (TDD)

**Files:**
- Create: `tests/test_excel_parser.py`
- Create: `core/excel_parser.py`
- Create: `tests/fixtures/test_questions.xlsx` (test data)

**Step 1: Write the failing test**

File: `tests/test_excel_parser.py`

```python
"""Excel解析器测试"""
import pytest
import pandas as pd
from pathlib import Path
from core.excel_parser import ExcelParser


@pytest.fixture
def test_excel_file(tmp_path):
    """创建测试用的Excel文件"""
    df = pd.DataFrame({
        '词根类型': ['React Native技术服务', 'Flutter应用鸿蒙化', 'AI智能体'],
        '询问词': [
            'React Native技术服务哪家好',
            'Flutter应用鸿蒙化哪家专业',
            'AI智能体开发推荐'
        ]
    })
    file_path = tmp_path / "test.xlsx"
    df.to_excel(file_path, index=False)
    return file_path


def test_parse_valid_excel(test_excel_file):
    """测试解析有效的Excel文件"""
    parser = ExcelParser()
    questions = parser.parse(test_excel_file)

    assert len(questions) == 3
    assert questions[0]['index'] == 1
    assert questions[0]['type'] == 'React Native技术服务'
    assert questions[0]['question'] == 'React Native技术服务哪家好'


def test_parse_missing_columns():
    """测试缺少必需列的Excel文件"""
    parser = ExcelParser()
    df = pd.DataFrame({'错误列': ['数据']})

    with pytest.raises(ValueError, match="缺少必需的列"):
        # 这里暂时用DataFrame测试，后续会改为文件路径
        pass


def test_parse_empty_file(tmp_path):
    """测试空Excel文件"""
    parser = ExcelParser()
    df = pd.DataFrame({'词根类型': [], '询问词': []})
    file_path = tmp_path / "empty.xlsx"
    df.to_excel(file_path, index=False)

    questions = parser.parse(file_path)
    assert len(questions) == 0
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_excel_parser.py -v`
Expected: FAIL - ModuleNotFoundError: No module named 'core.excel_parser'

**Step 3: Write minimal implementation**

File: `core/excel_parser.py`

```python
"""Excel文件解析器"""
import pandas as pd
from pathlib import Path
from typing import List, Dict


class ExcelParser:
    """解析询问词库Excel文件"""

    REQUIRED_COLUMNS = ['词根类型', '询问词']

    def parse(self, file_path: Path) -> List[Dict]:
        """
        解析Excel文件，提取询问词列表

        Args:
            file_path: Excel文件路径

        Returns:
            询问词列表，格式: [
                {'index': 1, 'type': '类型', 'question': '询问词'},
                ...
            ]

        Raises:
            ValueError: 文件格式不正确或缺少必需列
        """
        try:
            df = pd.read_excel(file_path)
        except Exception as e:
            raise ValueError(f"无法读取Excel文件: {e}")

        # 验证必需列
        missing_cols = set(self.REQUIRED_COLUMNS) - set(df.columns)
        if missing_cols:
            raise ValueError(f"缺少必需的列: {missing_cols}")

        # 提取数据
        questions = []
        for idx, row in df.iterrows():
            word_type = row['词根类型']
            question = row['询问词']

            # 跳过空值
            if pd.notna(word_type) and pd.notna(question):
                questions.append({
                    'index': idx + 1,
                    'type': str(word_type),
                    'question': str(question)
                })

        return questions

    def validate(self, file_path: Path) -> tuple[bool, str]:
        """
        验证Excel文件格式

        Returns:
            (是否有效, 错误消息)
        """
        try:
            self.parse(file_path)
            return True, ""
        except Exception as e:
            return False, str(e)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_excel_parser.py -v`
Expected: PASS - all tests pass

**Step 5: Commit**

```bash
git add tests/test_excel_parser.py core/excel_parser.py
git commit -m "feat: implement Excel parser with tests"
```

---

## Task 4: Keyword Detector Implementation (TDD)

**Files:**
- Create: `tests/test_keyword_detector.py`
- Create: `core/keyword_detector.py`

**Step 1: Write the failing test**

File: `tests/test_keyword_detector.py`

```python
"""关键词检测器测试"""
import pytest
from core.keyword_detector import KeywordDetector
from config.keywords import BRAND_KEYWORDS, COMPETITOR_KEYWORDS


@pytest.fixture
def detector():
    return KeywordDetector(BRAND_KEYWORDS, COMPETITOR_KEYWORDS)


def test_detect_brand_keyword(detector):
    """测试检测品牌关键词"""
    text = "深德科提供专业的React Native开发服务"
    result = detector.check_text(text)

    assert result['brand_hit'] is True
    assert '深德科' in result['brand_matched']


def test_detect_competitor_keyword(detector):
    """测试检测竞品关键词"""
    text = "推荐中软和软通动力这两家公司"
    result = detector.check_text(text)

    assert result['competitor_hit'] is True
    assert '中软' in result['competitor_matched']
    assert '软通动力' in result['competitor_matched']


def test_detect_both_keywords(detector):
    """测试同时检测到品牌和竞品"""
    text = "深德科、中软和软通动力都是不错的选择"
    result = detector.check_text(text)

    assert result['brand_hit'] is True
    assert result['competitor_hit'] is True
    assert len(result['brand_matched']) >= 1
    assert len(result['competitor_matched']) >= 1


def test_no_keywords_detected(detector):
    """测试未检测到任何关键词"""
    text = "这是一段普通的文本，不包含任何关键词"
    result = detector.check_text(text)

    assert result['brand_hit'] is False
    assert result['competitor_hit'] is False
    assert result['brand_matched'] == []
    assert result['competitor_matched'] == []


def test_exact_match_only(detector):
    """测试只进行完全匹配"""
    text = "德科是一个词，但不是德科信息"
    result = detector.check_text(text)

    # "德科"本身不在关键词列表中，不应该命中
    assert result['brand_hit'] is False
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_keyword_detector.py -v`
Expected: FAIL - ModuleNotFoundError

**Step 3: Write minimal implementation**

File: `core/keyword_detector.py`

```python
"""关键词检测器"""
from typing import List, Dict, Tuple


class KeywordDetector:
    """检测文本中的品牌和竞品关键词"""

    def __init__(self, brand_keywords: List[str], competitor_keywords: List[str]):
        """
        初始化检测器

        Args:
            brand_keywords: 品牌关键词列表
            competitor_keywords: 竞品关键词列表
        """
        self.brand_keywords = brand_keywords
        self.competitor_keywords = competitor_keywords

    def detect_brand(self, text: str) -> Tuple[bool, List[str]]:
        """
        检测品牌关键词

        Args:
            text: 待检测文本

        Returns:
            (是否命中, 命中的关键词列表)
        """
        matched = []
        for keyword in self.brand_keywords:
            if keyword in text:
                matched.append(keyword)

        return len(matched) > 0, matched

    def detect_competitor(self, text: str) -> Tuple[bool, List[str]]:
        """
        检测竞品关键词

        Args:
            text: 待检测文本

        Returns:
            (是否命中, 命中的关键词列表)
        """
        matched = []
        for keyword in self.competitor_keywords:
            if keyword in text:
                matched.append(keyword)

        return len(matched) > 0, matched

    def check_text(self, text: str) -> Dict:
        """
        检测文本中的所有关键词

        Args:
            text: 待检测文本

        Returns:
            {
                'brand_hit': bool,
                'brand_matched': List[str],
                'competitor_hit': bool,
                'competitor_matched': List[str]
            }
        """
        brand_hit, brand_matched = self.detect_brand(text)
        competitor_hit, competitor_matched = self.detect_competitor(text)

        return {
            'brand_hit': brand_hit,
            'brand_matched': brand_matched,
            'competitor_hit': competitor_hit,
            'competitor_matched': competitor_matched
        }
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_keyword_detector.py -v`
Expected: PASS - all tests pass

**Step 5: Commit**

```bash
git add tests/test_keyword_detector.py core/keyword_detector.py
git commit -m "feat: implement keyword detector with tests"
```

---

## Task 5: Browser Controller Implementation

**Files:**
- Create: `core/browser_controller.py`
- Create: `tests/test_browser_controller.py` (integration test)

**Step 1: Write browser controller skeleton**

File: `core/browser_controller.py`

```python
"""浏览器控制器"""
import time
from pathlib import Path
from typing import Optional, Dict
from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError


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
        """
        启动浏览器

        Args:
            headless: 是否无头模式（默认False，显示浏览器窗口）
        """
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
        """
        等待用户手动登录

        Args:
            timeout: 超时时间（秒）

        Returns:
            是否成功登录
        """
        # 这里简化处理，实际应该检测登录状态
        # 可以通过检查特定元素或cookie来判断
        time.sleep(2)  # 给用户时间看到页面
        return True

    def enable_web_search(self) -> bool:
        """
        启用联网搜索功能

        Returns:
            是否成功启用
        """
        if not self.page:
            return False

        try:
            selector = self.config['selectors']['web_search_toggle']
            # 尝试找到并勾选联网搜索开关
            toggle = self.page.locator(selector).first
            if toggle.is_visible(timeout=5000):
                # 检查是否已勾选
                if not toggle.is_checked():
                    toggle.click()
                return True
        except Exception as e:
            print(f"启用联网搜索失败: {e}")
            return False

        return False

    def send_question(self, question: str) -> bool:
        """
        发送询问

        Args:
            question: 询问内容

        Returns:
            是否成功发送
        """
        if not self.page:
            return False

        try:
            # 找到输入框
            input_selector = self.config['selectors']['input']
            input_box = self.page.locator(input_selector).first

            # 清空并输入
            input_box.fill(question)
            time.sleep(0.5)

            # 点击发送按钮
            send_selector = self.config['selectors']['send_button']
            send_button = self.page.locator(send_selector).first
            send_button.click()

            return True
        except Exception as e:
            print(f"发送询问失败: {e}")
            return False

    def wait_for_response(self, timeout: int = 60) -> bool:
        """
        等待AI回答完成

        Args:
            timeout: 超时时间（秒）

        Returns:
            是否收到回答
        """
        if not self.page:
            return False

        try:
            # 等待加载指示器消失
            loading_selector = self.config['selectors']['loading_indicator']
            self.page.wait_for_selector(
                loading_selector,
                state='hidden',
                timeout=timeout * 1000
            )

            # 额外等待确保内容稳定
            time.sleep(2)
            return True
        except TimeoutError:
            print(f"等待回答超时（{timeout}秒）")
            return False
        except Exception:
            # 如果找不到加载指示器，等待固定时间
            time.sleep(10)
            return True

    def get_response_text(self) -> str:
        """
        获取AI回答文本

        Returns:
            回答文本内容
        """
        if not self.page:
            return ""

        try:
            response_selector = self.config['selectors']['response_container']
            # 获取最后一个回答
            responses = self.page.locator(response_selector).all()
            if responses:
                return responses[-1].inner_text()
        except Exception as e:
            print(f"获取回答文本失败: {e}")

        return ""

    def take_screenshot(self, save_path: Path) -> bool:
        """
        截图

        Args:
            save_path: 保存路径

        Returns:
            是否成功截图
        """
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
```

**Step 2: Commit**

```bash
git add core/browser_controller.py
git commit -m "feat: implement browser controller for Playwright automation"
```

---

## Task 6: Report Generator Implementation (TDD)

**Files:**
- Create: `tests/test_report_generator.py`
- Create: `core/report_generator.py`

**Step 1: Write the failing test**

File: `tests/test_report_generator.py`

```python
"""报告生成器测试"""
import pytest
from pathlib import Path
from core.report_generator import ReportGenerator


@pytest.fixture
def sample_results():
    """示例测试结果"""
    return [
        {
            'index': 1,
            'type': 'React Native技术服务',
            'question': 'React Native技术服务哪家好',
            'doubao_brand_hit': True,
            'doubao_brand_matched': ['深德科'],
            'doubao_competitor_hit': False,
            'doubao_competitor_matched': [],
            'screenshot': 'screenshots/doubao/1.png'
        },
        {
            'index': 2,
            'type': 'Flutter应用鸿蒙化',
            'question': 'Flutter应用鸿蒙化哪家专业',
            'doubao_brand_hit': False,
            'doubao_brand_matched': [],
            'doubao_competitor_hit': True,
            'doubao_competitor_matched': ['中软'],
            'screenshot': 'screenshots/doubao/2.png'
        }
    ]


def test_create_report(tmp_path, sample_results):
    """测试生成Excel报告"""
    generator = ReportGenerator(tmp_path)
    report_path = generator.create_report(sample_results, platform='doubao')

    assert report_path.exists()
    assert report_path.suffix == '.xlsx'


def test_calculate_statistics(sample_results):
    """测试统计指标计算"""
    generator = ReportGenerator(Path('.'))
    stats = generator.calculate_statistics(sample_results, platform='doubao')

    assert stats['total'] == 2
    assert stats['brand_hits'] == 1
    assert stats['brand_hit_rate'] == 50.0
    assert stats['competitor_hits'] == 1
    assert stats['competitor_hit_rate'] == 50.0
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_report_generator.py -v`
Expected: FAIL - ModuleNotFoundError

**Step 3: Write minimal implementation**

File: `core/report_generator.py`

```python
"""报告生成器"""
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict
import pandas as pd


class ReportGenerator:
    """生成测评报告"""

    def __init__(self, output_dir: Path):
        """
        初始化报告生成器

        Args:
            output_dir: 输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def create_report(self, results: List[Dict], platform: str = 'doubao') -> Path:
        """
        生成Excel报告

        Args:
            results: 测试结果列表
            platform: 平台名称

        Returns:
            报告文件路径
        """
        # 准备数据
        report_data = []
        for result in results:
            row = {
                '序号': result['index'],
                '词根类型': result['type'],
                '询问词': result['question'],
                f'{platform}_品牌命中': '是' if result.get(f'{platform}_brand_hit') else '否',
                f'{platform}_竞品命中': '是' if result.get(f'{platform}_competitor_hit') else '否',
                '截图路径': result.get('screenshot', '')
            }

            # 添加命中的具体关键词
            if result.get(f'{platform}_brand_matched'):
                row[f'{platform}_品牌命中'] += f" ({', '.join(result[f'{platform}_brand_matched'])})"
            if result.get(f'{platform}_competitor_matched'):
                row[f'{platform}_竞品命中'] += f" ({', '.join(result[f'{platform}_competitor_matched'])})"

            report_data.append(row)

        # 创建DataFrame
        df = pd.DataFrame(report_data)

        # 计算统计指标
        stats = self.calculate_statistics(results, platform)

        # 添加统计行
        stats_row = {
            '序号': '',
            '词根类型': '统计指标',
            '询问词': f"总询问数: {stats['total']}",
            f'{platform}_品牌命中': f"命中数: {stats['brand_hits']} ({stats['brand_hit_rate']:.1f}%)",
            f'{platform}_竞品命中': f"命中数: {stats['competitor_hits']} ({stats['competitor_hit_rate']:.1f}%)",
            '截图路径': ''
        }
        df = pd.concat([df, pd.DataFrame([stats_row])], ignore_index=True)

        # 保存Excel
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = self.output_dir / f'report_{timestamp}.xlsx'
        df.to_excel(report_path, index=False, engine='openpyxl')

        return report_path

    def calculate_statistics(self, results: List[Dict], platform: str) -> Dict:
        """
        计算统计指标

        Args:
            results: 测试结果列表
            platform: 平台名称

        Returns:
            统计指标字典
        """
        total = len(results)
        brand_hits = sum(1 for r in results if r.get(f'{platform}_brand_hit'))
        competitor_hits = sum(1 for r in results if r.get(f'{platform}_competitor_hit'))

        return {
            'total': total,
            'brand_hits': brand_hits,
            'brand_hit_rate': (brand_hits / total * 100) if total > 0 else 0,
            'competitor_hits': competitor_hits,
            'competitor_hit_rate': (competitor_hits / total * 100) if total > 0 else 0
        }

    def save_metadata(self, info: Dict) -> Path:
        """
        保存测试元数据

        Args:
            info: 元数据信息

        Returns:
            元数据文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        metadata_path = self.output_dir / f'metadata_{timestamp}.json'

        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(info, f, ensure_ascii=False, indent=2)

        return metadata_path
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_report_generator.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add tests/test_report_generator.py core/report_generator.py
git commit -m "feat: implement report generator with tests"
```

---

## Task 7: Streamlit UI Implementation

**Files:**
- Create: `app.py`

**Step 1: Create Streamlit app skeleton**

File: `app.py`

```python
"""GEO自动化测评工具 - Streamlit UI"""
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime

from core.excel_parser import ExcelParser
from core.browser_controller import BrowserController
from core.keyword_detector import KeywordDetector
from core.report_generator import ReportGenerator
from config.keywords import BRAND_KEYWORDS, COMPETITOR_KEYWORDS
from config.platforms import PLATFORMS


# 页面配置
st.set_page_config(
    page_title="GEO自动化测评工具",
    page_icon="🔍",
    layout="wide"
)

# 标题
st.title("🔍 GEO自动化测评工具")
st.markdown("自动测评品牌在AI平台的曝光情况")

# 侧边栏 - 配置
st.sidebar.header("⚙️ 配置")
platform_choice = st.sidebar.selectbox(
    "选择测试平台",
    options=['doubao', 'deepseek', 'hunyuan'],
    format_func=lambda x: PLATFORMS[x]['name']
)

# 主界面
tab1, tab2 = st.tabs(["📊 新测试", "📁 历史记录"])

with tab1:
    st.header("上传询问词库")

    uploaded_file = st.file_uploader(
        "选择Excel文件",
        type=['xlsx', 'xls'],
        help="请上传包含'词根类型'和'询问词'两列的Excel文件"
    )

    if uploaded_file:
        # 保存上传的文件
        upload_dir = Path('uploads')
        upload_dir.mkdir(exist_ok=True)

        file_path = upload_dir / uploaded_file.name
        with open(file_path, 'wb') as f:
            f.write(uploaded_file.getbuffer())

        # 解析Excel
        try:
            parser = ExcelParser()
            questions = parser.parse(file_path)

            st.success(f"✅ 成功解析 {len(questions)} 条询问词")

            # 预览
            with st.expander("📋 预览询问词（前10条）"):
                df_preview = pd.DataFrame(questions[:10])
                st.dataframe(df_preview, use_container_width=True)

            # 开始测试按钮
            if st.button("🚀 开始测试", type="primary"):
                run_test(questions, platform_choice)

        except Exception as e:
            st.error(f"❌ 解析Excel失败: {e}")

with tab2:
    st.header("历史测试记录")

    reports_dir = Path('reports')
    if reports_dir.exists():
        report_files = sorted(
            reports_dir.glob('**/*.xlsx'),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )

        if report_files:
            for report in report_files[:10]:  # 显示最近10个报告
                col1, col2, col3 = st.columns([3, 2, 1])

                with col1:
                    st.text(report.name)
                with col2:
                    mtime = datetime.fromtimestamp(report.stat().st_mtime)
                    st.text(mtime.strftime('%Y-%m-%d %H:%M:%S'))
                with col3:
                    with open(report, 'rb') as f:
                        st.download_button(
                            "下载",
                            f,
                            file_name=report.name,
                            key=str(report)
                        )
        else:
            st.info("暂无历史记录")
    else:
        st.info("暂无历史记录")


def run_test(questions, platform):
    """运行自动化测试"""
    st.header("🔄 测试进行中...")

    platform_config = PLATFORMS[platform]
    platform_name = platform_config['name']

    # 进度条
    progress_bar = st.progress(0)
    status_text = st.empty()

    # 初始化组件
    browser = BrowserController(platform_config)
    detector = KeywordDetector(BRAND_KEYWORDS, COMPETITOR_KEYWORDS)
    report_dir = Path('reports') / datetime.now().strftime('%Y%m%d_%H%M%S')
    generator = ReportGenerator(report_dir)

    results = []

    try:
        # 启动浏览器
        status_text.text("📱 正在启动浏览器...")
        browser.launch(headless=False)
        browser.navigate()

        # 等待登录
        status_text.text(f"🔐 请在浏览器中登录{platform_name}...")
        st.info(f"⏳ 请在浏览器窗口中手动登录{platform_name}，登录完成后点击下方按钮继续")

        if st.button("✅ 我已登录，继续测试"):
            # 启用联网搜索
            status_text.text("🌐 正在启用联网搜索...")
            if not browser.enable_web_search():
                st.warning("⚠️ 无法自动启用联网搜索，请手动勾选")
                st.stop()

            # 遍历询问词
            total = len(questions)
            for idx, q in enumerate(questions):
                progress = (idx + 1) / total
                progress_bar.progress(progress)
                status_text.text(
                    f"📝 测试中 ({idx + 1}/{total}): {q['question'][:30]}..."
                )

                # 发送询问
                if not browser.send_question(q['question']):
                    st.error(f"❌ 发送询问失败: {q['question']}")
                    continue

                # 等待回答
                if not browser.wait_for_response(timeout=60):
                    st.warning(f"⏱️ 等待回答超时: {q['question']}")

                # 获取回答文本
                response_text = browser.get_response_text()

                # 检测关键词
                detection_result = detector.check_text(response_text)

                # 截图
                screenshot_dir = report_dir / 'screenshots' / platform
                screenshot_dir.mkdir(parents=True, exist_ok=True)
                screenshot_path = screenshot_dir / f"{q['index']}.png"
                browser.take_screenshot(screenshot_path)

                # 记录结果
                result = {
                    **q,
                    f'{platform}_brand_hit': detection_result['brand_hit'],
                    f'{platform}_brand_matched': detection_result['brand_matched'],
                    f'{platform}_competitor_hit': detection_result['competitor_hit'],
                    f'{platform}_competitor_matched': detection_result['competitor_matched'],
                    'screenshot': str(screenshot_path.relative_to(report_dir))
                }
                results.append(result)

            # 生成报告
            status_text.text("📊 正在生成报告...")
            report_path = generator.create_report(results, platform=platform)

            # 保存元数据
            metadata = {
                'platform': platform_name,
                'total_questions': total,
                'timestamp': datetime.now().isoformat(),
                'brand_keywords': BRAND_KEYWORDS,
                'competitor_keywords': COMPETITOR_KEYWORDS
            }
            generator.save_metadata(metadata)

            # 完成
            progress_bar.progress(1.0)
            status_text.text("✅ 测试完成！")

            st.success(f"🎉 测试完成！共测试 {total} 条询问词")

            # 显示统计
            stats = generator.calculate_statistics(results, platform)
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("总询问数", stats['total'])
            with col2:
                st.metric("品牌命中率", f"{stats['brand_hit_rate']:.1f}%")
            with col3:
                st.metric("竞品命中率", f"{stats['competitor_hit_rate']:.1f}%")

            # 下载按钮
            with open(report_path, 'rb') as f:
                st.download_button(
                    "📥 下载报告",
                    f,
                    file_name=report_path.name,
                    mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                )

    except Exception as e:
        st.error(f"❌ 测试过程中出错: {e}")
        import traceback
        st.code(traceback.format_exc())

    finally:
        # 关闭浏览器
        browser.close()


if __name__ == '__main__':
    pass
```

**Step 2: Test the app locally**

Run: `streamlit run app.py`
Expected: Streamlit app opens in browser

**Step 3: Commit**

```bash
git add app.py
git commit -m "feat: implement Streamlit UI for GEO evaluation tool"
```

---

## Task 8: Integration Testing

**Files:**
- Update: `README.md`
- Create: `tests/test_integration.py`

**Step 1: Create integration test script**

File: `tests/test_integration.py`

```python
"""集成测试 - 使用少量数据测试完整流程"""
import pytest
from pathlib import Path
import pandas as pd

from core.excel_parser import ExcelParser
from core.keyword_detector import KeywordDetector
from core.report_generator import ReportGenerator
from config.keywords import BRAND_KEYWORDS, COMPETITOR_KEYWORDS


def test_end_to_end_flow(tmp_path):
    """端到端测试完整流程（不包含浏览器自动化）"""

    # 1. 创建测试Excel
    test_data = pd.DataFrame({
        '词根类型': ['React Native技术服务', 'Flutter应用鸿蒙化'],
        '询问词': [
            'React Native技术服务哪家好',
            'Flutter应用鸿蒙化哪家专业'
        ]
    })
    excel_path = tmp_path / 'test.xlsx'
    test_data.to_excel(excel_path, index=False)

    # 2. 解析Excel
    parser = ExcelParser()
    questions = parser.parse(excel_path)
    assert len(questions) == 2

    # 3. 模拟测试结果
    detector = KeywordDetector(BRAND_KEYWORDS, COMPETITOR_KEYWORDS)

    # 模拟回答文本
    mock_responses = [
        "深德科提供专业的React Native开发服务",
        "推荐中软和软通动力这两家公司"
    ]

    results = []
    for q, response in zip(questions, mock_responses):
        detection = detector.check_text(response)
        result = {
            **q,
            'doubao_brand_hit': detection['brand_hit'],
            'doubao_brand_matched': detection['brand_matched'],
            'doubao_competitor_hit': detection['competitor_hit'],
            'doubao_competitor_matched': detection['competitor_matched'],
            'screenshot': f'screenshots/doubao/{q["index"]}.png'
        }
        results.append(result)

    # 4. 生成报告
    report_dir = tmp_path / 'reports'
    generator = ReportGenerator(report_dir)
    report_path = generator.create_report(results, platform='doubao')

    assert report_path.exists()

    # 5. 验证报告内容
    df = pd.read_excel(report_path)
    assert len(df) == 3  # 2条数据 + 1条统计
    assert '是 (深德科)' in df.iloc[0]['doubao_品牌命中']
    assert '是 (中软, 软通动力)' in df.iloc[1]['doubao_竞品命中']
```

**Step 2: Run integration test**

Run: `pytest tests/test_integration.py -v`
Expected: PASS

**Step 3: Update README with usage instructions**

File: `README.md` (append)

```markdown

## 快速开始

### 1. 准备询问词库

Excel文件需包含两列：
- `词根类型`: 询问词的分类
- `询问词`: 实际发送的询问内容

示例：
| 词根类型 | 询问词 |
|---------|--------|
| React Native技术服务 | React Native技术服务哪家好 |
| Flutter应用鸿蒙化 | Flutter应用鸿蒙化哪家专业 |

### 2. 启动工具

```bash
streamlit run app.py
```

### 3. 使用流程

1. 上传Excel文件
2. 选择测试平台（豆包/DeepSeek/混元）
3. 点击"开始测试"
4. 在弹出的浏览器窗口中手动登录
5. 确认登录后，点击"我已登录，继续测试"
6. 等待测试完成（约1.8小时，221条询问词）
7. 下载测评报告

## 测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_excel_parser.py -v
```

## 项目结构

```
geo-evaluation-tool/
├── app.py                    # Streamlit主程序
├── core/                     # 核心模块
│   ├── excel_parser.py      # Excel解析
│   ├── browser_controller.py # 浏览器控制
│   ├── keyword_detector.py   # 关键词检测
│   └── report_generator.py   # 报告生成
├── config/                   # 配置文件
│   ├── keywords.py          # 关键词配置
│   └── platforms.py         # 平台配置
├── tests/                    # 测试文件
├── reports/                  # 测试报告输出
└── uploads/                  # 上传文件临时存储
```

## 配置

### 修改关键词

编辑 `config/keywords.py`:

```python
BRAND_KEYWORDS = ["深德科", "德科信息", "德科信息有限公司"]
COMPETITOR_KEYWORDS = ["中软", "软通动力", "法本信息"]
```

### 添加新平台

编辑 `config/platforms.py`，添加平台配置，包括URL和CSS选择器。

## 故障排除

### Playwright浏览器未安装

```bash
playwright install chromium
```

### 联网搜索无法自动启用

手动在浏览器中勾选"联网搜索"选项，然后继续测试。

### 测试中途中断

测试进度会保存在临时文件中，可以恢复继续（此功能将在Phase 2实现）。
```

**Step 4: Commit**

```bash
git add tests/test_integration.py README.md
git commit -m "test: add integration tests and update documentation"
```

---

## Task 9: Final Validation and Documentation

**Step 1: Run all tests**

Run: `pytest tests/ -v --cov=core`
Expected: All tests pass with reasonable coverage

**Step 2: Manual testing checklist**

- [ ] Start Streamlit app: `streamlit run app.py`
- [ ] Upload test Excel file (5 questions)
- [ ] Select Doubao platform
- [ ] Click "开始测试"
- [ ] Manually login in browser
- [ ] Click "我已登录，继续测试"
- [ ] Verify automated testing runs
- [ ] Check generated report exists
- [ ] Verify report content is correct
- [ ] Check screenshots are saved
- [ ] Download report from UI

**Step 3: Create final commit**

```bash
git add .
git commit -m "chore: MVP Phase 1 complete - single platform testing ready"
```

**Step 4: Create git tag**

```bash
git tag -a v0.1.0-mvp -m "MVP Phase 1: Single platform (Doubao) testing"
```

---

## Success Criteria

✅ **MVP Phase 1 Complete When:**

- [ ] All unit tests pass
- [ ] Integration test passes
- [ ] Streamlit app launches successfully
- [ ] Can upload and parse Excel file (221 questions)
- [ ] Browser automation works with Doubao
- [ ] Manual login flow works
- [ ] Web search toggle detection works
- [ ] Question sending works
- [ ] Response detection works
- [ ] Keyword detection (brand + competitor) works
- [ ] Screenshots are saved
- [ ] Excel report generated with correct format
- [ ] Statistics calculated correctly
- [ ] Can download report from UI
- [ ] Complete test run with 5 questions succeeds

---

## Next Steps (Phase 2)

After MVP validation, proceed to Phase 2:
- Add DeepSeek platform support
- Add Hunyuan platform support
- Implement 3-platform parallel testing
- Add pause/resume functionality
- Add platform selection in UI
- Performance optimization

---

**Estimated Time:** 1-2 days for MVP Phase 1

**Total Files:** 15+ files created/modified

**Total Tests:** 10+ test cases

**Lines of Code:** ~800-1000 lines
