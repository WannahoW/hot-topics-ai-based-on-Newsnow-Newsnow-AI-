from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import json

def diagnose_system():
    print("\n" + "=" * 70)
    print(" " * 20 + "系统诊断工具")
    print("=" * 70 + "\n")
    
    results = {
        'tests': [],
        'warnings': [],
        'errors': []
    }
    
    print("【1】检查Selenium和Chrome Driver...")
    try:
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--disable-gpu')
        driver = webdriver.Chrome(options=chrome_options)
        print("  ✓ Selenium和Chrome Driver正常\n")
        results['tests'].append('Selenium环境: 正常')
    except Exception as e:
        print(f"  ✗ Chrome Driver错误: {e}\n")
        results['errors'].append(f'Chrome Driver: {e}')
        return results
    
    print("【2】检查目标网站连接...")
    try:
        driver.get('http://localhost:4444')
        time.sleep(3)
        print("  ✓ 成功连接到 http://localhost:4444\n")
        results['tests'].append('网站连接: 正常')
    except Exception as e:
        print(f"  ✗ 无法连接: {e}")
        print("  提示: 请确保目标网站正在运行\n")
        results['errors'].append(f'网站连接失败: {e}')
        driver.quit()
        return results
    
    print("【3】测试刷新按钮定位...")
    try:
        xpath = '/html/body/div/div/div[1]/div/header/span[3]/button[2]'
        refresh_button = driver.find_element(By.XPATH, xpath)
        button_text = refresh_button.text or '(无文本)'
        button_class = refresh_button.get_attribute('class') or '(无class)'
        print(f"  ✓ 成功定位到刷新按钮")
        print(f"    - XPath: {xpath}")
        print(f"    - 按钮文本: {button_text}")
        print(f"    - 按钮Class: {button_class}\n")
        results['tests'].append('刷新按钮定位: 成功')
        
        print("【4】测试刷新按钮点击...")
        refresh_button.click()
        print("  ✓ 成功点击刷新按钮")
        print("  等待5秒观察效果...\n")
        time.sleep(5)
        results['tests'].append('刷新按钮点击: 成功')
    except Exception as e:
        print(f"  ✗ 刷新按钮操作失败: {e}")
        print("  建议: 检查XPath是否正确，或网站结构是否变化\n")
        results['errors'].append(f'刷新按钮: {e}')
    
    print("【5】检查页面平台卡片...")
    try:
        platform_cards = driver.find_elements(By.CSS_SELECTOR, 'main li')
        card_count = len(platform_cards)
        print(f"  ✓ 找到 {card_count} 个平台卡片")
        results['tests'].append(f'平台卡片数: {card_count}')
        
        if card_count < 20:
            warning = f'平台卡片数量偏少({card_count}<20)，可能需要更长等待时间'
            print(f"  ⚠ {warning}")
            results['warnings'].append(warning)
        
        loading_count = 0
        loaded_count = 0
        
        for card in platform_cards:
            if '加载中' in card.text:
                loading_count += 1
            elif len(card.text) > 50:
                loaded_count += 1
        
        print(f"    - 正在加载: {loading_count} 个")
        print(f"    - 已加载完成: {loaded_count} 个")
        print(f"    - 其他状态: {card_count - loading_count - loaded_count} 个\n")
        
        if loading_count > card_count * 0.5:
            warning = f'超过一半的平台仍在加载，建议增加等待时间'
            print(f"  ⚠ {warning}\n")
            results['warnings'].append(warning)
        
    except Exception as e:
        print(f"  ✗ 无法获取平台卡片: {e}\n")
        results['errors'].append(f'平台卡片检查: {e}')
    
    print("【6】分析前5个平台卡片内容...")
    try:
        sample_cards = platform_cards[:5]
        for i, card in enumerate(sample_cards, 1):
            text = card.text
            lines = text.split('\n')
            preview = ' | '.join(lines[:3])
            
            print(f"  卡片 {i}:")
            print(f"    预览: {preview[:80]}...")
            print(f"    总行数: {len(lines)}")
            
            has_platform_name = any(keyword in text for keyword in 
                ['知乎', '微博', '哔哩', 'GitHub', '抖音', '虎扑'])
            
            if has_platform_name:
                print(f"    状态: ✓ 似乎包含平台名称")
            else:
                print(f"    状态: ? 未识别到常见平台名称")
            print()
        
    except Exception as e:
        print(f"  ✗ 内容分析失败: {e}\n")
    
    print("【7】检查配置文件...")
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        print("  ✓ config.json 存在")
        print(f"    - 爬虫URL: {config.get('crawler_url', '未配置')}")
        
        if config.get('openai_api_key'):
            api_key = config['openai_api_key']
            masked_key = api_key[:8] + '*' * 20 + api_key[-4:]
            print(f"    - API Key: {masked_key}")
            print(f"    - API Base: {config.get('openai_base_url', '未配置')}")
            print(f"    - 模型: {config.get('model', '未配置')}")
            results['tests'].append('AI配置: 已配置')
        else:
            print(f"    - AI分析: 未配置（将跳过AI分析）")
            results['warnings'].append('未配置AI，将跳过深度分析')
        print()
    except FileNotFoundError:
        print("  ⚠ config.json 不存在，将使用默认配置\n")
        results['warnings'].append('config.json不存在')
    except Exception as e:
        print(f"  ✗ 配置文件读取失败: {e}\n")
        results['errors'].append(f'配置文件: {e}')
    
    print("【8】检查Python依赖...")
    try:
        import selenium
        import openai
        print("  ✓ selenium: 已安装")
        print("  ✓ openai: 已安装\n")
        results['tests'].append('Python依赖: 完整')
    except ImportError as e:
        print(f"  ✗ 缺少依赖: {e}")
        print("  运行: pip install -r requirements.txt\n")
        results['errors'].append(f'Python依赖: {e}')
    
    driver.quit()
    
    print("=" * 70)
    print("诊断总结")
    print("=" * 70)
    print(f"✓ 通过测试: {len(results['tests'])} 项")
    print(f"⚠ 警告: {len(results['warnings'])} 项")
    print(f"✗ 错误: {len(results['errors'])} 项")
    print()
    
    if results['errors']:
        print("需要修复的错误:")
        for err in results['errors']:
            print(f"  • {err}")
        print()
    
    if results['warnings']:
        print("需要注意的警告:")
        for warn in results['warnings']:
            print(f"  • {warn}")
        print()
    
    if not results['errors']:
        print("✅ 系统状态良好，可以正常运行爬虫！")
    else:
        print("❌ 发现问题，请先解决上述错误")
    
    print("=" * 70 + "\n")
    
    return results

if __name__ == '__main__':
    diagnose_system()
    input("按回车键退出...")
