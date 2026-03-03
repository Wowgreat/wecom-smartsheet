#!/bin/bash
# 发布到 PyPI 的自动化脚本

set -e  # 遇到错误立即退出

echo "========================================"
echo "WeCom SmartSheet - PyPI 发布脚本"
echo "========================================"
echo

# 1. 运行测试
echo "[1/6] 运行测试..."
pytest tests/ -v
echo "测试通过!"
echo

# 2. 清理旧的构建文件
echo "[2/6] 清理旧的构建文件..."
rm -rf build/ dist/ src/*.egg-info
echo "清理完成!"
echo

# 3. 构建包
echo "[3/6] 构建包..."
python -m build
echo "构建完成!"
echo

# 4. 检查包
echo "[4/6] 检查包..."
twine check dist/*
echo "检查通过!"
echo

# 5. 询问发布目标
echo "[5/6] 选择发布目标:"
echo "  1. 测试环境 (test.pypi.org)"
echo "  2. 正式环境 (pypi.org)"
echo "  3. 取消"
echo
read -p "请选择 (1/2/3): " choice

case $choice in
    1)
        echo
        echo "上传到测试环境..."
        twine upload --repository testpypi dist/*
        echo
        echo "========================================"
        echo "上传成功!"
        echo "测试安装命令:"
        echo "pip install --index-url https://test.pypi.org/simple/ wecom-smartsheet"
        echo "========================================"
        ;;
    2)
        echo
        read -p "警告: 即将上传到正式环境! 确认上传? (yes/no): " confirm
        if [ "$confirm" = "yes" ]; then
            echo
            echo "上传到正式环境..."
            twine upload dist/*
            echo
            echo "========================================"
            echo "上传成功!"
            echo "安装命令:"
            echo "pip install wecom-smartsheet"
            echo "查看包页面:"
            echo "https://pypi.org/project/wecom-smartsheet/"
            echo "========================================"
        else
            echo "已取消上传"
        fi
        ;;
    *)
        echo "已取消"
        ;;
esac

echo
