# 作业三 · 罗智高数字媒体艺术作品集（NOCTURNE 展厅）

> 用代码作画、以交互叙事，探索生成视觉与实验性游戏的边界。

## 在线访问

- **进入展厅**：https://lzgdragon.github.io/-ip-03-portfolio/

## 作品一览
展厅内可直接运行三件作品：
1. ORDRE · 秩序构成（p5.js 静态）
2. DYNAMIC COMPOSITION · 动态几何构成（p5.js 动态）
3. THE MOSSBOUND TRIAL · 苔缚试炼（20 关可玩游戏）

## 技术框架
原生 HTML / CSS / JavaScript + Canvas 2D + p5.js，含自定义光标、实时生成艺术画布、IntersectionObserver 懒加载与站内全屏作品查看器。

## 目录结构
```
.
├── index.html                          # 展厅入口（自动跳转）
└── 罗智高-数字媒体艺术作品集/
    ├── index.html / styles.css / main.js / cursor.js
    └── works/
        ├── static/                     # 作品 01
        ├── dynamic/                    # 作品 02
        └── mossbound/                  # 作品 03（含完整 assets）
```

## 运行方法
点击上方在线链接即可；或本地执行 `python -m http.server 8080` 后打开 `罗智高-数字媒体艺术作品集/index.html`。
