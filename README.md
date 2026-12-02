# MeThere / 镜留官网

本地实现的中英文静态官网。主线为模型 → 两项基准评测 → 应用方向 → 数字镜像愿景 → 联系合作。英文默认；导航提供完整中文切换，研究说明独立成页。未部署、未配置 DNS，也未接入任何付费服务。

## 运行

仅需要 Python 3.9+，无第三方依赖：

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 4173 --bind 127.0.0.1 --directory dist
```

浏览器打开 `http://127.0.0.1:4173`，中文版本为 `/zh/`，评测详情为 `/research/` 和 `/zh/research/`。修改源文件后重新构建、刷新页面即可。

## 品牌与文案约定

品牌仅使用 MeThere / 镜留文字，不自行设计或使用符号 Logo、品牌图标或 favicon。示意交互使用“个体 A / B / C”，不使用“探索者”等人格分类标签。正式 Logo 待用户提供并明确授权后使用。

## 内容与样式

- `content/copy.json`：英文、简体中文文案，按语言独立维护。
- `content/metrics.json`：两项指标的数值、模型、数据集、样本、协议、对照、日期、限制、公开状态和来源链接。
- `assets/style.css`：响应式布局、设计变量；根变量包括粉紫 `#C56BA8`、深紫 `#2E1B47`、珊瑚橙 `#FF8A5B`。
- `assets/app.js`：移动导航、示意个体切换、Canvas 粒子球。切换数据是合成示意，不连接模型 API。
- `scripts/build.py`：生成可直接托管的静态 HTML、SEO 标签、站点地图和 404 页面。
- `dist/`：唯一发布目录；不包含项目原始说明、参考图或开发脚本。

不需要 Node、npm 或前端框架。没有配置 lint 工具；`scripts/check.py` 检查站内链接、锚点、指标与公开产物边界。语义 HTML、键盘焦点、折叠菜单 Escape 关闭、动态内容播报均已实现。动效响应 reduced-motion，并在离屏和页面隐藏时暂停。JavaScript 不可用时仍可阅读正文与研究数据。

macOS 可额外使用系统 WebKit 验证交互、横向溢出和截图：

```sh
swiftc -module-cache-path /private/tmp/methere-swift-cache scripts/browser-check.swift -o /private/tmp/methere-browser-check
/private/tmp/methere-browser-check 1440 1000 http://127.0.0.1:4173 /private/tmp/methere-desktop.png
/private/tmp/methere-browser-check 390 844 http://127.0.0.1:4173/zh/ /private/tmp/methere-mobile.png
```

分享封面已包含在 `assets/social-card.png`。修改后可在 macOS 运行 `swift scripts/social-card.swift assets/social-card.png` 重新生成。

## 公开内容检查

- [x] 只突出 Cross-Psych-101 与 MeThereBench，按用户确认使用现有数据。
- [x] Cross-Psych-101：46.07%，相对复现对照 39.64% 提升 16.22%，绝对提升 6.43 个百分点。
- [x] MeThereBench：40 次主动交互后 92.36%，明确为合成稳定偏好子集。
- [x] 首页突出成绩、对照与提升，保留指标名称及合成偏好标识；评测方法集中在研究页，不使用防御性免责声明或虚构论文链接。
- [x] 只介绍模型概念与用途，不公开内部结构、训练参数、题库或接口。
- [x] 应用与产品明确为研发方向/愿景，不虚构可用下载、客户、API、隐私功能或订单。
- [x] 联系入口为真实邮箱 `support@me-there.com`，无伪提交表单。
- [x] 原始内部说明及参考截图不会进入构建目录。
- [ ] 正式发布前由创始人核对实验版本、协议及数据披露许可。
- [ ] 核对正式品牌素材、产品开放状态、法律名称与适用隐私/条款；当前没有伪造法律页。
- [ ] 正式上线前确认 `me-there.com` 为 canonical 域名，并按真实托管方案配置。

本轮依项目说明只交付本地版本。对外部署需要后续明确授权。
