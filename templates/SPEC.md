# 买前调研笔记统一规范 v2（小红书 & 微信公众号防限流直发版）

每个品类严格存放在独立目录 `notes/<slug>/` 中，包含可直接发布到**小红书**与**微信公众号**的完整图文资产。

## 1. 两大核心硬性要求（极其重要！）

### 要求 A：所有品牌必须使用「小红书安全代称 / 缩写」，彻底规避广告与限流风险！
- **严禁在所有卡片 PNG、`xiaohongshu.md`（含标题、正文、话题标签）、`wechat.md`、`wechat.html` 中直接写出完整品牌注册商标全称**（如严禁直呼“戴森”“波司登”“迪卡侬”“博朗”“斯凯奇”“花王”“优衣库”“追觅”“小米/米家”“始祖鸟”“Wacom”“Staub”“Le Creuset”等）。
- **必须使用圈内通用、读者一眼秒懂的缩写 / 谐音 / 代称 + 真实型号代码**！
  - ✅ 正确示范：
    - `戴家(DS) V12 Detect Slim`、`追m Z20 Station`、`友w V300`、`粗粮家 3代基站版`、`松家 MC-CL系列`
    - `迪家(DKN) 500伸缩款`、`K家 三角自锁款`、`京z 升级款`、`蓝b C966S`
    - `U家 高级轻型无缝款`、`黑b F8522`、`君y 极地鹅绒`、`波家(BSD) 极寒系列`、`北家(TNF) 1996`、`大鹅 远征款`
    - `博家(BL) MQ5235 / MQ7035X`、`德系B家(BS) 1000W`、`瑞士BMX M200`
    - `法系S家(Stb) 24cm黑珐琅`、`LC家 22cm白珐琅`、`美系L家(Ldg) L8SK3生铁锅`、`日系V锅 22cm`
    - `W家 CTL-672 / PTK670`、`绘w Inspiroy 2 M`、`XP家 Deco 01 V3`、`高m M6`
    - `鸟家(始祖n) Beta`、`巴家(Pata) Torrentshell 3L`、`凯家(KLS) MONT-X`、`小鹰(Os) 暴风30`、`格家(Grg) 祖鲁30`
    - `花家(HW) Quickle`、`3家(SG)`、`佳b手`、`妙j`、`美l雅`、`宜j(蓝黄家)`、`M家(极简日系)`
    - `V家(VFF) KSO EVO / V-Alpha`、`斯家(SKQ) Slip-ins`、`钩子家 Go FlyEase`、`A家(亚s士)`
    - `美家(MD)`、`九家(JY)`、`苏家(SBE)`、`飞家(FLP)`、`泰家(TM) 栗子C3S`、`1Z家 K-Ultra`、`C40(司令g)`
    - `果家(AP) Pro 2`、`大法家(SN) XM5`、`B家(Bs) QC Ultra`、`菊厂(HW) FreeBuds Pro`、`酷家(CT) 10号`、`A家(Ank)`、`绿l`、`倍s`
    - `明家(BQ) ScreenBar Halo`、`保y 金豪E2`、`西h C300`、`黑b调 E3`、`赫m Aeron`、`狼z F75`、`K家(KC) Q1`
  - ❌ 禁止示范：
    - 禁止写成完全看不懂的“品牌A、品牌B、某大牌”（读者不知道你在评谁）；
    - 禁止直接写完整品牌名触发平台“未报备商单/营销推广/侵权”限流或下架；
    - 话题标签也**不要带具体品牌词**，只用中性品类/避坑词（如 `#吸尘器选购` `#买前调研` `#理性消费` `#家电避坑`）。
- 可在文章导语/文末附一句自然说明：“为规避平台广告误判，文中品牌均用圈内常用缩写/代称，不含任何推广，型号与参数均查自公开资料与真实口碑。”

### 要求 B：必须拆透「具体不同品牌 × 具体代表型号」的参数、特点与真实评价！
- **严禁把 3–4 个品牌笼统揉成一行敷衍带过！**
- 每个品类必须精选 **6 个具体在售代表型号**（覆盖入门/性价比/中端主力/高配标杆/特色细分），逐一写透：
  1. **品牌代称 + 具体型号 + 参考价位段**
  2. **硬核实测参数与材质配置**（具体数值、结构、国标/用料）
  3. **核心特点 / 差异化优势**（它为什么有人买？跟同价位别人比强在哪？）
  4. **真实客观评价**（老用户/买家普遍夸什么 + 高频吐槽/真实短板是什么 + 明确适合谁、劝退谁）
