# gitplay

把 GitHub 装进桌面窗口。

桌面端就是一个 Tauri 壳，窗口里加载的是 github.com 本身 —— 登录、搜索、仓库页、
Issues 全是 GitHub 自己的网页。没有自绘界面，所以不会和网页版对不上，GitHub 改版
也不用我们跟。

## 依赖

- Rust 1.77+
- Linux 需要 WebKit2GTK 开发包：

  ```bash
  sudo apt install libwebkit2gtk-4.1-dev build-essential curl wget file \
    libxdo-dev libssl-dev libayatana-appindicator3-dev librsvg2-dev
  ```

## 运行

```bash
cd src-tauri
cargo run
```

窗口默认打开 <https://github.com>。起始页在 `src-tauri/tauri.conf.json` 的
`app.windows[0].url`，可以改成任意页面（比如你的仓库列表）。

## 打包

```bash
cargo install tauri-cli --version "^2"
cd src-tauri && cargo tauri build
```

产物在 `src-tauri/target/release/bundle/`。

## 目录结构

```
src-tauri/          # Tauri 窗口
├── tauri.conf.json   # 标题、尺寸、起始 URL、打包配置
├── Cargo.toml
├── src/main.rs       # 入口：启动窗口
├── capabilities/     # Tauri 权限（只开了 core:default）
└── icons/            # 应用图标
web/index.html      # Tauri 要求的前端占位；窗口用外部 URL，不加载它
.github/workflows/  # CI：装 WebKit2GTK 开发包后 cargo build
```

## 测试

没有单元测试 —— 这是薄壳，逻辑都在 GitHub 的网页里。CI 只验证能编译。
