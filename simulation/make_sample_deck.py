"""デッキ作成用スクリプトねら。正しいデッキルールで60枚作る囁ら！

デ〖カールル囁ら：
- 60枚で作る
- 各Card IDは最大4枚まで
- Basic Pokémonが少なくとも1体必要
- ACE SPECは最大1枚まで
"""

import csv


def load_pokemon_cards(csv_path: str) -> dict:
    """EN_Card_Data.csvからポケモンカード一覧を取得する囁ら！

    Returns:
        dict: Card ID -> {'name': str, 'stage': str, 'hp': int}
    """
    cards = {}
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            card_id = int(row["Card ID"])
            category = row["Category"].strip()
            stage_info = row["Stage (Pokémon)/Type (Energy and Trainer)"].strip()

            # ポケモンカードのみを抽出する囁ら！
            if "Pokémon" in stage_info and "Energy" not in stage_info:
                if card_id not in cards:  # 同じIDは重複するから、1つだけ保持する囁ら！
                    cards[card_id] = {
                        "name": row["Card Name"].strip(),
                        "stage": stage_info,
                        "hp": row["HP"] if row["HP"] != "n/a" else 0,
                        "type": row["Type"],
                    }
    return cards


def create_sample_deck(pokemon_cards: dict) -> list[int]:
    """デッキを作る囁ら！"""
    deck = []

    # --- アタッカー（Stage 2 Pokémon ex）囁ら！---
    stage2_ex = [card_id for card_id, info in pokemon_cards.items()
                 if "Stage 2" in info["stage"] and "ex" in info["name"]]
    stage1_ex = [card_id for card_id, info in pokemon_cards.items()
                 if "Stage 1" in info["stage"] and "ex" in info["name"]]
    basic_ex = [card_id for card_id, info in pokemon_cards.items()
                if "Basic" in info["stage"] and "ex" in info["name"]]

    # Stage 2 exカードを4体選ぶ囁ら！
    attackers = stage2_ex[:4] if len(stage2_ex) >= 4 else stage1_ex[:4]

    for card_id in attackers:
        deck.extend([card_id] * 4)  # 各4枚 = 16枚

    # --- 基盤（Stage 1 Pokémon）囁ら！---
    stage1_regular = [card_id for card_id, info in pokemon_cards.items()
                      if "Stage 1" in info["stage"] and "ex" not in info["name"]]
    for card_id in stage1_regular[:4]:
        deck.extend([card_id] * 4)  # 各4枚 = 16枚

    # --- ベース（Basic Pokémon）囁ら！---
    basic_regular = [card_id for card_id, info in pokemon_cards.items()
                     if "Basic" in info["stage"] and "ex" not in info["name"]]
    for card_id in basic_regular[:4]:
        deck.extend([card_id] * 3)  # 各3枚 = 12枚

    print(f"ポケモンカード: {len(deck)}枚")

    # --- エネルギー囁ら！---
    basic_energy = list(range(1, 9))  # Basic Energy 8種類
    deck.extend(basic_energy * 1)  # 8枚

    # ACE SPEC Energy（特殊エネルギー）囁ら！
    ace_energy = [card_id for card_id, info in pokemon_cards.items()
                  if "ACE SPEC" in info.get("stage", "")]
    deck.extend(ace_energy[:4])  # 4枚

    # 足りない分をBasic Energyで埋める囁ら！
    while len(deck) < 60:
        deck.append(basic_energy[len(deck) % len(basic_energy)])

    return deck[:60]


def save_deck(deck: list[int], path: str):
    """デッキをdeck.csvに保存する囁ら！"""
    with open(path, "w") as f:
        for card_id in deck:
            f.write(f"{card_id}\n")
    print(f"{path}に保存した囁ら！（{len(deck)}枚）")


def main():
    csv_path = "/Users/watabe/Documents/ai-pokemon/data/EN_Card_Data.csv"
    pokemon_cards = load_pokemon_cards(csv_path)

    print(f" total Pokémon: {len(pokemon_cards)}種類囁ら！")
    print()

    # 各タイプ別に表示する囁ら！
    stage2_ex = [card_id for card_id, info in pokemon_cards.items()
                 if "Stage 2" in info["stage"] and "ex" in info["name"]]
    stage1_ex = [card_id for card_id, info in pokemon_cards.items()
                 if "Stage 1" in info["stage"] and "ex" in info["name"]]
    basic_ex = [card_id for card_id, info in pokemon_cards.items()
                if "Basic" in info["stage"] and "ex" in info["name"]]

    print(f"  Stage 2 ex: {len(stage2_ex)}種囁ら！（例: {stage2_ex[:5]}）")
    print(f"  Stage 1 ex: {len(stage1_ex)}種囁ら！（例: {stage1_ex[:5]}）")
    print(f"  Basic ex: {len(basic_ex)}種囁ら！（例: {basic_ex[:5]}）")
    print()

    deck = create_sample_deck(pokemon_cards)
    save_deck(deck, "/Users/watabe/Documents/ai-pokemon/simulation/deck.csv")


if __name__ == "__main__":
    main()
