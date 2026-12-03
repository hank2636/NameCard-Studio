STYLES = {
    "clay": {"name": "軟陶 Claymorphism", "template": "styles/clay.html"},
    "soft": {"name": "柔白 Soft", "template": "styles/soft.html"},
    "lumina": {"name": "光映 Lumina", "template": "styles/lumina.html"},
    "glow": {"name": "流光 Glow", "template": "styles/glow.html"},
    "pastel": {"name": "粉彩 Dreamy", "template": "styles/pastel.html"},
    "dusk": {"name": "暮藍 Dusk", "template": "styles/dusk.html"},
    "glass": {"name": "霧玻璃 Glass", "template": "styles/glass.html"},
    "igloo": {"name": "冰晶 Igloo", "template": "styles/igloo.html"},
    "liquid": {"name": "液光 Liquid Glass", "template": "styles/liquid.html"},
    "paper": {"name": "紙雕 Paper Ripple", "template": "styles/paper.html"},
    "dark-felt": {"name": "暗絨 Dark Felt", "template": "styles/dark-felt.html"},
    "onyx": {"name": "曜黑 Onyx", "template": "styles/onyx.html"},
    "mist": {"name": "山嵐 Mist", "template": "styles/mist.html"},
    "abyss": {"name": "深海 Abyss", "template": "styles/abyss.html"},
}
DEFAULT_STYLE = "clay"


def style_list():
    return [{"id": k, "name": v["name"]} for k, v in STYLES.items()]


def template_of(style):
    return STYLES.get(style, STYLES[DEFAULT_STYLE])["template"]
