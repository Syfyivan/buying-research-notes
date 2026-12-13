#!/usr/bin/env python3
"""
Audit all notes under notes/ against SPEC v2:
- All 17 required files present, zero legacy v1 files (03-picks.*, 04-checklist.*)
- All 6 card PNGs exist and are exact 1080x1440
- Zero escaped HTML tags in wechat.html, valid GitHub Raw image links
- Zero full brand-name leaks (ad-safe Xiaohongshu alias check) across cards, xiaohongshu.md, wechat.md, README.md
"""

from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

REQUIRED_FILES = [
    "README.md",
    "xiaohongshu.md",
    "wechat.md",
    "wechat.html",
    "cards/01-cover.html",
    "cards/02-params.html",
    "cards/03-models-a.html",
    "cards/04-models-b.html",
    "cards/05-compare.html",
    "cards/06-checklist.html",
    "images/hero.png",
    "images/01-cover.png",
    "images/02-params.png",
    "images/03-models-a.png",
    "images/04-models-b.png",
    "images/05-compare.png",
    "images/06-checklist.png",
]

LEGACY_FILES = [
    "cards/03-picks.html",
    "cards/04-checklist.html",
    "images/03-picks.png",
    "images/04-checklist.png",
]

# Full brand names that should be replaced with ad-safe abbreviations/nicknames
FULL_BRAND_PATTERNS = [
    # Sports / Home cleaning / Apparel / Footwear
    "迪卡侬", "Decathlon", "Corength", "费恩莱斯", "蓝堡", "Pooboo", "舒华", "SHUA", "杰森",
    "花王", "思高", "佳帮手", "妙洁", "美丽雅", "宝家洁", "大卫", "茶花", "山姆", "网易严选", "京东京造",
    "山崎产业", "山崎实业", "激落君", "无印良品", "MUJI", "宜家", "IKEA", "OXO", "Marna", "洁成", "三能", "展艺", "绿林", "得力",
    "优衣库", "坦博尔", "雪中飞", "鸭鸭", "黑冰", "君羽", "天石", "凯乐石", "伯希和", "波司登", "加拿大鹅", "蒙口", "Moncler", "北面", "The North Face",
    "Vibram", "FiveFingers", "Injinji", "Saguaro",
    "斯凯奇", "Skechers", "耐克", "Nike", "Kizik", "Allbirds", "Vans", "亚瑟士", "ASICS", "美津浓", "Mizuno", "回力", "足力健", "鸿星尔克", "李宁", "安踏",
    # Appliances / Kitchen / Tech (Batch 1)
    "戴森", "Dyson", "追觅", "友望", "小米", "米家", "小狗", "添可", "松下", "Panasonic", "美的",
    "博朗", "Braun", "博世", "Bosch", "Bamix", "摩飞", "小熊", "东菱",
    "Lodge", "Staub", "Le Creuset", "酷彩", "Vermicular", "北鼎", "归禾器", "三禾",
    "Wacom", "绘王", "Huion", "XPPen", "XP-Pen", "友基", "高漫",
    # Outdoor (Batch 2)
    "始祖鸟", "Arc'teryx", "巴塔哥尼亚", "Patagonia", "猛犸象", "Mammut", "拓路者",
    "Osprey", "格里高利", "Gregory", "多特", "Deuter", "山之泉", "强氧",
    "膳魔师", "Thermos", "象印", "Zojirushi", "虎牌", "Tiger", "富光", "哈尔斯", "希诺", "特美刻", "飞剑", "铠斯", "Stanley", "Hydro Flask", "星巴克",
    "暴龙", "陌森", "雷朋", "Ray-Ban", "欧克利", "Oakley", "帕森", "海伦凯勒", "蕉下", "木九十",
    # Kitchen (Batch 2)
    "九阳", "苏泊尔", "飞利浦", "Philips", "山本", "利仁", "Instant Pot", "西屋", "蓝宝", "大宇",
    "泰摩", "Timemore", "1Zpresso", "司令官", "Comandante", "汉匠", "轰炸机", "格米莱", "惠家", "小富士",
    # Bedroom / Living Room (Batch 2)
    "喜临门", "雅兰", "栖作", "蓝盒子", "金可儿", "舒达", "丝涟", "慕思",
    "亚朵星球", "亚朵", "泰普尔", "Tempur", "菠萝斑马", "睡眠博士",
    "霍尼韦尔", "Honeywell", "布鲁雅尔", "Blueair", "树新风", "华为", "Huawei",
    "保友", "西昊", "永艺", "黑白调", "享耀家", "冈村", "Okamura", "赫曼米勒", "Herman Miller", "海沃氏", "Haworth",
    # Electronics (Batch 2)
    "明基", "BenQ", "书客", "易来", "Yeelight", "雷士", "倍思", "Baseus", "联想", "Lenovo",
    "酷态科", "CUKTECH", "安克", "Anker", "绿联", "Ugreen", "闪极", "Sharge", "苹果", "Apple",
    "AirPods", "索尼", "Sony", "Bose", "OPPO", "漫步者", "Edifier",
    "狼蛛", "VGN", "迈从", "珂芝", "腹灵", "维咖", "达尔优", "Keychron", "罗技", "Logitech", "雷蛇", "Razer", "斐尔可", "Filco",
]


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG: {path}")
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def find_brand_leaks(text: str) -> list[str]:
    hits: list[str] = []
    for brand in FULL_BRAND_PATTERNS:
        if brand.isascii():
            # Word boundary for ASCII brands so e.g. 'Tiger' doesn't match inside another word
            if re.search(rf"(?<![A-Za-z]){re.escape(brand)}(?![A-Za-z])", text, flags=re.I):
                hits.append(brand)
        else:
            if brand == "苹果":
                cleaned = re.sub(r"苹果[肌泥汁醋派]", "", text)
                if "苹果" in cleaned:
                    hits.append(brand)
            elif brand in text:
                hits.append(brand)
    return hits


