STYLES = {
    # 軟陶
    "clay": {"name": "軟陶 Claymorphism", "template": "styles/clay.html"},
    # 相同類型（軟陶 / 浮雕系）
    "soft": {"name": "柔白 Soft", "template": "styles/soft.html"},
    "lumina": {"name": "光映 Lumina", "template": "styles/lumina.html"},
    "glow": {"name": "流光 Glow", "template": "styles/glow.html"},
    "pastel": {"name": "粉彩 Dreamy", "template": "styles/pastel.html"},
    "dusk": {"name": "暮藍 Dusk", "template": "styles/dusk.html"},
    # 玻璃類型
    "glass": {"name": "霧玻璃 Glass", "template": "styles/glass.html"},
    "igloo": {"name": "冰晶 Igloo", "template": "styles/igloo.html"},
    "liquid": {"name": "液光 Liquid Glass", "template": "styles/liquid.html"},
    # 紙雕浮雕類型
    "paper": {"name": "紙雕 Paper Ripple", "template": "styles/paper.html"},
    # 黑暗類型
    "dark-felt": {"name": "暗絨 Dark Felt", "template": "styles/dark-felt.html"},
    "onyx": {"name": "曜黑 Onyx", "template": "styles/onyx.html"},
    # 有圖類型（真實照片背景）
    "mist": {"name": "山嵐 Mist", "template": "styles/mist.html"},
    "abyss": {"name": "深海 Abyss", "template": "styles/abyss.html"},
}
DEFAULT_STYLE = "clay"


def style_list():
    return [{"id": k, "name": v["name"]} for k, v in STYLES.items()]


def template_of(style):
    return STYLES.get(style, STYLES[DEFAULT_STYLE])["template"]
