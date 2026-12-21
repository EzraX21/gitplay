# gitplay

把 GitHub 装进桌面窗口：桌面端用 Tauri 直接打开 github.com，**不自建界面**；
另附一个 `gitplay` 命令行，用于在终端里看账号、列仓库、建仓库。

## 桌面端

窗口里就是 github.com 本身 —— 登录、搜索、仓库页、Issues 全是 GitHub 自己的
网页，所以永远和网页版一致。没有自绘 UI，也就没有"和 GitHub 对不上"的问题。

### 依赖

- Rust 1.77+
- Linux 还需要 WebKit2GTK 的开发包：

  ```bash
  sudo apt install libwebkit2gtk-4.1-dev build-essential curl wget file \
    libxdo-dev libssl-dev libayatana-appindicator3-dev librsvg2-dev
  ```

### 运行 / 打包

```bash
cd src-tauri
cargo run            # 开发运行
cargo tauri build    # 打包（需要 tauri-cli）
```

窗口默认打开 <https://github.com>，可以在 `src-tauri/tauri.conf.json` 的
`app.windows[0].url` 改成任意起始页（比如你的仓库列表）。

## 命令行

命令行仍然使用 GitHub 的 Device Flow 登录，令牌存系统钥匙串。

```bash
uv sync
export GITPLAY_GITHUB_CLIENT_ID=Iv23li...

gitplay whoami
gitplay repos --visibility private --limit 10
gitplay repo owner/name
gitplay create my-repo --private
gitplay logout
```

client id 也可以直接写在 `src/gitplay/api/settings.py` 里。

## 目录结构

```
src-tauri/          # 桌面壳：Tauri 窗口，直接加载 github.com
├── tauri.conf.json   # 窗口标题、尺寸、起始 URL
├── src/main.rs       # Tauri 入口
└── icons/            # 应用图标
web/                # Tauri 需要的占位前端（窗口用外部 URL，不加载它）
src/gitplay/        # Python 命令行与 GitHub API 客户端
└── api/
    ├── auth.py        Device Flow、刷新令牌、取消
    ├── cli.py         argparse 命令行（`gitplay` 命令）
    ├── client.py      GitPlay 客户端：资料、仓库、创建
    ├── entities.py    RepoFilter、UserProfile、RepoSummary
    ├── errors.py      异常体系
    ├── models.py      StoredToken、DeviceCode
    ├── settings.py    端点地址、client id
    └── storage.py     令牌存入系统钥匙串
```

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
uv run basedpyright
```

`pre-commit install` 会把 ruff 的检查挂到每次提交前。
