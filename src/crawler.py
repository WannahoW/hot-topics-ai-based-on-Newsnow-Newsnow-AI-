from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
from datetime import datetime
import time
import re

class HotTopicsCrawler:
    def __init__(self, url="http://localhost:4444"):
        self.url = url
        
    def crawl(self):
        driver = None
        try:
            chrome_options = Options()
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(self.url)
            
            time.sleep(3)
            
            try:
                print("[INFO] 开始滚动页面触发懒加载...")
                body = driver.find_element(By.TAG_NAME, 'body')
                
                # 先点击页面获取焦点
                body.click()
                time.sleep(0.5)
                
                for i in range(3):
                    print(f"  滚动第{i+1}次...")
                    
                    # 使用键盘模拟滚动到底部
                    for _ in range(15):
                        body.send_keys(Keys.PAGE_DOWN)
                        time.sleep(0.15)
                    
                    time.sleep(1)
                    
                    # 滚回顶部
                    body.send_keys(Keys.HOME)
                    time.sleep(0.5)
                
                print("[INFO] 懒加载触发完成，现在点击刷新按钮...")
                refresh_button = driver.find_element(By.XPATH, '/html/body/div/div/div[1]/div/header/span[3]/button[2]')
                refresh_button.click()
                print("[INFO] 已点击刷新按钮，等待所有平台数据加载...")
                time.sleep(5)
                
                print("[INFO] 等待数据加载...")
                max_wait_cycles = 20
                for cycle in range(max_wait_cycles):
                    stats = driver.execute_script("""
                        const cards = document.querySelectorAll('main li');
                        let loadingCount = 0;
                        let loadedCount = 0;
                        let emptyCount = 0;
                        
                        for (let card of cards) {
                            const text = card.textContent || '';
                            const links = card.querySelectorAll('a');
                            
                            if (text.includes('加载中')) {
                                loadingCount++;
                            } else if (links.length > 5 && text.length > 100) {
                                loadedCount++;
                            } else {
                                emptyCount++;
                            }
                        }
                        
                        return {
                            total: cards.length,
                            loading: loadingCount,
                            loaded: loadedCount,
                            empty: emptyCount
                        };
                    """)
                    
                    print(f"[INFO] 第{cycle+1}次检查: 总数{stats['total']} | 已加载{stats['loaded']} | 加载中{stats['loading']} | 空卡片{stats['empty']}")
                    
                    if stats['loaded'] >= 20 or (stats['empty'] == 0 and stats['loading'] == 0 and stats['loaded'] >= 10):
                        print(f"[INFO] 数据加载完成! 共{stats['loaded']}个平台有数据")
                        break
                    
                    if cycle % 3 == 0:
                        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                        time.sleep(1)
                        driver.execute_script("window.scrollTo(0, 0);")
                    
                    time.sleep(3)
                
            except Exception as e:
                print(f"[ERROR] 刷新按钮点击失败: {e}")
                print("[INFO] 尝试直接爬取现有数据...")
                time.sleep(5)
            
            platforms = []
            
            try:
                platform_cards = driver.find_elements(By.CSS_SELECTOR, 'main li')
                print(f"\n[INFO] 开始解析平台数据，共找到 {len(platform_cards)} 个平台卡片")
                print("=" * 60)
                
                for i, card in enumerate(platform_cards, 1):
                    try:
                        card_text_preview = card.text[:100].replace('\n', ' ')
                        
                        if '加载中' in card.text:
                            print(f"[{i}] 跳过 - 仍在加载中")
                            continue
                        
                        platform_name = self._extract_platform_name(card)
                        if not platform_name:
                            print(f"[{i}] 跳过 - 无法识别平台名称: {card_text_preview}...")
                            continue
                        
                        topics = self._extract_topics(card)
                        
                        if topics and len(topics) > 0:
                            platforms.append({
                                'platform': platform_name,
                                'topics': topics,
                                'count': len(topics)
                            })
                            print(f"[{i}] ✓ {platform_name}: 提取到 {len(topics)} 条热点")
                        else:
                            print(f"[{i}] ✗ {platform_name}: 未提取到有效热点")
                    except Exception as e:
                        print(f"[{i}] 错误 - {str(e)[:50]}")
                        continue
                
                print("=" * 60)
                print(f"[完成] 成功爬取 {len(platforms)} 个平台\n")
            except Exception as e:
                print(f"[ERROR] 平台数据解析失败: {e}")
            
            return {
                'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'platforms': platforms,
                'total_topics': sum(p['count'] for p in platforms)
            }
            
        except Exception as e:
            return {'error': str(e)}
        finally:
            if driver:
                driver.quit()
    
    def _extract_platform_name(self, element):
        try:
            text = element.text
            if '知乎' in text:
                return '知乎'
            elif '微博' in text:
                return '微博'
            elif '酷安' in text:
                return '酷安'
            elif '华尔街见闻' in text or '华尔街' in text:
                return '华尔街见闻'
            elif '哔哩哔哩' in text and '热搜' in text:
                return '哔哩哔哩热搜'
            elif '哔哩哔哩' in text and '热门视频' in text:
                return '哔哩哔哩热门视频'
            elif '哔哩哔哩' in text and '排行榜' in text:
                return '哔哩哔哩排行榜'
            elif '哔哩哔哩' in text or 'bilibili' in text.lower() or 'B站' in text:
                return '哔哩哔哩'
            elif '抖音' in text or 'douyin' in text.lower():
                return '抖音'
            elif '虎扑' in text:
                return '虎扑'
            elif '百度贴吧' in text or '贴吧' in text:
                return '百度贴吧'
            elif '百度热搜' in text:
                return '百度热搜'
            elif '百度' in text:
                return '百度'
            elif '今日头条' in text or '头条' in text:
                return '今日头条'
            elif '澎湃新闻' in text or '澎湃' in text:
                return '澎湃新闻'
            elif '财联社' in text:
                return '财联社'
            elif '雪球' in text:
                return '雪球'
            elif 'hacker news' in text.lower() or 'hackernews' in text.lower():
                return 'Hacker News'
            elif 'github' in text.lower() or 'Github' in text or 'GitHub' in text:
                return 'GitHub'
            elif '快手' in text:
                return '快手'
            elif '牛客' in text:
                return '牛客'
            elif '少数派' in text:
                return '少数派'
            elif '稀土掘金' in text or '掘金' in text:
                return '稀土掘金'
            elif '凤凰网' in text or '凤凰' in text:
                return '凤凰网'
            elif '虫部落' in text:
                return '虫部落'
            elif 'IT之家' in text or 'it之家' in text:
                return 'IT之家'
            elif 'V2EX' in text or 'v2ex' in text:
                return 'V2EX'
            elif '36氪' in text or '36kr' in text.lower():
                return '36氪'
            elif '豆瓣' in text:
                return '豆瓣'
            elif 'NGA' in text or 'nga' in text:
                return 'NGA'
            elif '什么值得买' in text or '值得买' in text:
                return '什么值得买'
            elif '腾讯新闻' in text or '天天快报' in text:
                return '腾讯新闻'
            elif '网易新闻' in text:
                return '网易新闻'
            elif '新浪' in text:
                return '新浪'
        except:
            pass
        return None
    
    def _extract_topics(self, element):
        topics = []
        try:
            text = element.text
            lines = text.split('\n')
            
            platform_names = ['知乎', '微博', '酷安', '华尔街见闻', '哔哩哔哩热搜', '哔哩哔哩热门视频', '哔哩哔哩排行榜', '哔哩哔哩', 'B站', '抖音', '虎扑', '百度贴吧', '百度热搜', '百度', '今日头条', '头条', '澎湃新闻', '澎湃', '财联社', '雪球', 'Hacker News', 'HackerNews', 'GitHub', 'Github', '快手', '牛客', '少数派', '稀土掘金', '掘金', '凤凰网', '凤凰', '虫部落', 'IT之家', 'V2EX', '36氪', '豆瓣', 'NGA', '什么值得买', '值得买', '腾讯新闻', '天天快报', '网易新闻', '新浪']
            
            skip_keywords = ['刚刚更新', '分钟前更新', '小时前更新', '天前更新', '加载中', '实时热搜', '今日最热', '最热', '主干道热帖', '热议', '热榜', '热门', '热门股票', 'Today', 'trending', 'Trending']
            
            for line in lines:
                line = line.strip()
                
                if not line or len(line) < 5:
                    continue
                
                if line in platform_names:
                    continue
                
                should_skip = False
                for keyword in skip_keywords:
                    if keyword in line:
                        should_skip = True
                        break
                if should_skip:
                    continue
                
                if re.match(r'^\d+$', line):
                    continue
                
                line = re.sub(r'^\d+\s*', '', line)
                line = re.sub(r'\+\d+\s*', '', line)
                line = re.sub(r'-\d+\s*', '', line)
                line = re.sub(r'\d+\.?\d*\s*万热度', '', line)
                line = re.sub(r'\d+\.?\d*\s*万讨论', '', line)
                line = re.sub(r'\d+\.?\d*\s*万阅读', '', line)
                line = re.sub(r'\d+\.?\d*\s*万观看', '', line)
                line = re.sub(r'\d+\.?\d*\s*万点赞', '', line)
                line = re.sub(r'\d+\s*讨论', '', line)
                line = re.sub(r'\d+\s*观看', '', line)
                line = re.sub(r'\d+\s*点赞', '', line)
                line = re.sub(r'\d+\s*points', '', line)
                line = re.sub(r'\d+\s*comments', '', line)
                
                line = line.strip()
                line = line.rstrip('？，。！')
                
                if len(line) >= 8 and not line.startswith('http') and not line.startswith('www'):
                    topics.append(line[:200])
                    
                if len(topics) >= 30:
                    break
        except:
            pass
        return topics
    
    def save_result(self, data, filename='hot_topics.json'):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return filename

