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
