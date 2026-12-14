# 买前调研笔记统一规范 v3（真机实拍图 × 一页一款深评 × 防限流 9 图版）

每个品类存放在独立目录 `notes/<slug>/` 中，制作成真正能直接发布到**小红书（9 图黄金结构）**和**微信公众号（图文并茂长评）**的买前调研笔记。

## 1. 三大核心铁律（缺一不可！）

### 铁律 1：每款具体型号必须配有「真实实物产品图」（绝不用泛泛插画糊弄！）
- 为本品类的 **6 款具体代表型号**，分别通过 `scripts/fetch-product-image.py` 搜索并下载**该牌子该具体型号的真实产品图片**，保存到 `notes/<slug>/images/products/model-1.jpg`（或 `.png`）~ `model-6.jpg`。
- **选图硬标准（必须用 `read_file` 逐张验图！）**：
  1. **必须是该具体品牌与型号的真实实物图/官方白底棚拍图**（优先英文官方型号词或“品牌 型号 白底/官图”检索，海外官网/品牌 CDN 棚拍图最干净）；
  2. **严禁选用带巨幅促销牛皮癣文字（如“3期免息”“限量加赠”“直降XXX”）或带平台大水印（如“什么值得买”角标）的脏图**；
  3. 下载完候选图后，务必用 `read_file` 查看并挑出最干净、最准确、清晰度高（≥320px）的 1 张复制到 `images/products/model-<n>.jpg/png`，然后**务必删除临时 `_candidates/` 目录**！
- **图 1 封面卡（`01-cover.png`）**使用 `.mosaic-6` 将 6 款真机实拍图拼成 3×2 精致实拍拼图封面；**图 3~8（`03-model-1.png` ~ `08-model-6.png`）**每页专注展示 **1 款具体型号的真机实拍图 + 完整硬参数 + 详细特点 + 中肯正反评价**！

### 铁律 2：全部文字采用「小红书安全品牌代称/缩写」，规避平台广告限流风险
- 所有卡片 HTML/PNG、`xiaohongshu.md`（标题、正文、中性话题标签）、`wechat.md`、`wechat.html` 的文字部分，**严禁直呼完整品牌中文/英文注册商标全称**，全部使用读者 1 秒看懂的**圈内通用缩写/谐音/代称 + 真实型号代码**（如 `迪家(DKN) MH500`、`戴家(DS) V12 Detect Slim`、`U家 470077 无缝羽绒`、`博家(BL) MQ7035X`、`法系S家(Stb) 24cm黑珐琅`、`W家 CTL-672`、`鸟家(始祖n) Beta` 等）。
- 话题标签只用中性品类/避坑词（如 `#冲锋衣选购` `#买前调研` `#理性消费`），绝不带品牌词。

### 铁律 3：单款介绍必须「参数准确、特点鲜明、评价中肯详细」
- 因为每一款独占整整 1 张 `1080×1440` 大卡（`03-model-1` ~ `08-model-6`），**必须把参数和评价写透、写细、写实在**：
  1. **结构化硬参数网格（`.param-grid` / `.param-grid-3`，4~6 项实测核心参数）**：具体材质、规格重量、国标/性能实测数值、关键结构配置、参考价；
  2. **产品核心特点（`.feature-box`）**：一针见血讲清它跟同价位别人差在哪、技术/工艺亮点是什么；
  3. **中肯客观评价（`.verdict-grid`：左边 2~3 条真实口碑夸点 + 右边 2~3 条高频差评/真实短板）**：绝不吹捧，每款必写明明显短板；
  4. **一句话决策栏（`.decision-bar`）**：明确写清 `适合买` 与 `劝退谁`。

## 2. 目录结构（9 张 1080×1440 成品卡 + 6 张真机原图 + 双平台直发文档）

