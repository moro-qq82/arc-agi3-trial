# -*- coding: utf-8 -*-
"""ProbingPolicy / MyAgent の意思決定を、フレームワーク無しでモック検証する。

実行: python test_policy.py
フレームワーク(arcengine / agents)が無い環境でも動くよう、必要な最小モックを
sys.modules に登録してから my_agent を import する。
"""
import sys
import types


# ---- 最小モック: arcengine と agents.agent -----------------------------------
class _GameState:
    class _S:
        def __init__(self, name): self.name = name
    NOT_PLAYED = _S("NOT_PLAYED")
    NOT_FINISHED = _S("NOT_FINISHED")
    WIN = _S("WIN")
    GAME_OVER = _S("GAME_OVER")


class _Action:
    def __init__(self, name):
        self.name = name
        self.value = name
        self.reasoning = None
        self.data = None
    def set_data(self, d): self.data = d
    def is_simple(self): return self.name != "ACTION6"
    def is_complex(self): return self.name == "ACTION6"


class _GameActionMeta(type):
    def __getattr__(cls, item):
        # ACTION1..7, RESET を動的に返す
        return _Action(item)


class GameAction(metaclass=_GameActionMeta):
    pass


arcengine = types.ModuleType("arcengine")
arcengine.FrameData = object
arcengine.GameAction = GameAction
arcengine.GameState = _GameState
sys.modules["arcengine"] = arcengine

agents_pkg = types.ModuleType("agents")
agents_agent = types.ModuleType("agents.agent")
class Agent:  # 最小の基底
    def __init__(self, *a, **k): pass
agents_agent.Agent = Agent
sys.modules["agents"] = agents_pkg
sys.modules["agents.agent"] = agents_agent

# ---- ここで対象を import -----------------------------------------------------
sys.path.insert(0, ".")
from my_agent import ProbingPolicy, RESET  # noqa: E402


def check(cond, msg):
    status = "OK " if cond else "NG "
    print(f"[{status}] {msg}")
    assert cond, f"FAILED: {msg}"


def make_grid(fill, n=4):
    return [[fill] * n for _ in range(n)]


print("=== Test 1: 非アクティブ状態では RESET する ===")
p = ProbingPolicy()
a, coord, why = p.decide("NOT_PLAYED", [1, 2, 3], make_grid(0))
check(a == RESET, f"NOT_PLAYED -> RESET (got {a})")
print("   reasoning:", why)

print("\n=== Test 2: 探索フェーズは未試行アクションを順に試す ===")
p = ProbingPolicy()
seen = []
grid = make_grid(0)
for _ in range(3):
    p.observe(grid, 0)                     # 直前効果を学習（初回は変化なし）
    a, coord, why = p.decide("NOT_FINISHED", [1, 2, 3], grid)
    seen.append(a)
    print(f"   選択={a}  ->  {why}")
check(sorted(seen) == [1, 2, 3], f"3アクションを一度ずつ試した (got {seen})")

print("\n=== Test 3: 盤面を最も変えるアクションを活用する ===")
# シナリオ: アクション2だけがグリッドを大きく変える。
p = ProbingPolicy()
grids = {
    1: make_grid(0),   # 効果なし
    2: make_grid(5),   # 全セル変化
    3: make_grid(0),   # 効果なし
}
state_grid = make_grid(0)
# 探索: 1,2,3 を順に試す。observe で「直前アクションの効果」を測るため、
# decide->「次にこの盤面になる」= grids[選択] を observe に渡す形で1手ずらす。
prev = make_grid(0)
last = None
for step in range(8):
    p.observe(prev if last is None else grids[last], 0)
    a, coord, why = p.decide("NOT_FINISHED", [1, 2, 3], state_grid)
    print(f"   step{step}: 選択={a}  ->  {why}")
    last = a if a != RESET else None
# 十分に探索した後、活用フェーズで 2 が選ばれるはず
p.observe(grids[2], 0)
a, coord, why = p.decide("NOT_FINISHED", [1, 2, 3], state_grid)
print("   最終選択:", a, "->", why)
check(a == 2, f"最も効果的なアクション2を活用 (got {a})")
check("活用" in why, "理由に[活用]が含まれる")

print("\n=== Test 4: ACTION6 は格子状に系統的走査（乱数でない） ===")
p = ProbingPolicy()
coords = []
grid = make_grid(0)
for _ in range(5):
    p.observe(grid, 0)
    a, coord, why = p.decide("NOT_FINISHED", [6], grid)
    if a == 6:
        coords.append(coord)
print("   走査座標:", coords)
check(coords[0] == (0, 0), f"最初のクリックは(0,0) (got {coords[0]})")
check(len(set(coords)) == len(coords), "座標が重複せず系統的に進む")

print("\n=== Test 5: レベルが進むと記憶をリセットする ===")
p = ProbingPolicy()
p.observe(make_grid(0), 0)
p.decide("NOT_FINISHED", [1, 2], make_grid(0))  # アクション1を試行済みに
check(p.stats.get(1, {}).get("tried"), "レベル0でアクション1を試行済み")
p.observe(make_grid(0), 1)   # レベルが 0 -> 1
check(p.stats == {}, "レベルアップで統計がリセットされた")
check(p.level == 1, "レベル番号が更新された")

print("\n=== Test 6: 全アクションが無効でも膠着せず巡回する ===")
p = ProbingPolicy()
grid = make_grid(0)  # 何をしても変化しない
picks = []
for _ in range(10):
    p.observe(grid, 0)                       # 常に変化ゼロ
    a, coord, why = p.decide("NOT_FINISHED", [1, 2, 3], grid)
    picks.append(a)
print("   選択列:", picks)
check(len(set(picks)) >= 2, "同じ手に固まらず複数の手を巡回する")

print("\nすべてのテストに合格しました ✅")
