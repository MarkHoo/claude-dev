# claude.dev 文章合集（简体中文 / English）

抓取 [claude.dev](https://claude.dev) 全部文章，翻译为简体中文，保存为 Markdown，并生成一个可直接部署到 Netlify 的静态站点。站点提供简体中文与英文两种阅读模式，可随时切换。

## 内容概览

- **24 篇**文章全部抓取并翻译（原文抓取时间：2026-12）
- 两种阅读模式：简体中文在根目录，英文原文在 `en/`，页面顶部一键切换
- **82 张配图 + 38 段视频**已下载到本地 `media/`，文件名保留原站的 SHA256，可逐字节校验
- 中文 Markdown 在 `md/`，英文原文在 `md/en/`
- 静态站点在仓库根目录，`index.html` 即首页

## 目录结构

```
.
├── index.html          # 中文首页（搜索 + 分类筛选）
├── 404.html
├── en/                  # 英文阅读模式（同结构：en/index.html、en/posts/<slug>/）
├── scripts/             # 生成脚本：build.py 用 md/en 渲染 en/，render.py 是 Markdown 渲染器
├── posts/<slug>/        # 每篇文章的中文 HTML 页面
├── md/<slug>.md         # 中文 Markdown（媒体用相对路径 ../media/...）
├── md/en/<slug>.md      # 英文原文 Markdown
├── media/<slug>/        # 该文章用到的图片(png)与视频(mp4)
├── assets/              # style.css / app.js
├── netlify.toml         # Netlify 部署配置（静态发布，含缓存头）
├── sitemap.xml          # 站点地图
└── robots.txt
```

## 本地预览

```bash
python3 -m http.server 8899
# 打开 http://127.0.0.1:8899/
```

## 部署到 Netlify

**方式一：拖拽**——把整个仓库目录拖到 Netlify 的 Drop 区域即可。

**方式二：关联 Git 仓库**——Build command 留空，Publish directory 填 `.`（`netlify.toml` 里已写好）。

```bash
netlify deploy --prod --dir .
```

## 站点功能

- 简体中文 / 英文双语阅读模式，导航栏右侧一键切换，同篇文章一语言一跳转
- 全文标题/作者/摘要搜索，按 `/` 聚焦搜索框
- 分类筛选（实战手册 / 工程实践 / 智能体 / 教程 / 技能）
- 中英文页面互相声明 `hreflang`，`sitemap.xml` 收录两套地址
- 文章页自动生成目录（锚点与原站英文 id 保持一致，跨文章锚点仍然有效）
- 图片、视频全部本地化，无外链依赖；支持暗色模式

## 版权说明

文章版权归 Anthropic 及原作者所有。本仓库仅做中文翻译与离线阅读整理，仅供个人学习使用。原文地址：<https://claude.dev/>。

## 重新生成英文页面

```bash
pip install markdown
python3 scripts/build.py
```

脚本读 `md/en/*.md`，生成 `en/posts/<slug>/index.html` 与 `en/index.html`，并给中文页面补上语言切换入口。
文章列表、分类与排序沿用中文首页的顺序。