```text
notes/<slug>/
├── README.md                  # GitHub 单页索引：一句话结论 + 9张成品卡预览 + 直达链接
├── xiaohongshu.md             # 小红书 9 图直发版：3个备选标题 + 9图顺序说明 + ≤1000字干货正文 + 中性标签
├── wechat.md                  # 微信公众号图文直发版（Markdown）：挑选攻略 + 6款具体型号真机图文逐款深度长评 + 避坑总结
├── wechat.html                # 微信公众号一键复制富文本版（全内联样式 + GitHub Raw 图床）
├── cards/                     # 9张 3:4 卡片 HTML 源文件（引入 ../../../templates/card-base.css）
│   ├── 01-cover.html          # 图1：封面（6款真机实拍 3×2 拼图 + 吸睛大标题 + 一句话结论）
│   ├── 02-guide.html          # 图2：买前怎么挑（看哪些材质/国标/关键参数 + 避坑红线）
│   ├── 03-model-1.html        # 图3：单款深评 1/6（真机图 + 参数格 + 特点 + 中肯优缺点 + 适配/劝退）
│   ├── 04-model-2.html        # 图4：单款深评 2/6
│   ├── 05-model-3.html        # 图5：单款深评 3/6
│   ├── 06-model-4.html        # 图6：单款深评 4/6
│   ├── 07-model-5.html        # 图7：单款深评 5/6
│   ├── 08-model-6.html        # 图8：单款深评 6/6
│   └── 09-summary.html        # 图9：6款横向参数速查表 + 按预算/场景抄作业 + 下单验货清单
└── images/
    ├── products/              # 6款具体型号干净真机实拍原图（供封面、单款卡及公众号正文引用）
    │   ├── model-1.jpg        # （可为 .jpg 或 .png）
    │   ├── model-2.jpg
    │   ├── model-3.jpg
    │   ├── model-4.jpg
    │   ├── model-5.jpg
    │   └── model-6.jpg
    ├── 01-cover.png           # 9张 1080×1440 小红书成品图
    ├── 02-guide.png
    ├── 03-model-1.png
    ├── 04-model-2.png
    ├── 05-model-3.png
    ├── 06-model-4.png
    ├── 07-model-5.png
    ├── 08-model-6.png
    └── 09-summary.png
```

> 从旧版升级时，务必清理旧版残留文件（`hero.png`、`02-params.*`、`03-models-a.*`、`04-models-b.*`、`05-compare.*`、`06-checklist.*`、`03-picks.*`、`04-checklist.*` 及临时 `_candidates/`），保持目录完全干净符合 v3！

## 3. 执行与视觉验收流程

1. **抓取并验收 6 张真机实拍图**：
   ```powershell
   python scripts/fetch-product-image.py search "<品牌 型号 official product>" --out "notes/<slug>/_candidates/m1" --count 4
   ```
   用 `read_file` 查看候选图，挑出最干净、最准确（无大段广告字、无“什么值得买”等水印）的真机图复制到 `notes/<slug>/images/products/model-1.jpg`（或 `.png`）。6 款全部挑完后删掉 `_candidates/`。
2. **编写 9 张 HTML 卡片并渲染**：
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/render-cards.ps1 -NoteDir "notes/<slug>"
   ```
   渲染后**务必用 `read_file` 逐张检查全部 9 张 PNG**，确认：真机图片清晰完整不裁切、文字绝无溢出贴底、排版呼吸感好、文字中零完整品牌全称漏网。
3. **更新双平台文稿并生成公众号 HTML**：
   - `wechat.md` 中务必插入全部 9 张成品卡（尤其在每一款型号的深度评测小节顶部直接贴 `./images/03-model-1.png` ~ `./images/08-model-6.png`，并在文首/文末贴 `01-cover.png`、`02-guide.png`、`09-summary.png`）。
   - 运行 `python scripts/md-to-wechat-html.py notes/<slug>`。
4. **运行审计并互斥锁提交推送**：
   ```powershell
   python scripts/audit-notes.py --only <slug>
   powershell -ExecutionPolicy Bypass -File scripts/commit-note.ps1 -NoteDir "notes/<slug>" -Message "docs(<slug>): upgrade to v3 with real per-model product photos and 9-card deep reviews"
   ```
