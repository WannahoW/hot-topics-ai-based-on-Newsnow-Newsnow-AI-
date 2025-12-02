@echo off
chcp 65001 >nul
echo ═══════════════════════════════════════
echo     页面结构测试工具
echo ═══════════════════════════════════════
echo.
echo 正在测试刷新按钮定位和页面结构...
echo.
python ..\tools\test_crawler.py
echo.
echo 测试完成！
echo.
pause
