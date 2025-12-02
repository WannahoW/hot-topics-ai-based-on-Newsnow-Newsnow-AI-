import json
import os
from datetime import datetime
from crawler import HotTopicsCrawler
from analyzer import TopicsAnalyzer

def load_config():
    if os.path.exists('config.json'):
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def main():
    print("\n" + "=" * 70)
    print(" " * 20 + "热点话题AI分析系统")
    print("=" * 70)
    print()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_dir = f'results_{timestamp}'
    os.makedirs(output_dir, exist_ok=True)
    print(f"📁 输出文件夹: {output_dir}\n")
    
    config = load_config()
    
    print("【步骤1】爬取热点数据")
    print("-" * 70)
    crawler = HotTopicsCrawler(url=config.get('crawler_url', 'http://localhost:4444'))
    crawl_data = crawler.crawl()
    
    if 'error' in crawl_data:
        print(f"\n❌ 爬取失败: {crawl_data['error']}")
        return
    
    crawler.save_result(crawl_data, os.path.join(output_dir, 'hot_topics.json'))
    
    platform_count = len(crawl_data.get('platforms', []))
    total_topics = crawl_data.get('total_topics', 0)
    
    print(f"\n✅ 爬取完成!")
    print(f"   - 成功爬取平台数: {platform_count}/24")
    print(f"   - 获取热点总数: {total_topics} 条")
    
    if platform_count > 0:
        print(f"\n   已爬取的平台:")
        for p in crawl_data['platforms']:
            print(f"     • {p['platform']}: {p['count']}条")
    print()
    
    print("【步骤2】AI分析共同话题")
    print("-" * 70)
    analyzer = TopicsAnalyzer(
        api_key=config.get('openai_api_key'),
        base_url=config.get('openai_base_url'),
        model=config.get('model', 'gpt-4')
    )
    
    analysis = analyzer.analyze_common_topics(crawl_data)
    analyzer.save_analysis(analysis, os.path.join(output_dir, 'analysis_result.json'))
    print("✅ 分析完成!\n")
    
    report = analyzer.generate_report(analysis)
    print(report)
    
    with open(os.path.join(output_dir, 'report.txt'), 'w', encoding='utf-8') as f:
        f.write(report)
    
    print("\n" + "=" * 70)
    print(f"📁 文件已保存到: {output_dir}")
    print("   ├─ hot_topics.json (原始爬取数据)")
    print("   ├─ analysis_result.json (AI分析结果)")
    print("   └─ report.txt (可读性报告)")
    print("=" * 70 + "\n")

if __name__ == '__main__':
    main()

