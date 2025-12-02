import openai
import json
from collections import Counter
import re

class TopicsAnalyzer:
    def __init__(self, api_key=None, base_url=None, model="gpt-4"):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        
        if api_key:
            openai.api_key = api_key
        if base_url:
            openai.base_url = base_url
    
    def analyze_common_topics(self, crawl_data):
        platforms = crawl_data.get('platforms', [])
        
        if not platforms:
            return {'error': '没有爬取到数据'}
        
        all_topics = []
        platform_topics = {}
        
        for platform in platforms:
            platform_name = platform['platform']
            topics = platform['topics']
            platform_topics[platform_name] = topics
            all_topics.extend(topics)
        
        if self.api_key:
            print("🤖 使用AI一体化分析...")
            result = self._ai_unified_analysis(platform_topics)
            result['crawl_time'] = crawl_data.get('crawl_time')
            result['total_topics'] = crawl_data.get('total_topics')
            result['platform_count'] = len(platforms)
            return result
        else:
            print("⚙️  使用基础算法分析...")
            keywords = self._extract_keywords(all_topics)
            common_topics = self._find_common_topics(platform_topics, keywords)
            
            return {
                'crawl_time': crawl_data.get('crawl_time'),
                'total_topics': crawl_data.get('total_topics'),
                'platform_count': len(platforms),
                'top_keywords': keywords[:20],
                'common_topics': common_topics,
                'ai_analysis': "未配置AI",
                'platform_details': platform_topics
            }
    
    def _extract_keywords(self, topics):
        if not self.api_key:
            text = ' '.join(topics)
            words_2 = re.findall(r'[\u4e00-\u9fa5]{2}', text)
            words_3 = re.findall(r'[\u4e00-\u9fa5]{3}', text)
            words_4 = re.findall(r'[\u4e00-\u9fa5]{4,}', text)
            all_words = words_4 + words_3 + words_2
            stopwords = {'如何', '什么', '怎么', '为什么', '哪些', '这个', '一个', '可以', '还是', '就是', '这样', '那个', '万热度', '万讨论', '万观看', '万点赞', '讨论', '观看', '点赞', '看待', '评价', '热度', '排队', '小时', '当选', '成为', '宣布', '设立', '被曝', '回应', '称因', '公司', '这种', '直接', '有什', '老人', '女子', '元以', '元以下', '以下'}
            words = [w for w in all_words if w not in stopwords and len(w) >= 2]
            common_numbers = {'一', '二', '三', '四', '五', '六', '七', '八', '九', '十'}
            words = [w for w in words if w not in common_numbers]
            counter = Counter(words)
            return [{'keyword': word, 'count': count} for word, count in counter.most_common(50)]
        
        try:
            sample_topics = topics[:100] if len(topics) > 100 else topics
            
            prompt = f"""分析以下热点话题列表，提取最重要的关键词和实体：

话题列表：
{json.dumps(sample_topics, ensure_ascii=False)}

要求：
1. 识别人名、地名、组织、事件等完整实体（如"特朗普"而非"特朗"）
2. 提取核心关键词（过滤掉"如何"、"什么"等无意义词）
3. 统计每个关键词出现频率
4. 返回前50个最重要的关键词

返回JSON格式：
[{{"keyword": "关键词", "count": 出现次数}}, ...]"""

            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是专业的文本分析专家，擅长中文分词和实体识别。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            content = response.choices[0].message.content
            
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                keywords = json.loads(json_match.group())
                return keywords[:50]
            else:
                return json.loads(content)
                
        except Exception as e:
            print(f"⚠️  AI分词失败，使用基础分词: {str(e)}")
            text = ' '.join(topics)
            words = re.findall(r'[\u4e00-\u9fa5]{2,}', text)
            counter = Counter(words)
            return [{'keyword': word, 'count': count} for word, count in counter.most_common(50)]
    
    def _find_common_topics(self, platform_topics, keywords):
        common = []
        
        top_keywords = [k['keyword'] for k in keywords[:15]]
        
        for keyword in top_keywords:
            platforms_mentioned = []
            examples = []
            
            for platform, topics in platform_topics.items():
                matching = [t for t in topics if keyword in t]
                if matching:
                    platforms_mentioned.append(platform)
                    examples.extend(matching[:2])
            
            if len(platforms_mentioned) >= 2:
                common.append({
                    'keyword': keyword,
                    'platforms': platforms_mentioned,
                    'platform_count': len(platforms_mentioned),
                    'examples': examples[:5]
                })
        
        return sorted(common, key=lambda x: x['platform_count'], reverse=True)
    
    def _ai_unified_analysis(self, platform_topics):
        try:
            sample_data = {k: v[:10] for k, v in platform_topics.items()}
            
            prompt = f"""你是专业的热点分析专家。分析以下多平台热点数据，完成以下任务：

各平台热点数据：
{json.dumps(sample_data, ensure_ascii=False, indent=2)}

请分析并输出JSON格式：
{{
  "top_keywords": [
    {{"keyword": "关键词", "count": 出现次数, "platforms": ["平台1", "平台2"]}}
  ],
  "common_topics": [
    {{
      "keyword": "核心关键词",
      "platforms": ["覆盖的平台"],
      "platform_count": 覆盖平台数,
      "examples": ["相关话题示例"]
    }}
  ],
  "ai_analysis": {{
    "热门话题": ["今日最热的3-5个跨平台话题"],
    "趋势分析": "整体趋势描述",
    "平台差异": "不同平台讨论角度的差异",
    "热点预测": "可能成为热点的话题"
  }},
  "platform_details": {{平台详情}}
}}

要求：
1. 提取前20个最重要关键词（完整实体，如"特朗普"不拆分）
2. 识别至少出现在2个平台的共同话题
3. 提供专业的趋势分析和预测
4. 识别不同平台的讨论角度差异"""

            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是热点分析专家，擅长从多平台数据中提取趋势和洞察。返回标准JSON格式。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(content)
            
            if 'platform_details' not in result:
                result['platform_details'] = platform_topics
            
            return result
                
        except Exception as e:
            print(f"❌ AI分析失败: {str(e)}")
            print("⚙️  降级使用基础分析...")
            all_topics = []
            for topics in platform_topics.values():
                all_topics.extend(topics)
            keywords = self._extract_keywords(all_topics)
            common_topics = self._find_common_topics(platform_topics, keywords)
            
            return {
                'top_keywords': keywords[:20],
                'common_topics': common_topics,
                'ai_analysis': f"AI分析失败: {str(e)}",
                'platform_details': platform_topics
            }
    
    def save_analysis(self, data, filename='analysis_result.json'):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return filename
    
    def generate_report(self, analysis_data):
        report = []
        report.append("=" * 60)
        report.append(f"热点话题AI分析报告")
        report.append(f"生成时间: {analysis_data.get('crawl_time', 'N/A')}")
        report.append("=" * 60)
        report.append("")
        
        report.append(f"数据概况:")
        report.append(f"  - 爬取平台数: {analysis_data.get('platform_count', 0)}")
        report.append(f"  - 总话题数: {analysis_data.get('total_topics', 0)}")
        report.append("")
        
        report.append("热门关键词TOP10:")
        for i, kw in enumerate(analysis_data.get('top_keywords', [])[:10], 1):
            report.append(f"  {i}. {kw['keyword']} ({kw['count']}次)")
        report.append("")
        
        report.append("跨平台共同话题:")
        for i, topic in enumerate(analysis_data.get('common_topics', [])[:10], 1):
            report.append(f"\n  {i}. 关键词: {topic['keyword']}")
            report.append(f"     覆盖平台: {', '.join(topic['platforms'])} ({topic['platform_count']}个)")
            report.append(f"     示例:")
            for ex in topic['examples'][:3]:
                report.append(f"       - {ex[:80]}")
        report.append("")
        
        if analysis_data.get('ai_analysis') and isinstance(analysis_data['ai_analysis'], dict):
            report.append("AI深度分析:")
            report.append(json.dumps(analysis_data['ai_analysis'], ensure_ascii=False, indent=2))
        
        report.append("")
        report.append("=" * 60)
        
        return '\n'.join(report)