def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    notes_root = repo / "notes"
    note_dirs = sorted(p for p in notes_root.iterdir() if p.is_dir() and not p.name.startswith("_"))

    total_issues = 0
    for nd in note_dirs:
        issues: list[str] = []
        for req in REQUIRED_FILES:
            if not (nd / req).exists():
                issues.append(f"MISSING {req}")
        for leg in LEGACY_FILES:
            if (nd / leg).exists():
                issues.append(f"LEGACY {leg}")

        for card_png in ["01-cover.png", "02-params.png", "03-models-a.png", "04-models-b.png", "05-compare.png", "06-checklist.png"]:
            p = nd / "images" / card_png
            if p.exists():
                try:
                    w, h = png_size(p)
                    if (w, h) != (1080, 1440):
                        issues.append(f"BAD_DIM {card_png}={w}x{h}")
                except Exception as e:
                    issues.append(f"BAD_PNG {card_png}: {e}")

        whtml_path = nd / "wechat.html"
        if whtml_path.exists():
            whtml = whtml_path.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"&lt;/?[a-zA-Z]+", whtml):
                issues.append("ESCAPED_HTML_IN_WECHAT")
            if "raw.githubusercontent.com" not in whtml:
                issues.append("MISSING_RAW_IMG_IN_WECHAT")

        # Scan text & card HTMLs for full brand leaks
        leak_set: set[str] = set()
        scan_files = [
            nd / "README.md",
            nd / "xiaohongshu.md",
            nd / "wechat.md",
            *(nd / "cards").glob("*.html"),
        ]
        for sf in scan_files:
            if sf.exists():
                txt = sf.read_text(encoding="utf-8", errors="ignore")
                # Strip HTML comments / URLs / file paths that may contain generic slugs
                txt_clean = re.sub(r"https?://\S+", "", txt)
                for hit in find_brand_leaks(txt_clean):
                    leak_set.add(hit)
        if leak_set:
            issues.append("BRAND_LEAKS: " + ", ".join(sorted(leak_set)))

        if issues:
            total_issues += len(issues)
            print(f"[FAIL] {nd.name}: " + " | ".join(issues))
        else:
            print(f"[PASS] {nd.name}")

    print(f"\nSummary: {len(note_dirs)} notes scanned, {total_issues} issue entries.")
    return 0 if total_issues == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
