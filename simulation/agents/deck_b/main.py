"""デッキAエージェント: 基本のランダム選択。

対戦比較用のシンプルエージェント。
"""

import os
import random
import sys

# KaggleコンペのSDKを見えるようにするねら！
_sdk_candidates = [
    "/work/data/sample_submission/cg",
    "/work/agents/deck_a",
]
for _p in _sdk_candidates:
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

from cg.api import Observation, to_observation_class


def read_deck_csv() -> list[int]:
    """deck.csvを読み込む。"""
    base = "deck.csv"
    if os.path.exists(base):
        file_path = base
    elif os.path.exists("/kaggle_simulations/agent/" + base):
        file_path = "/kaggle_simulations/agent/" + base
    elif os.path.exists("/work/agents/deck_a/" + base):
        file_path = "/work/agents/deck_a/" + base
    else:
        raise FileNotFoundError(f"{base}が見つからないねら！")
    with open(file_path, "r") as file:
        csv = file.read().split("\n")
    deck = []
    for i in range(60):
        deck.append(int(csv[i]))
    return deck


def agent(obs_dict: dict) -> list[int]:
    """ランダムな選択を行うエージェントA。"""
    obs: Observation = to_observation_class(obs_dict)
    if obs.select is None:
        return read_deck_csv()

    return random.sample(list(range(len(obs.select.option))), obs.select.maxCount)
