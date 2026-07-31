import os
from steam_api import get_steam_games_cached
import shutil
import secrets

def escape_xaml(text):
    if text is None:
        return ""
    text = str(text)
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    text = text.replace("\"", "&quot;")
    text = text.replace("'", "&apos;")
    return text

def replaces(template, data):
    for key, value in data.items():
        template = template.replace("{" + key + "}", str(value))
    return template

CATEGORY = "specials"
LIMIT = 8
LANGUAGE = "schinese"

CATEGORY_LABEL = {
    "specials": "特惠游戏",
    "top_sellers": "热销商品",
    "new_releases": "新品上架",
    "coming_soon": "即将推出"
}

BUILD_VERSION = secrets.token_hex(4)

def main():
    print(f"[信息] 开始生成，BuildVersion: {BUILD_VERSION}")
    shutil.rmtree('output/',ignore_errors=True)
    os.makedirs('output/',exist_ok=True)

    games = get_steam_games_cached(CATEGORY, limit=LIMIT, language=LANGUAGE)
    if not games:
        print("[错误] 未能获取到游戏数据，请检查网络或重试。")
        return

    template_dir = "templates"
    with open(os.path.join(template_dir, "mainpage.xaml"), "r", encoding="utf-8") as f:
        template_mainpage = f.read()
    with open(os.path.join(template_dir, "game.xaml"), "r", encoding="utf-8") as f:
        template_game = f.read()
    with open(os.path.join(template_dir, "price.xaml"), "r", encoding="utf-8") as f:
        template_price = f.read()
    with open(os.path.join(template_dir, "price_discounted.xaml"), "r", encoding="utf-8") as f:
        template_price_discounted = f.read()
    with open(os.path.join(template_dir, "price_free.xaml"), "r", encoding="utf-8") as f:
        template_price_free = f.read()

    output = template_mainpage
    output = replaces(output,{
        'specials':'\n'.join([
            replaces(template_game,{
                'img':escape_xaml(game['header_image']),
                'name':escape_xaml(game['name']),
                'id':game['id'],
                'price':(replaces(template_price_discounted,{
                    'p':game['final_price'],
                    'o':game['original_price'],
                    'per':game['discount_percent'],
                }) if 'final_price' in game else template_price_free) if game["discounted"] else replaces(template_price,{
                    'p':game['final_price'],
                }),
                'url':f"https://store.steampowered.com/app/{game['id']}"
            })
            for game in games
        ])
    })

    with open("output/Custom.xaml", "w", encoding="utf-8") as f:
        f.write(output)
    with open("output/Custom.xaml.ini", "w", encoding="utf-8") as f:
        f.write(BUILD_VERSION)

    print(f"[成功] 已生成")

if __name__ == "__main__":
    main()