- **中肯客观、必须联网核实**：绝不编造参数与型号，绝不使用“闭眼冲”“天花板”“全网第一”等营销话术。

## 2. 目录结构（6 张 3:4 高清卡片 + 双平台直发文档）

```text
notes/<slug>/
├── README.md                  # GitHub 单页索引：一句话结论 + 6张卡片预览 + 各版本直达链接
├── xiaohongshu.md             # 小红书直发版：3个备选标题 + 6图顺序预览 + ≤1000字干货正文（全代称+具体型号评析） + 中性话题标签
├── wechat.md                  # 微信公众号直发版（Markdown）：深度参数拆解 + 6大具体型号逐款实评 + 避坑与抄作业指南
├── wechat.html                # 微信公众号一键复制富文本版（运行 scripts/md-to-wechat-html.py 自动生成）
├── cards/                     # 6张 3:4 卡片 HTML 源文件（引入 ../../../templates/card-base.css）
│   ├── 01-cover.html          # 图1：封面卡（嵌入 ../images/hero.png + 痛点标题 + 核心结论）
│   ├── 02-params.html         # 图2：材质与核心参数拆解卡（看什么参数/国标/及格线/避坑话术）
│   ├── 03-models-a.html       # 图3：具体型号逐款实评（上）—— 3个入门/高性价比代表型号（使用 .model-card，含参数+特点+优缺点评价）
│   ├── 04-models-b.html       # 图4：具体型号逐款实评（下）—— 3个中高端/标杆代表型号（使用 .model-card，含参数+特点+优缺点评价）
│   ├── 05-compare.html        # 图5：6款代表型号横向参数速查表 + 高频差评避坑汇总
│   └── 06-checklist.html      # 图6：怎么挑总结（按预算/场景抄作业 + 下单前核验清单）
└── images/                    # 成品配图（可直接上传小红书，6张 1080×1440 PNG + hero.png）
    ├── hero.png
    ├── 01-cover.png
    ├── 02-params.png
    ├── 03-models-a.png
    ├── 04-models-b.png
    ├── 05-compare.png
    └── 06-checklist.png
```

> 若从旧版 4 卡结构升级，请务必删除残留的旧文件 `cards/03-picks.html`、`cards/04-checklist.html`、`images/03-picks.png`、`images/04-checklist.png`，确保目录干净只有上述 6 张新卡！

## 3. 配图与视觉自检标准

1. **主图 `images/hero.png`**：若目录已有优质 `hero.png` 可直接沿用；否则用 `image-generator` subagent 生成一张干净、写实、无文字、无品牌 Logo、无水印的暖调静物/结构展示图（4:3）。
2. **6 张卡片排版**：全部使用 `../../../templates/card-base.css`，`03-models-a.html` 与 `04-models-b.html` 使用 `.model-card` 展示 3 款具体型号（每款包含 `.model-head` 名称+价位、`.model-specs` 参数条、`.model-meta` 特点/优/槽/适合人群），控制文字量保证在 `540×720` 画布内完全不溢出、不裁切、不贴底边。
3. **渲染与视觉自检（必须执行）**：
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/render-cards.ps1 -NoteDir "notes/<slug>"
   ```
   渲染后**务必使用 `read_file` 逐张检查全部 6 张 PNG**（确认无文字溢出、无单字孤行影响美观、无完整品牌全称漏网）。

## 4. 微信公众号 HTML 生成

写完 `notes/<slug>/wechat.md`（正文内嵌入全部 6 张 `./images/01-cover.png` ~ `./images/06-checklist.png`）后运行：

```powershell
python scripts/md-to-wechat-html.py notes/<slug>
```

## 5. Git 并发安全提交规范

1. **只修改自己的目录 `notes/<slug>/`**，绝不修改根目录 `README.md` 或其他品类的目录。
2. 全部自检完毕后，运行互斥锁脚本提交并推送：
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/commit-note.ps1 -NoteDir "notes/<slug>" -Message "docs(<slug>): upgrade <中文品名> note with ad-safe brand aliases and per-model reviews"
   ```
