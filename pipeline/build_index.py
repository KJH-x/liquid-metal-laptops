# -*- coding: utf-8 -*-
"""Build the lightweight machine-readable index from data/products.json.

Outputs (repo root):
  index.json  - lightweight JSON index (name, id, config, liquid-metal flag, grade, ...)
  index.md    - the same index rendered as Markdown, grouped by brand

Rebuild with:  python pipeline/build_index.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "products.json"
OUT_JSON = ROOT / "index.json"
OUT_MD = ROOT / "index.md"


def cell(value):
    return str("" if value is None else value).replace("|", "\\|").replace("\n", " ").strip()


def first_variant(p):
    variants = p.get("variants") or []
    return variants[0] if variants else {}


def build_items(products):
    items = []
    for p in products:
        lm = p.get("liquid_metal") or {}
        ver = p.get("verification") or {}
        v = first_variant(p)
        items.append({
            "id": p.get("id", ""),
            "name": (p.get("name") or {}).get("zh", ""),
            "name_en": (p.get("name") or {}).get("en", ""),
            "brand": (p.get("brand") or {}).get("zh", ""),
            "year": p.get("year", ""),
            "sku_code": p.get("sku_code", ""),
            "liquid_metal": bool(lm.get("claimed", False)),
            "type": lm.get("type", ""),
            "target": lm.get("target", ""),
            "grade": ver.get("grade", ""),
            "status": ver.get("status", ""),
            "gpu": v.get("gpu", ""),
            "cpu": v.get("cpu", ""),
        })
    return items


def build_markdown(data, items):
    meta = data.get("meta") or {}
    counts = meta.get("counts") or {}
    grades = meta.get("grades") or {}
    version = meta.get("version", "")
    generated = meta.get("generated", "")

    lines = [
        "---",
        "title: 中国大陆笔记本液金产品库",
        "description: %d 个笔记本商品变体的液金（液态金属）导热信息与 A–E 证据等级。"
        % len(items),
        "version: %s" % version,
        "generated: %s" % generated,
        "---",
        "",
        "# 中国大陆笔记本液金产品库",
        "",
        "- 数据版本：%s · 生成 %s" % (version, generated),
        "- 规模：%d 个商品变体（已确认 %d / 待核实 %d / 外部未验证 %d / 排除 %d），来源 %d"
        % (
            counts.get("products", len(items)),
            counts.get("confirmed", 0),
            counts.get("pending", 0),
            counts.get("external", 0),
            counts.get("excluded", 0),
            counts.get("sources", 0),
        ),
        "- 全量数据：[data/products.json](data/products.json)",
        "- 轻量索引：[index.json](index.json)",
        "",
        "## 证据等级",
        "",
    ]
    for key in ("A", "B", "C", "D", "E"):
        if key in grades:
            lines.append("- `%s` %s" % (key, grades[key]))
    lines += ["", "## 商品清单", "", "按品牌分组。", ""]

    grouped = {}
    for item in items:
        grouped.setdefault(item["brand"] or "未分类", []).append(item)

    header = (
        "| 型号 | 年份 | 液金 | 类型 | 目标 | 证据 | 状态 | GPU | CPU |"
    )
    divider = "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"
    for brand, rows in grouped.items():
        lines.append("### %s" % brand)
        lines.append("")
        lines.append(header)
        lines.append(divider)
        for it in rows:
            lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                cell(it["name"]),
                cell(it["year"]),
                "是" if it["liquid_metal"] else "否",
                cell(it["type"]),
                cell(it["target"]),
                cell(it["grade"]),
                cell(it["status"]),
                cell(it["gpu"]),
                cell(it["cpu"]),
            ))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main():
    data = json.loads(SRC.read_text(encoding="utf-8"))
    products = data.get("products") or []
    items = build_items(products)

    meta = data.get("meta") or {}
    out = {
        "meta": {
            "title": meta.get("title", "中国大陆笔记本液金产品库"),
            "version": meta.get("version", ""),
            "generated": meta.get("generated", ""),
            "counts": meta.get("counts", {}),
            "grades": meta.get("grades", {}),
            "full": "/data/products.json",
            "markdown": "/index.md",
        },
        "items": items,
    }
    OUT_JSON.write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    OUT_MD.write_text(build_markdown(data, items), encoding="utf-8")
    print("written", OUT_JSON, OUT_JSON.stat().st_size, "bytes")
    print("written", OUT_MD, OUT_MD.stat().st_size, "bytes")
    print("items", len(items))


if __name__ == "__main__":
    main()
