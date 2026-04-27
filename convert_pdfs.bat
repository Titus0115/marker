@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

REM 检查参数
if "%~1"=="" (
    echo 用法: %0 ^<输入目录^> [输出目录]
    echo 示例: %0 "D:\PDFs" "D:\Markdowns"
    echo 如果未指定输出目录，默认为输入目录下的 markdown 文件夹
    exit /b 1
)

set "INPUT_DIR=%~1"

REM 检查输入目录是否存在
if not exist "%INPUT_DIR%" (
    echo 错误: 输入目录不存在: %INPUT_DIR%
    exit /b 1
)

REM 设置输出目录
if "%~2"=="" (
    set "OUTPUT_DIR=%INPUT_DIR%\markdown"
) else (
    set "OUTPUT_DIR=%~2"
)

REM 创建输出目录
if not exist "%OUTPUT_DIR%" (
    mkdir "%OUTPUT_DIR%"
)

echo ============================================
echo PDF 转 Markdown 脚本
echo ============================================
echo 输入目录: %INPUT_DIR%
echo 输出目录: %OUTPUT_DIR%
echo.

REM 检查是否有 PDF 文件
set "PDF_COUNT=0"
for %%f in ("%INPUT_DIR%\*.pdf") do (
    set /a PDF_COUNT+=1
)

if %PDF_COUNT% equ 0 (
    echo 警告: 输入目录中没有找到 PDF 文件
    exit /b 0
)

echo 找到 %PDF_COUNT% 个 PDF 文件
echo 开始转换...
echo.

REM 检查 conda 是否可用
where conda >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到 conda 命令，请确保 conda 已安装并添加到 PATH
    exit /b 1
)

REM 使用 conda run 在 marker 环境中执行转换
echo 正在激活 conda 环境并执行转换...
echo.

REM 执行转换命令，只输出 markdown 格式
conda run -n marker --no-capture-output marker "%INPUT_DIR%" --output_dir "%OUTPUT_DIR%" --output_format markdown

if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo 转换完成！
    echo 输出目录: %OUTPUT_DIR%
    echo ============================================
) else (
    echo.
    echo ============================================
    echo 转换过程中出现错误
    echo ============================================
    exit /b 1
)

endlocal
