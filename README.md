# 热点话题AI分析系统
> ⚠️ **重要提示**: 本项目依赖于开源工具 **newsnow**。请确保 newsnow 服务已在本地启动并监听 **4444** 端口，本工具将从此端口获取热榜数据。

爬取24个平台热榜 → AI分析跨平台共同话题

## ✨ 核心功能

- 🚀 **精准爬取**: 使用精确XPath定位刷新按钮，确保获取最新数据
- 📊 **多平台支持**: 支持24+平台热榜爬取（知乎、微博、B站、抖音、GitHub等）
- ⏱️ **智能等待**: 自动检测加载状态，确保所有平台数据完整
- 🤖 **AI分析**: 提取跨平台共同话题，深度分析热点趋势
- 📝 **详细日志**: 实时显示爬取进度和每个平台的状态

## 📦 支持的平台

知乎、微博、酷安、华尔街见闻、哔哩哔哩、抖音、虎扑、百度、今日头条、澎湃新闻、财联社、雪球、HackerNews、GitHub、快手、牛客、少数派、稀土掘金、凤凰网、虫部落、IT之家、V2EX、36氪、豆瓣、NGA、什么值得买、腾讯新闻、网易新闻、新浪等

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置

编辑 `config.json`：
```json
{
  "crawler_url": "http://localhost:4444",
  "openai_api_key": "sk-xxx",
  "openai_base_url": "https://api.deepseek.com",
  "model": "deepseek-chat"
}
```

💡 **提示**: 不配置AI也能运行，会跳过深度分析部分

### 3. 运行

**Windows**:
```bash
run.bat
```

**或直接运行**:
```bash
python main.py
```

**测试页面结构**:
```bash
python test_crawler.py
```

## 📄 输出文件

- `hot_topics.json` - 原始爬取数据（所有平台热点）
- `analysis_result.json` - AI分析结果（跨平台话题）
- `report.txt` - 可读性分析报告

## 🔧 技术改进

### v2.0 更新
- ✅ 使用精确XPath定位刷新按钮：`/html/body/div/div/div[1]/div/header/span[3]/button[2]`
- ✅ 智能循环检测：最多等待60秒，确保24个平台全部加载
- ✅ 扩展平台识别：从2个平台提升到24+个平台
- ✅ 详细进度日志：实时显示每个平台的爬取状态
- ✅ 增强话题提取：改进正则匹配，提高数据质量

## 📂 项目结构

```
hot-topics-ai/
├── crawler.py          # 爬虫模块（Selenium）
├── analyzer.py         # AI分析模块（OpenAI）
├── main.py            # 主程序入口
├── test_crawler.py    # 测试辅助工具
├── config.json        # 配置文件
├── requirements.txt   # Python依赖
└── README.md         # 项目文档
```

## 🐛 问题排查

**问题1**: 只爬取到2个平台
- 原因：刷新按钮定位不准确，部分平台未加载
- 解决：已使用精确XPath并增加等待时间

**问题2**: 数据不完整
- 原因：等待时间不足
- 解决：添加循环检测机制，确保所有平台加载完成

**问题3**: 测试页面结构
```bash
python test_crawler.py
```

## 📊 示例输出

```
✅ 爬取完成!
   - 成功爬取平台数: 22/24
   - 获取热点总数: 486 条

   已爬取的平台:
     • 知乎: 24条
     • 微博: 20条
     • 哔哩哔哩: 30条
     • GitHub: 25条
     ...
```


