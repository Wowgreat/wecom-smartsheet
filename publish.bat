@echo off
REM 发布到 PyPI 的自动化脚本

echo ========================================
echo WeCom SmartSheet - PyPI 发布脚本
echo ========================================
echo.

REM 1. 运行测试
echo [1/6] 运行测试...
pytest tests/ -v
if %errorlevel% neq 0 (
    echo 错误: 测试失败，请修复后再发布
    pause
    exit /b 1
)
echo 测试通过!
echo.

REM 2. 清理旧的构建文件
echo [2/6] 清理旧的构建文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist src\wecom_smartsheet.egg-info rmdir /s /q src\wecom_smartsheet.egg-info
echo 清理完成!
echo.

REM 3. 构建包
echo [3/6] 构建包...
python -m build
if %errorlevel% neq 0 (
    echo 错误: 构建失败
    pause
    exit /b 1
)
echo 构建完成!
echo.

REM 4. 检查包
echo [4/6] 检查包...
twine check dist/*
if %errorlevel% neq 0 (
    echo 错误: 包检查失败
    pause
    exit /b 1
)
echo 检查通过!
echo.

REM 5. 询问发布目标
echo [5/6] 选择发布目标:
echo   1. 测试环境 (test.pypi.org)
echo   2. 正式环境 (pypi.org)
echo   3. 取消
echo.
set /p choice="请选择 (1/2/3): "

if "%choice%"=="1" (
    echo.
    echo 上传到测试环境...
    twine upload --repository testpypi dist/*
    if %errorlevel% neq 0 (
        echo 错误: 上传失败
        pause
        exit /b 1
    )
    echo.
    echo ========================================
    echo 上传成功!
    echo 测试安装命令:
    echo pip install --index-url https://test.pypi.org/simple/ wecom-smartsheet
    echo ========================================
) else if "%choice%"=="2" (
    echo.
    echo 警告: 即将上传到正式环境!
    set /p confirm="确认上传? (yes/no): "
    if /i "%confirm%"=="yes" (
        echo.
        echo 上传到正式环境...
        twine upload dist/*
        if %errorlevel% neq 0 (
            echo 错误: 上传失败
            pause
            exit /b 1
        )
        echo.
        echo ========================================
        echo 上传成功!
        echo 安装命令:
        echo pip install wecom-smartsheet
        echo 查看包页面:
        echo https://pypi.org/project/wecom-smartsheet/
        echo ========================================
    ) else (
        echo 已取消上传
    )
) else (
    echo 已取消
)

echo.
pause
