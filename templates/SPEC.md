# 买前调研笔记统一规范（小红书 + 微信公众号 + GitHub）

每个品类严格存放在独立目录 `notes/<slug>/` 中，包含可直接发布到**小红书**与**微信公众号**的完整图文资产。

## 1. 调研与内容原则

1. **必须先联网核实，禁止编造参数与型号**：
   - 使用网络搜索查证当前主流品类的真实国标/行标（如有，如羽绒服 GB/T 14272-2021、吸尘器吸入功率 AW 与真空度 Pa 区别等）、主流结构路线、材质差异、代表品牌/型号/大致价格区间、以及消费者真实高频差评点。
   - 参数或市场行情不确定时，明确说明范围或标注“以最新商品页实测为准”，绝不臆造。
2. **中肯客观，拒绝软广口吻**：
   - 每种路线/代表款必须**同时写优点与明显缺点/适用边界**。
   - 不使用浮夸营销词（如“闭眼冲”“天花板”“全网第一”），用理性对比和真实踩坑逻辑说话。
3. **重“怎么挑”而不是只列清单**：
   - 核心价值在于教会读者看懂**哪些材质、结构、参数真正决定体验**，哪些属于营销噱头/智商税，以及按预算和家庭场景怎么选。

## 2. 目录结构（每个品类必须齐全）

```text
notes/<slug>/
├── README.md                  # GitHub 单页索引：一句话结论 + 4张卡片预览 + 各版本直达链接
├── xiaohongshu.md             # 小红书直发版：3个备选标题 + 配图顺序预览 + ≤1000字正文 + 话题标签
├── wechat.md                  # 微信公众号直发版（Markdown）：深度图文调研文章
├── wechat.html                # 微信公众号一键复制富文本版（由脚本自动生成，全内联CSS + GitHub Raw 图床）
├── cards/                     # 4张 3:4 卡片的 HTML 源文件（引入 ../../../templates/card-base.css）
│   ├── 01-cover.html
│   ├── 02-params.html
│   ├── 03-picks.html
│   └── 04-checklist.html
└── images/                    # 成品配图（可直接上传小红书）
    ├── hero.png               # 实物/结构感主视觉图（无水印、无乱码文字）
    ├── 01-cover.png           # 小红书图1：封面卡（1080×1440）
    ├── 02-params.png          # 小红书图2：核心材质与关键参数卡（1080×1440）
    ├── 03-picks.png           # 小红书图3：主流路线/代表款客观评价 & 避坑卡（1080×1440）
    └── 04-checklist.png       # 小红书图4：按场景/预算选购速查卡（1080×1440）
```

## 3. 配图与卡片制作标准

1. **主图 `images/hero.png`**：
   - 优先使用 `image-generator` subagent 生成一张干净、写实、无文字、无水印的暖调静物/俯拍/结构展示图（4:3 横图，适配封面图 `.hero-frame` 框），保存到 `notes/<slug>/images/hero.png`。
2. **4 张 3:4 卡片（`cards/01-cover.html` ~ `04-checklist.html`）**：
   - 全部 `<link rel="stylesheet" href="../../../templates/card-base.css" />`，可按品类微调 `--accent` / `--accent-soft` 主色。
   - 在 `01-cover.html` 中通过 `<img src="../images/hero.png" ... />` 嵌入主图。
   - **严格控制每张卡片文字密度**：画布为 `540x720`（2x 导出为 `1080x1440`），确保内容完整落在框内，**绝对不能截断、重叠或溢出底栏**。
3. **渲染与视觉自检（必须执行）**：
   - 运行渲染脚本：
     ```powershell
     powershell -ExecutionPolicy Bypass -File scripts/render-cards.ps1 -NoteDir "notes/<slug>"
     ```
   - 渲染完成后，**务必使用 `read_file` 逐张查看 `images/01-cover.png` ~ `04-checklist.png`**，确认中文排版清晰、图片加载正常、无文字裁切溢出；如有问题立即调整 HTML 并重新渲染。

## 4. 微信公众号 HTML 生成

写完 `notes/<slug>/wechat.md`（正文内使用 `./images/01-cover.png` 等相对路径引用配图）后，运行：

```powershell
python scripts/md-to-wechat-html.py notes/<slug>
```

脚本会自动生成 `notes/<slug>/wechat.html`，内联所有排版样式，并将图片路径自动转为 GitHub Raw 绝对地址，打开浏览器 `Ctrl+A` → `Ctrl+C` 即可直接粘贴进微信公众平台编辑器发布。

## 5. Git 并发安全提交规范（极其重要！）

多个 session 会同时在同一个仓库中工作，为避免任何冲突：
1. **只创建和修改自己的目录 `notes/<slug>/`**，绝不要编辑根目录 `README.md` 或其他品类的目录。
2. 全部产物自检完毕后，**必须通过仓库自带的互斥锁脚本提交并推送**：
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/commit-note.ps1 -NoteDir "notes/<slug>" -Message "docs(<slug>): add <中文品名> buying research note"
   ```
