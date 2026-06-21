# Pokemon TCG AI Battle — ローカルシミュレーター

Kaggle Competition「Pokémon TCG AI Battle」の**ローカルバトル環境**です。
Kaggle公式の `kaggle_environments` SDK を用いて、ローカルでポケモンカードゲームのAI対戦をシミュレートできます。

## ディレクトリ構成

```
simulation/
├── Dockerfile          # Dockerコンテナ用設定
├── run_battle.py       # バトル実行スクリプト（CLI引数対応）
├── make_sample_deck.py # デッキ自動生成スクリプト
├── deck.csv            # 簡易用デッキデータ（60枚）
├── main.py             # 旧バージョン（非推奨 → agents/sample/main.py を使用）
└── agents/             # エージェントフォルダ（各フォルダが独立したエージェント）
    ├── sample/         # ランダム選択エージェント
    │   ├── main.py
    │   └── deck.csv
    ├── deck_a/         # 優先順位つきエージェント
    │   ├── main.py
    │   └── deck.csv
    └── deck_b/         # 賢い選択エージェント（異なるデッキ）
        ├── main.py
        └── deck.csv
└── cg/                 # Kaggle SDKのゲームロジック（API + ネイティブエンジン）
    ├── api.py          # 公開API（Observationクラスなど）
    ├── game.py         # ゲームルール定義
    ├── sim.py          # シミュレーター本体
    ├── utils.py        # ユーティリティ
    ├── libcg.so        # Linux用ネイティブエンジン
    ├── cg.dll          # Windows用ネイティブエンジン
    └── __init__.py
```

## エージェントフォルダの構造

各エージェントは `agents/<name>/` フォルダに、以下の2つのファイルが必要です：

| ファイル | 役割 |
|----------|------|
| `main.py` | あなたのAIエージェントコード。`agent(obs_dict: dict) -> list[int]`関数を定義する。 |
| `deck.csv` | デッキデータ。Card IDを1行1枚、60枚記録する。 |

## 主なファイルの説明

| ファイル | 役割 |
|----------|------|
| `run_battle.py` | 2つのエージェントを対戦させる実行スクリプト。Dockerコンテナ内で動作する。CLI引数で対戦相手を変更できる。 |
| `make_sample_deck.py` | `data/EN_Card_Data.csv`からポケモンカードを抽出し、正しいルール（60枚・Ex規制など）に従ってデッキを自動生成するスクリプト。 |
| `cg/` | Kaggle公式のゲームエンジン。APIとネイティブライブラリ（C/C++コンパイル済み）で構成される。 |

## 使い方

### Dockerでの実行（推奨）

```bash
cd simulation

# Dockerイメージのビルド（初回のみ数分〜数十分かかる）
docker build -t pokemon-tcg-kaggle .

# 基本実行（deck_a vs deck_b を1戦）
docker run --rm pokemon-tcg-kaggle

# 対戦相手を変更して実行
docker run --rm pokemon-tcg-kaggle python run_battle.py --p0 deck_a --p1 sample --games 5

# エージェント一覧の確認
docker run --rm pokemon-tcg-kaggle 2>&1 | grep "検出したエージェント"
```

**基本コマンドの出力例:**
```
検出したエージェント: ['deck_a', 'deck_b', 'sample']

デッキ1: [40, 40, 40, 40, 79, 79, 79, 79, 121, 121]... (60枚)
デッキ2: [40, 40, 79, 79, 121, 121, 150, 150, 21, 21]... (60枚)

対戦: deck_a vs deck_b

=== バトル結果: deck_aの勝ち！ ===
deck_a: ステータス=DONE, 報酬=1
deck_b: ステータス=DONE, 報酬=-1
```

### CLI 引数

| 引数 | 説明 | デフォルト |
|------|------|------------|
| `--p0` | プレイヤー0のエージェント名（`agents/`配下のフォルダ名） | `deck_a` |
| `--p1` | プレイヤー1のエージェント名（`agents/`配下のフォルダ名） | `deck_b` |
| `--games` | 何戦するか | `1` |

