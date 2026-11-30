# 変更履歴 / Changelog

このプロジェクトの主な変更を記録します。
All notable changes to this project are recorded here.

## [ishiki-v0.1.4] - 2026-11-30（このフォーク / this fork）

- ドット絵の色を、キャラの絵から pixel-art-lab の手順で作る道具（partsgen/tools/palette.py）を足した。作った色はモデルの初期値にでき、色が少なくても肌や瞳の色が残りやすい（作った色が無いモデルは変わらない）。
  A tool that makes pixel-art colours from the character's picture with pixel-art-lab's method; models can carry them, which keeps skin and eye colours even with few colours (models without them are unchanged).

## [ishiki-v0.1.3] - 2026-11-30（このフォーク / this fork）

- どのモデルにも掛けられる漫符のセットを、好みに合わせる → 見た目 に足した（初めは出さない。モデルが自分の漫符を持っているときは使わない）。
  A shared set of manga symbols for any model, under the look settings (off at first; not used when the model has its own).

## [ishiki-v0.1.2] - 2026-11-30（このフォーク / this fork）

- README の「ブラウザで試す」を、このフォークのデモ（https://ishiki-emo.github.io/Keshin2D/）にした。本家のデモへのリンクも並べて残す。
  The README's "try it in the browser" link now opens this fork's demo; the original demo is still linked next to it.

## [ishiki-v0.1.1] - 2026-11-30（このフォーク / this fork）

- サポート・セキュリティ・参加の案内と、Issue を書く画面の連絡先を、このフォーク向けにした（本家の作者の連絡先は、「本家の作者」として残す）。
  Support, security and contributing guides and the issue chooser now point to this fork; the original author's contacts stay, labelled as the original's.

## [ishiki-v0.1.0] - 2026-11-30（このフォーク / this fork）

[rotejin/Keshin2D](https://github.com/rotejin/Keshin2D) の 0.1.0 に、このフォークで足した物です。どれも、モデルの設定に書いたときか、パネルで選んだときだけ効きます（同梱の 2 体の見え方は、変わりません）。
Additions in this fork on top of rotejin/Keshin2D 0.1.0. Each one takes effect only when a model's settings ask for it or when you choose it in the panel.

### ビューア

- メガネ: 硬い小物を、左右の瞳の 2 点に合わせて置く（`frame` の `anchors`）。レンズの白い地・光の筋・一瞬光るのを、顔の向きで変えて描く（レイヤーの `lens`）。
- 漫符: 決まった表情のときだけ、頭のまわりの記号を出して動かす（レイヤーの `emote`）。
- 衣装の着替え（`model.json` の `outfits`）: パネルの「衣装」「帽子をかぶる」、O・B キー、帽子の下の髪よけ（`hairCut`）、下から上へのワイプとキラキラ（`outfitFx`）。
- 白黒の漫画風の加工（`outfits` の `"filter": "manga"`）。
- 好みに合わせる の「見た目」: ドット絵・コマ落とし・テレビ風（走査線・インターレース・にじみ・画面の端の暗さ・RGB の粒と細かさ）・簡易の光。ボタンで、まとめて切り替え。

### キャラを作る道具

- 帽子など、絵の上の端より上へ出る物を置く。もとのレイヤーに描かれた小物を、別のレイヤーに分ける（`extras` の `split`）。衣装の体の見本を書き出す。
- `keyshape.py --dark-core`、`cur3x.py`。メガネ・漫符・着替え・漫画風の作り方を `WORKFLOW.md`・`KNOWHOW.md` に書く。

## [0.1.0] - 2026-11-25

最初の公開版です。 / First public release.

### ビューア

- キャラクターの絵を、ブラウザ（WebGL2）で動かす 2D アバター。顔の向き・視線・まばたき・表情 22 個・口・髪と飾りの揺れ。
- 動かし方は 3 つ: マウス、Web カメラ（同梱の MediaPipe。インターネットなしで動く）、おまかせ（約 14 秒のひとり芝居）。
- マイクの口パク（声の母音で、口の形が変わる）と、口パクデモ。
- 操作パネルは 3 層（ふだんの画面・好みに合わせる・キャラを作る人向け）。パネルの上の欄で、モデルを切り替える。
- OBS のブラウザソース用の URL（透過・パネルなし・調整した値つき）。
- 外への通信なし。調整した値は、ブラウザに保存する。
- 起動は `start.bat`・`start.sh`・`python tools/serve.py`（Python の標準ライブラリだけ）。ファイルを置くだけの場所（GitHub Pages など）でも動く。

### 同梱のモデル

- クラゲちゃん（`kurage02`）と、チワちゃん（`chiwa`）。どちらも MIT License。
- チワちゃんは、絵 1 枚から、このリポジトリの道具と手順で、最後まで通して作ったモデル（記録は `partsgen/chars/chiwa/NOTES.md`）。

### キャラを作る道具（partsgen）

- キャラクターの絵 1 枚から、画像生成（Codex CLI）と道具で、モデルを作る手順書・指示文・道具（Windows で確かめた）。
- 目と口を、描かせた差分シートから「キーの形」にして動かす作り。髪を、大きな房のパーツで揺らす作り。飾り・帽子・動物の耳などの揺れ物。
- 確かめる道具: 画面の操作の自動確認（40 項目）、決まった姿勢の撮影と画素での比較、実際の時間の録画、揺れの回数を数える道具。

### 文書と検証

- README（日本語・英語）、新しいキャラを作る手順書（日本語）、AI のコーディングエージェント向けの手引き（`AGENTS.md`）。
- セキュリティポリシー、サポート、開発への参加の案内、Issue と Pull Request のテンプレート。
- リポジトリの検査（`tools/check_repo.py`）と、GitHub Actions での自動検査。

### English

- A 2D avatar that runs in the browser (WebGL2): head turn, gaze, blinks, 22 expressions, mouth shapes, hair and accessory physics.
- Three ways to drive it: the mouse, a webcam (bundled MediaPipe, works offline) and a scripted idle act. Microphone lip sync that picks mouth shapes from vowels.
- A three-level control panel, a model selector, and a URL for an OBS browser source. No outside network access; tuning values stay in the browser.
- Starts with `start.bat`, `start.sh` or `python tools/serve.py` (Python standard library only), and also runs from static hosting such as GitHub Pages.
- Bundled models: kurage02 and chiwa, both under the MIT License. chiwa was built end to end from a single character image with the tools in this repository.
- `partsgen/`: tools, a workflow and an agent prompt for building a model from a single character image with an image-generating Codex CLI (documentation in Japanese; tested on Windows).
- Japanese and English READMEs, a guide for coding agents (`AGENTS.md`), security, support and contributing guides, issue and pull request templates.
- Repository checks (`tools/check_repo.py`) and CI on GitHub Actions.

[0.1.0]: https://github.com/rotejin/Keshin2D/releases/tag/v0.1.0
[ishiki-v0.1.0]: https://github.com/ishiki-emo/Keshin2D/releases/tag/ishiki-v0.1.0
[ishiki-v0.1.1]: https://github.com/ishiki-emo/Keshin2D/releases/tag/ishiki-v0.1.1
[ishiki-v0.1.2]: https://github.com/ishiki-emo/Keshin2D/releases/tag/ishiki-v0.1.2
[ishiki-v0.1.3]: https://github.com/ishiki-emo/Keshin2D/releases/tag/ishiki-v0.1.3
[ishiki-v0.1.4]: https://github.com/ishiki-emo/Keshin2D/releases/tag/ishiki-v0.1.4
