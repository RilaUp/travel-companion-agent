# Travel Companion Agent · 旅行搭子

[English](README.md) · 简体中文 · [版本下载](https://github.com/RilaUp/travel-companion-agent/releases)

**从一个旅行想法，到一份在手机上能照着走的行程。**

Travel Companion 是给自助旅行的人用的。你不必先列好景点，也不必从零开始：一个想去的城市、已经定好的住宿，或买好的几张票，都可以是起点。它先帮你弄懂这座城市，再和你排出走得完的每一天，最后把到了现场要打开的东西准备好。

## 从规划到旅途中，它怎么帮你？

1. **规划：先认识城市，再决定怎么玩。** 先看这座城市的历史、各区的关系和当地人怎么生活，再比较几种走法：历史建筑、博物馆、街区日常，或当季节日。选出你真的想去的，把已订票和必去点固定下来，再看营业时间、节日、交通、吃饭和休息，把合适的选项放进日程。拿不准就留 A/B，两条线共用的预约只排一次。
2. **出发前：知道要准备什么，也知道到现场看什么。** 给你一份有优先级和截止时间的清单，包括证件待确认项、机场接驳、交通 App 和支付。向导跟着日程走：博物馆只有一小时重点看什么、走到哪栋建筑该抬头看哪一处，以及它为什么会出现在这个街区。
3. **旅途中：打开今天就知道下一步。** 在手机上看当天行程、打开导航、找原始票券。下雨、闭馆或想少走路时，告诉 Agent，它会先保住下一项固定预约，再改受影响的那天。交付后逐项说明哪些更新已核实，哪些还待操作。

## 最后交给你什么？

| 交付 | 你什么时候会用到 |
| --- | --- |
| **手机旅行网站** | 睡前看明天的路线和故事，出门前查待办，到景点前看重点。有可用链接时，从当天页面打开地图、日历和票据。默认生成本地 HTML，是否私有托管由你决定。 |
| **Google Maps / My Maps** | 从当前一站打开导航；在授权的私有 My Maps 上按日期看路线顺序、必去点以及沿途备选。点位和实走导航是两回事。 |
| **Google Calendar** | 在手机日历里看到每天的固定时间。A / B 分成两个暂定事件，共同的预约只保留一次。 |
| **同一份私有 PDF** | 入境被问行程时直接展示；景点验票时翻到当天的原始票券。由独立的 [Mobile Travel Wallet](https://github.com/RilaUp/mobile-travel-wallet) 生成，不替代入境证件或发行方 App 专用票。 |

**网站、地图和日历跟着同一份已确认行程走。** 改一天时，从同一个行程数据重新生成本地交付；能写入的线上交付再按当天同步。PDF 只在其中的行程摘要或票据依据受影响时复核更新。

**当前可用：** 对话 Skill、手机 HTML 手册、每日地图交付文件和日历 ICS，以及线上写入与验收流程。Agent 有授权、日历工具和可用的登录浏览器时，可以实际去写并回读；单独运行生成器不会自动写进 Google，也不会生成票据 PDF。暂不包含代订或旅后复盘。

## 怎么开始？

**跟 Agent 一起规划。** 用 Codex 打开这个项目（或在兼容的工具里安装各 Skill 目录），输入：

> 使用 $travel-companion。我已经定了一个城市和几晚住宿，有一张博物馆票。先介绍这座城市和几种探索方向；保留已买的票，再帮我排每天、做行前清单。最后我要手机网站、地图、日历和票据 PDF。

每趟旅程可以用一个独立对话；置顶方便接着聊，但不会自动开始。也可以先看[千叶开场示例](examples/chiba-intake.md)。

**不装 Agent，试示例。** 从[发布页](https://github.com/RilaUp/travel-companion-agent/releases/latest)下载并解压示例包，打开 `handbook.html`。也可以从项目根目录运行以下命令，需要 Python 3.10+ 和 IANA 时区数据：

```bash
python3 .agents/skills/travel-companion/scripts/sync_trip_outputs.py examples/city-weekend.json --output-dir dist/demo
```

用浏览器打开 `dist/demo/current/handbook.html`。示例地点是真实的，日期和预约是虚构的。试着改一个景点、保留它的 ID，再生成一次，看变更记录涉及哪一天。实际行程放到 Git 忽略的 `trips/` 目录，不提交真实票据或私有链接。

## 一个总入口，三个可以单独打磨的 Skill

- [Travel Companion 总入口](.agents/skills/travel-companion/SKILL.md)：串起规划、出发前和旅途中调整。
- [城市向导](.agents/skills/travel-city-guide/SKILL.md)：城市概览、街区示意、建筑、历史、博物馆和现场导读。
- [路线编排与行前准备](.agents/skills/travel-itinerary-planner/SKILL.md)：保护预约、编排顺路的日程、A/B 备选和待办。
- [交付](.agents/skills/travel-delivery/SKILL.md)：网站、My Maps、日历和私有 PDF，各自确认落地。

[产品复审与边界](docs/journey-review.md) · [行程数据格式](.agents/skills/travel-companion/references/trip-format.md) · [MIT 许可证](LICENSE)