**例: `sample`（ランダム）と `deck_a` を10戦させる:**
```bash
docker run --rm pokemon-tcg-kaggle python run_battle.py --p0 deck_a --p1 sample --games 10
```

### デッキの再生成

```bash
# make_sample_deck.pyを実行してdeck.csvを再生成
cd simulation
python make_sample_deck.py
```

## カスタムエージェントの作り方

1. `agents/`ディレクトリにフォルダを作成する:

```bash
mkdir agents/my_agent
```

2. `main.py` を作成し、`agent(obs_dict: dict) -> list[int]` 関数を実装する:

```python
import os
import random
import sys

# KaggleコンペのSDKを見えるようにするねら！
_sdk_candidates = [
    "/work/data/sample_submission/cg",
    "/work/agents/my_agent",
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
    elif os.path.exists("/work/agents/my_agent/" + base):
        file_path = "/work/agents/my_agent/" + base
    else:
        raise FileNotFoundError(f"{base}が見つからないねら！")
    with open(file_path, "r") as file:
        csv = file.read().split("\n")
    deck = []
    for i in range(60):
        deck.append(int(csv[i]))
    return deck


def agent(obs_dict: dict) -> list[int]:
    """カスタムエージェントの実装。"""
    obs: Observation = to_observation_class(obs_dict)

    # 初期選択（デッキ返却）
    if obs.select is None:
        return read_deck_csv()  # 60枚のデッキIDを返す

    # 通常ターン（アクション選択）
    return random.sample(list(range(len(obs.select.option))), obs.select.maxCount)
```

3. `deck.csv` を作成して `agents/my_agent/` 内に配置する。

4. 以下のコマンドで対戦できる:

```bash
docker run --rm pokemon-tcg-kaggle python run_battle.py --p0 my_agent --p1 deck_a
```

## テスト結果

| テスト | 結果 |
|--------|------|
| `deck_a` vs `deck_b` | 結果が変動。ランダム要素が効くため必然。 |
| `deck_a` vs `sample` | `deck_a`の勝利（優先順位つきがランダムに勝利した例あり） |
| `deck_a` vs `deck_a`（同じ戦略） | 後攻が勝った（先攻・後攻の優劣が確認できた） |

## 技術的なポイント

### Dockerビルド時の注意点

- ベースイメージ: `gcr.io/kaggle-images/python:latest` （数GBの大容量イメージ）
- Mac Apple Silicon (ARM64) でビルドする場合、AMD64イメージをQEMUエミュレーションで動作させるため、**ビルド・実行に非常に時間がかかる**
- 既存の `pokemon-tcg-sim:latest` (190MB) より约36GB と大容量になる

### `cg` モジュールのインポート

- `cg/`ディレクトリは`/work/data/sample_submission/cg/`に配置される
- `sys.path`に**`cg`の親ディレクトリ**（`/work/data/sample_submission`）を追加する必要がある（`cg`単体ではない）
- `main.py`を動的に読み込む際は、`exec()`の前にpathを追加する必要がある

### `deck.csv`のパス

Kaggle環境・ローカルDocker環境の両方で動作するよう、以下の順で検索する:

1. 相対パス `deck.csv`
2. Kaggle環境 `/kaggle_simulations/agent/deck.csv`
3. Docker環境 `/work/agents/<name>/deck.csv`

### エラーハンドリング

- バトル結果の報酬（`reward`）が`None`の場合、`or 0` で`0`にフォールバックする。
- エージェントが空の選択肢リストを返した場合、`try/except`で例外をキャッチしランダムフォールバックする。

## Kaggleコンテスト情報

- コンペ名: Pokémon TCG AI Battle
- URL: https://www.kaggle.com/competitions/pokemon-tcg-ai-battle
- 公式ノートブック: `notebook/basics-build-a-local-battle-environment.ipynb`

## 関連ファイル

- `notebook/` — 学習用のノートブック一覧
- `data/` — ポケモンカードデータ（`EN_Card_Data.csv`, `JP_Card_Data.csv`）
