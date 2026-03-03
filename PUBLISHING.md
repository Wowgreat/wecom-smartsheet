# 发布到 PyPI 指南

本文档说明如何将 wecom-smartsheet 包发布到 PyPI。

## 准备工作

### 1. 安装构建工具

```bash
pip install --upgrade build twine
```

### 2. 注册 PyPI 账号

- 正式环境：https://pypi.org/account/register/
- 测试环境：https://test.pypi.org/account/register/

### 3. 配置 API Token（推荐）

在 PyPI 账号设置中创建 API Token，然后创建 `~/.pypirc` 文件：

```ini
[pypi]
username = __token__
password = pypi-AgEIcHlwaS5vcmc...  # 你的 API Token

[testpypi]
username = __token__
password = pypi-AgENdGVzdC5weXBpLm9yZw...  # 测试环境的 API Token
```

## 发布步骤

### 1. 清理旧的构建文件

```bash
# Windows
rmdir /s /q build dist
del /q src\wecom_smartsheet.egg-info

# Linux/Mac
rm -rf build/ dist/ src/*.egg-info
```

### 2. 更新版本号

编辑 `pyproject.toml`，更新 `version` 字段：

```toml
[project]
version = "0.2.0"  # 更新版本号
```

### 3. 构建包

```bash
python -m build
```

这会在 `dist/` 目录下生成两个文件：
- `wecom_smartsheet-0.2.0-py3-none-any.whl`
- `wecom_smartsheet-0.2.0.tar.gz`

### 4. 检查包

```bash
twine check dist/*
```

确保输出显示 `PASSED`。

### 5. 上传到测试环境（可选但推荐）

```bash
twine upload --repository testpypi dist/*
```

然后测试安装：

```bash
pip install --index-url https://test.pypi.org/simple/ wecom-smartsheet
```

### 6. 上传到正式环境

```bash
twine upload dist/*
```

### 7. 验证发布

访问 https://pypi.org/project/wecom-smartsheet/ 查看包页面。

测试安装：

```bash
pip install wecom-smartsheet
```

## 版本号规范

遵循语义化版本（Semantic Versioning）：

- **主版本号（Major）**: 不兼容的 API 修改
- **次版本号（Minor）**: 向下兼容的功能性新增
- **修订号（Patch）**: 向下兼容的问题修正

示例：
- `0.1.0` -> `0.2.0`: 新增写操作功能（Minor）
- `0.2.0` -> `0.2.1`: 修复 bug（Patch）
- `0.2.1` -> `1.0.0`: API 重大变更（Major）

## 发布检查清单

发布前确认：

- [ ] 所有测试通过（`pytest tests/ -v`）
- [ ] 更新了版本号
- [ ] 更新了 README.md 中的更新日志
- [ ] 清理了临时文件和测试数据
- [ ] 检查了 .gitignore 文件
- [ ] 构建包成功
- [ ] twine check 通过
- [ ] 在测试环境验证过（可选）

## 常见问题

### 1. 包名已存在

如果包名 `wecom-smartsheet` 已被占用，需要修改 `pyproject.toml` 中的 `name` 字段。

### 2. 版本号冲突

不能上传相同版本号的包。每次发布必须使用新的版本号。

### 3. 认证失败

确保：
- API Token 正确配置
- `~/.pypirc` 文件格式正确
- Token 有上传权限

### 4. 文件过大

PyPI 限制单个文件最大 100MB。如果超过，需要：
- 移除不必要的文件
- 检查 MANIFEST.in 配置
- 使用 .gitignore 排除大文件

## 自动化发布（GitHub Actions）

可以创建 `.github/workflows/publish.yml` 实现自动发布：

```yaml
name: Publish to PyPI

on:
  release:
    types: [published]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install build twine
    - name: Build package
      run: python -m build
    - name: Publish to PyPI
      env:
        TWINE_USERNAME: __token__
        TWINE_PASSWORD: ${{ secrets.PYPI_API_TOKEN }}
      run: twine upload dist/*
```

## 参考资源

- [Python Packaging User Guide](https://packaging.python.org/)
- [PyPI 官方文档](https://pypi.org/help/)
- [Semantic Versioning](https://semver.org/)
