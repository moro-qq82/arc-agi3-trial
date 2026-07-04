# -*- coding: utf-8 -*-
"""案E / E0: ローカルVLMによるゴール仮説のオフライン品質評価パイプライン。

collect.py   … ハーネスでゲームを走らせ、節目のフレームと行動効果統計を収集
renderer.py  … 盤面→PNG（素 / オブジェクトID注釈付き）
prompts.py   … VLM用プロンプト構築（画像+オブジェクト表ハイブリッド）
run_vlm.py   … OpenAI互換エンドポイント(vLLM等)へ問い合わせ、仮説JSONを保存
make_sheet.py… 人手評定用HTMLシート生成と評定集計
"""
