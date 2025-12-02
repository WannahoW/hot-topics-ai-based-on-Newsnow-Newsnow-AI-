from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

def test_page_structure():
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--no-sandbox')
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        print("正在访问页面...")
        driver.get('http://localhost:4444')
        time.sleep(3)
        
        print("\n测试刷新按钮定位...")
        try:
            refresh_button = driver.find_element(By.XPATH, '/html/body/div/div/div[1]/div/header/span[3]/button[2]')
            print("✓ 成功定位到刷新按钮")
            print(f"  按钮文本: {refresh_button.text}")
            
            refresh_button.click()
            print("✓ 成功点击刷新按钮")
            time.sleep(5)
        except Exception as e:
            print(f"✗ 刷新按钮定位失败: {e}")
        
        print("\n获取页面结构信息...")
        platform_cards = driver.find_elements(By.CSS_SELECTOR, 'main li')
        print(f"找到 {len(platform_cards)} 个平台卡片")
        
        print("\n前5个卡片内容预览:")
        for i, card in enumerate(platform_cards[:5], 1):
            text_preview = card.text[:150].replace('\n', ' | ')
            print(f"[{i}] {text_preview}...")   
        
        print("\n检查加载状态...")
        loading_count = 0
        for card in platform_cards:
            if '加载中' in card.text:
                loading_count += 1
        print(f"仍在加载的卡片数: {loading_count}")
            
        print("\n测试完成!")
        
    finally:
        driver.quit()

if __name__ == '__main__':
    test_page_structure()

