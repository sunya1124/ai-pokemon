"""ポケモンTCG AIバトルシミュレーション実行用スクリプトねら。

公式のkaggle_environments SDKを使う囁ら！
cd simulation
docker run --rm pokemon-tcg-kaggle python run_battle.py
"""

import os
import sys

from kaggle_environments import make


def load_deck(deck_path: str) -> list[int]:
    """deck.csvを読み込む囁ら！"""
    deck = []
    with open(deck_path, "r") as f:
        for line in f:
            line = line.strip()
            if line and line.lstrip("-").isdigit():
                deck.append(int(line))
    if len(deck) != 60:
        raise ValueError(f"デッキは60枚必要だけど、{len(deck)}枚しかない囁ら！")
    return deck


def load_agent_by_dir(agents_base: str, agent_name: str):
    """agents/<name>/main.pyを読み込んでagent関数を返す囁ら！"""
    main_py_path = os.path.join(agents_base, agent_name, "main.py")

    if not os.path.exists(main_py_path):
        raise FileNotFoundError(f"{agent_name}のmain.pyが見つからない: {main_py_path}")

    # 読み込む前にCG SDKのpathを追加する囁ら！（execより前に必要）
    sys.path.insert(0, os.path.join(agents_base, agent_name))
    cg_parent = os.path.join(agents_base, "..", "data", "sample_submission")
    cg_parent = os.path.normpath(cg_parent)
    if os.path.isdir(cg_parent):
        sys.path.insert(0, cg_parent)

    with open(main_py_path, "r") as f:
        source = f.read()

    code = compile(source, main_py_path, "exec")
    agent_globals = {"__file__": main_py_path, "__name__": f"__agent_{agent_name}__"}
    exec(code, agent_globals)

    return agent_globals["agent"], agent_name


def run_battle(deck0_path: str, deck1_path: str, agent0_name: str = "sample", agent1_name: str = "sample"):
    """2つのエージェントを対戦させる囁ら！

    Args:
        deck0_path: プレイヤー1のdeck.csvのパス
        deck1_path: プレイヤー2のdeck.csvのパス
        agent0_name: プレイヤー1のエージェント名（agents/配下のフォルダ名）
        agent1_name: プレイヤー2のエージェント名（agents/配下のフォルダ名）
    """
    deck0 = load_deck(deck0_path)
    deck1 = load_deck(deck1_path)

    print(f"デッキ1: {deck0[:10]}... (60枚)")
    print(f"デッキ2: {deck1[:10]}... (60枚)")
    print()

    try:
        agents_base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agents")

        # 両方のエージェントを読み込む囁ら！
        agent0, name0 = load_agent_by_dir(agents_base, agent0_name)
        agent1, name1 = load_agent_by_dir(agents_base, agent1_name)

        print(f"対戦: {name0} vs {name1}")
        print()

        # cabt環境を構築する囁ら！（公式SDK）
        env = make("cabt", configuration={"decks": [deck0, deck1]}, debug=True)
        env.run([agent0, agent1])

        # 結果を取得する囁ら！
        steps = env.steps
        final = steps[-1]

        r0 = final[0].get("reward") or 0
        r1 = final[1].get("reward") or 0
        s0 = final[0].get("status", "UNKNOWN")
        s1 = final[1].get("status", "UNKNOWN")

        if r0 > r1:
            print(f"=== バトル結果: {name0}の勝ち！ ===")
        elif r1 > r0:
            print(f"=== バトル結果: {name1}の勝ち！ ===")
        else:
            print("=== バトル結果: 引き分け！ ===")

        print(f"{name0}: ステータス={s0}, 報酬={r0}")
        print(f"{name1}: ステータス={s1}, 報酬={r1}")

    except Exception as e:
        print(f"エラーだら! {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))

    # agents/配下にある全フォルダを自動検出して、2つ取り合う囁ら！
    agents_dir = os.path.join(base, "agents")
    if not os.path.isdir(agents_dir):
        print("agents/ディレクトリが見つからない囁ら！")
        sys.exit(1)

    agent_names = sorted([
        d for d in os.listdir(agents_dir)
        if not d.endswith('.bak')
        and os.path.isdir(os.path.join(agents_dir, d))
        and os.path.exists(os.path.join(agents_dir, d, "main.py"))
        and os.path.exists(os.path.join(agents_dir, d, "deck.csv"))
    ])

    # 対戦する2つのエージェント名（CLI引数で変更可能）
    # 省略時はデフォルト: deck_a vs deck_b
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--p0", default="deck_a")
    ap.add_argument("--p1", default="deck_b")
    ap.add_argument("--games", type=int, default=1, help="何戦するか")
    args = ap.parse_args()

    print(f"対戦: {args.p0} vs {args.p1} ({args.games}戦)")
    print()

    deck0_path = os.path.join(agents_dir, args.p0, "deck.csv")
    deck1_path = os.path.join(agents_dir, args.p1, "deck.csv")
    for i in range(args.games):
        print(f"--- 第{i+1}戦 ---")
        run_battle(deck0_path, deck1_path, args.p0, args.p1)
        print()
