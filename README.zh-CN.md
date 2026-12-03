# Travel Companion Agent · 旅行搭子

[English](README.md) · 简体中文 · [版本下载](https://github.com/RilaUp/travel-companion-agent/releases)

**出发前一起做计划，到了当地帮你看懂城市、走好今天。**

第一次去一座城市，最难的往往不是找到景点，而是**不知道还有什么值得看、怎么排才顺路，以及临时有变该舍掉哪一站**。给 Travel Companion 一个城市、几个日期，或你手上已有的预约。它会先给你一段城市导览，只问会改变计划的问题，也会主动提出你可能没想到的体验。一起选完，再把计划变成一份手机上好读、可以保存在本地的旅行手册。

## 什么情况下用得上？

| 你遇到的情况 | Travel Companion 怎么帮你 |
| --- | --- |
| **“想在千叶玩十天，要不要加一个城市？”** | 不急着排景点。先介绍千叶，再比较老街、海岸和东京加游这几种走法，让你知道自己在选什么。[看一段示例对话](examples/chiba-intake.md)。 |
| **“博物馆和演出都订了，中间怎么排？”** | 先守住预约，再解释为什么 A → B → C 顺路。给交通、吃饭和休息留时间，把沿途可逛可吃的写成备选。 |
| **“人已经到了，今天下雨怎么办？”** | 保住下一项固定预约，帮你换一条能走的路线，并指出手册、地图、日历里哪些地方需要一起更新。 |
| **“入境被问行程，到了景点又要找票。”** | 搭配独立的 [Mobile Travel Wallet](https://github.com/RilaUp/mobile-travel-wallet)，**同一份私有 PDF** 可以在入境被问到时展示行程，现场再翻到当天的原始票券。不替代入境证件或必须在发行方 App 里出示的票。 |

## V1 交付什么？

- **一段规划对话，一位城市向导。** 先讲城市怎么发展、几个区怎么理解。每天再给你一条故事线：为什么这样走、到每一站看什么、累了先删哪里。展览、演出、市集和餐厅是可选项，不是把一天继续塞满。
- **一份手机好读的 HTML 旅行手册。** 包含城市导览、每日安排、固定预约、沿途备选、Google Maps 导航、行前待办和可带回对话的反馈记录。文件存在哪里由你决定。
- **地图、日历、票据按需交付。** Skill 内含实测的 Google Drive → 私有 My Maps 导入流程，以及把 A/B 备选分别写入日历的操作规范。写入账号需要你的授权和可用的登录环境；纯 HTML 生成器不会自己同步。票据 PDF 由独立的 Wallet Skill 生成。

V1 是可复用的 Agent Skill 和本地生成器，不是独立上线的聊天应用，也不自动订票或在后台盯行程。生成器能检查你填入的时间和缓冲，不能代替当天的交通和营业核查；导航及外部资料需要联网。

## 怎么用？

**用 Codex 规划。** 下载或克隆项目，用 Codex 打开项目目录，发送：

> 使用 $travel-companion。我想去日本千叶十天，也可以加一个城市。先给我一个城市概览，主动提几个我可能没想到的玩法，再问我会影响规划的问题。

建议每趟旅程开一个对话。客户端支持的话可以置顶，方便回来接着聊；置顶本身不会自动开始。如果用其他兼容 Agent Skills 的工具，请安装[完整的 travel-companion Skill 目录](.agents/skills/travel-companion/SKILL.md)，而不是单独复制入口 Markdown。

**不装 Agent，先看手册。** 从 [V1 发布页](https://github.com/RilaUp/travel-companion-agent/releases/tag/v1.0.0) 下载合成示例 HTML，用浏览器打开。也可以用 Python 3.10+（系统需有 IANA 时区数据）在项目根目录生成：

```bash
python3 .agents/skills/travel-companion/scripts/travel_companion.py review examples/city-weekend.json
python3 .agents/skills/travel-companion/scripts/travel_companion.py build examples/city-weekend.json --output dist/handbook.html
```

打开 `dist/handbook.html`。示例用真实地点，但日期、预约和行程安排均为虚构。做自己的行程时，从[空白模板](.agents/skills/travel-companion/assets/trip-template.json)开始，把数据放进 Git 忽略的 `trips/` 目录。不要提交真实票据、预约或私有地图链接。

## 一起改得更好

可以从[产品范围和路线图](docs/product.md)或[输入格式](.agents/skills/travel-companion/references/trip-format.md)开始。提出修改前运行 `python3 -m unittest discover -s tests -v`；反馈时说说是哪一步旅行决策最费劲，用虚构数据复现即可。

[MIT 许可证](LICENSE)
