# gitplay

用 Flet 写的 GitHub 桌面客户端，通过 GitHub 的 Device Flow 登录，图形界面和命令行两种用法。

## 环境要求

- Python 3.13+
- 一个启用了 **Device Flow** 的 GitHub App

## 安装

```bash
uv sync
export GITPLAY_GITHUB_CLIENT_ID=Iv23li...
```

client id 也可以直接写在 `src/gitplay/api/settings.py` 里。

## 运行

```bash
python -m gitplay.main
```

## 命令行

```bash
gitplay whoami
gitplay repos --visibility private --limit 10
gitplay repo owner/name
gitplay create my-repo --private
gitplay logout
```

## 目录结构

`src/gitplay/main.py` 是包内唯一留在顶层的模块，只负责建页面并交给 app 层；
其余代码都在各自的子包里。

```
src/gitplay/
├── main.py          # 入口：python -m gitplay.main
├── api/             # GitHub 客户端、鉴权、数据模型
│   ├── auth.py        Device Flow、刷新令牌、取消
│   ├── cli.py         argparse 命令行（`gitplay` 命令）
│   ├── client.py      GitPlay 客户端：资料、仓库、创建
│   ├── entities.py    RepoFilter、UserProfile、RepoSummary
│   ├── errors.py      异常体系
│   ├── models.py      StoredToken、DeviceCode
│   ├── settings.py    端点地址、client id
│   └── storage.py     令牌存入系统钥匙串
├── app/             # 路由与页面状态
│   └── state.py       AppState、登录/已登录切换
├── pages/           # 各个界面
│   ├── login.py       登录按钮与设备码弹窗
│   ├── dashboard.py   账号概览：统计、最近活动、语言分布
│   ├── repositories.py 可筛选的仓库列表
│   └── repository.py   单个仓库详情
└── ui/              # 共用的展示层
    ├── components.py  卡片、标签、列表行、语言配色
    ├── layout.py      顶栏与页面骨架
    └── theme.py       GitHub Primer 配色，明暗两套
```

## 界面素材

界面用的是 GitHub 自己的资源，不是仿制：

- **配色与尺寸**：取自 [`@primer/primitives`](https://github.com/primer/primitives) 11.10.1，
  `dist/docs/functional/themes/{light,dark}.json` 里的语义 token
- **图标**：取自 [`@primer/octicons`](https://github.com/primer/octicons) 19.43.0 的 16px SVG（MIT）
- **字体**：[Mona Sans](https://github.com/github/mona-sans) 可变字体，OFL-1.1，许可证见
  `src/gitplay/assets/fonts/MonaSans-LICENSE.txt`

字体和图标都在 `src/gitplay/assets/`，随包一起分发。

## 测试

```bash
uv run pytest
```

测试不会碰系统钥匙串：`tests/conftest.py` 用内存版替换了它，所以在无头的
CI runner 上和在有桌面的机器上跑出来是一样的。

## 代码检查

```bash
uv run ruff check .
uv run ruff format --check .
```

`pre-commit install` 会把同样的检查挂到每次提交前。
