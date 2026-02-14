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

# 初始化session_state
if 'test_running' not in st.session_state:
    st.session_state.test_running = False
if 'login_confirmed' not in st.session_state:
    st.session_state.login_confirmed = False
if 'browser' not in st.session_state:
    st.session_state.browser = None
if 'questions' not in st.session_state:
    st.session_state.questions = None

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

st.sidebar.markdown("---")
st.sidebar.markdown("**品牌关键词:**")
for kw in BRAND_KEYWORDS:
    st.sidebar.markdown(f"- {kw}")
st.sidebar.markdown("**竞品关键词:**")
for kw in COMPETITOR_KEYWORDS:
    st.sidebar.markdown(f"- {kw}")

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
            st.session_state.questions = questions

            st.success(f"✅ 成功解析 {len(questions)} 条询问词")

            # 预览
            with st.expander("📋 预览询问词（前10条）"):
                df_preview = pd.DataFrame(questions[:10])
                st.dataframe(df_preview, width='stretch')

        except Exception as e:
            st.error(f"❌ 解析Excel失败: {e}")
            st.stop()

    # 测试流程控制（放在Excel解析的try/except之外）
    if st.session_state.questions and not st.session_state.test_running:
        if st.button("🚀 开始测试", type="primary"):
            st.session_state.test_running = True
            st.session_state.login_confirmed = False
            st.rerun()

    if st.session_state.test_running and not st.session_state.login_confirmed:
        platform_config = PLATFORMS[platform_choice]
        platform_name = platform_config['name']

        st.info(f"📱 正在启动浏览器，请在浏览器窗口中手动登录 **{platform_name}**")

        # 启动浏览器
        if st.session_state.browser is None:
            try:
                browser = BrowserController(platform_config)
                browser.launch(headless=False)
                browser.navigate()
                st.session_state.browser = browser
            except Exception as e:
                st.error(f"❌ 浏览器启动失败: {e}")
                st.session_state.test_running = False
                st.stop()

        st.warning("⏳ 登录完成后，请点击下方按钮继续测试")

        if st.button("✅ 我已登录，继续测试"):
            st.session_state.login_confirmed = True
            st.rerun()

    if st.session_state.test_running and st.session_state.login_confirmed:
        run_test(st.session_state.questions, platform_choice)

with tab2:
    st.header("历史测试记录")

    reports_dir = Path('reports')
    if reports_dir.exists():
        report_folders = sorted(
            [d for d in reports_dir.iterdir() if d.is_dir()],
            reverse=True
        )

        if report_folders:
            for folder in report_folders[:10]:
                report_files = list(folder.glob('*.xlsx'))
                if report_files:
                    report = report_files[0]
                    col1, col2, col3 = st.columns([3, 2, 1])

                    with col1:
                        st.text(f"📄 {folder.name}")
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
    platform_config = PLATFORMS[platform]
    platform_name = platform_config['name']

    # 进度条
    progress_bar = st.progress(0)
    status_text = st.empty()
    result_container = st.container()

    # 初始化组件
    browser = st.session_state.browser
    detector = KeywordDetector(BRAND_KEYWORDS, COMPETITOR_KEYWORDS)
    report_dir = Path('reports') / datetime.now().strftime('%Y%m%d_%H%M%S')
    generator = ReportGenerator(report_dir)

    results = []

    try:
        # 启用联网搜索
        status_text.text("🌐 正在启用联网搜索...")
        if not browser.enable_web_search():
            st.warning("⚠️ 无法自动启用联网搜索，请手动勾选后继续")

        # 遍历询问词
        total = len(questions)
        for idx, q in enumerate(questions):
            progress = (idx + 1) / total
            progress_bar.progress(progress)
            status_text.text(
                f"📝 [{platform_name}] 测试中 ({idx + 1}/{total}): {q['question'][:30]}..."
            )

            # 发送询问
            if not browser.send_question(q['question']):
                results.append({
                    **q,
                    f'{platform}_brand_hit': False,
                    f'{platform}_brand_matched': [],
                    f'{platform}_competitor_hit': False,
                    f'{platform}_competitor_matched': [],
                    'screenshot': '',
                    'error': '发送失败'
                })
                continue

            # 等待回答
            browser.wait_for_response(timeout=60)

            # 获取回答文本
            response_text = browser.get_response_text()

            # 检测关键词
            detection_result = detector.check_text(response_text)

            # 截图
            screenshot_dir = report_dir / 'screenshots' / platform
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

        with result_container:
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
        browser.close()
        st.session_state.browser = None
        st.session_state.test_running = False
        st.session_state.login_confirmed = False
        st.session_state.questions = None
