# ひとり麻雀の元ファイル

公開用の `index.html`・`sw.js`・`manifest.json`（1つ上の階層）は、ここから作っている。**直接直さず、ここを直して `python3 build.py` を実行する。**

| ファイル | 中身 |
|---|---|
| `ui.html` | 画面と操作 |
| `engine.js` | ルール、点数計算、相手の打ち方 |
| `draw_tiles.py` → `tiles.png` | 牌の絵。`tile-src/` は漢字の元の絵（CC0、FluffyStuff/riichi-mahjong-tiles） |
| `build.py` | 全部をまとめて書き出す |
| `tests/` | テスト。`tests/run_all.sh` で全部回る |

## テストの補足
- iPad の行が出たら必ず直す
- まだ直していないもの（iPhone だけ）
  - 横向き：「メニュー」ボタンが松さんの名札に重なる（`ui1.py` の `menuB×p3`）
  - 縦向き：カンが多いなど極端な場面で、中央の枠と右の牌が数ピクセル重なる
  - `breakui.py` の「問題 11」も iPhone の文字のはみ出し
- 点数計算の照合：`node synth.js` と `node fuzz.js 300 1` のあと `python3 check.py`（pip の `mahjong` が必要）
- `wk.py` は Safari と同系統のエンジン（WebKitGTK）用。画面のない Linux では Xvfb の上で動かす
- 実物の iPad でしか確かめられないこと：残像、タップの感触、音の大きさ、時計の帯の色
