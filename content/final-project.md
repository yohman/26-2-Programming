---
title: Final Project Requirements
title_ja: 最終プロジェクト要項
bilingual: true
due_at: 2027-01-13T23:59:00+09:00
---
## 何をつくる？ / What will you make?
EN: Build one small, meaningful Python work that another person can run and inspect: a useful tool, data investigation, visualisation, or other focused idea. A clear question or user matters more than extra features. A GUI is optional.

JP: 他の人が実行して確かめられる、小さくても意味のあるPython作品を一つつくります。便利な道具、データ調査、可視化などが対象です。機能の数より、明確な問いや使う人が大切です。GUIは必須ではありません。
## 共通の完成条件 / A reachable common target
EN: Choose a **data investigation** or a **small tool/game** for one clear audience. Reusing and substantially improving your own weekly work is encouraged. Show two different inputs or settings, one meaningful loop and condition, and at least one small function with a parameter and return value. Charts, GUIs, live APIs, classes and machine learning are optional. A clear printed result can meet the task. Explain the change you made yourself.

JP: 読み手を一つ決め、**データ調査**か**小さな道具・ゲーム**を選びます。自分の週課題を再利用・改善して構いません。異なる二つの入力や設定で使い、意味のあるループと条件分岐、引数と戻り値を持つ小さな関数を一つ以上示します。グラフ・GUI・ライブAPI・クラス・機械学習は任意。わかりやすい文字の結果でも課題を満たせます。自分で行った変更を説明してください。

## 進め方 / Milestones
EN: Start building in Week 12. Submit both versions through **UNIPA**. All times are JST.

| Date | What to do |
| --- | --- |
| Dec 17 · Week 12 | Choose a user and get one feature working. Try two inputs. |
| Jan 7 · 13:10 · Week 13 | **Submit your prototype by the start of class.** Upload a working .py or .ipynb and required files. Briefly explain who it helps, how to run it and one planned improvement. |
| Jan 7 · In class | Let a classmate test it and fix one issue. |
| Jan 13 · 23:59 | **Submit the finished project** with the evidence below. The final project is worth 20%. |

The separate **30-minute Python basics exam** on January 14 is individual, without AI, and worth 20%.

JP: Week 12に制作を始めます。**試作版と完成版をUNIPAに提出**してください。時刻は日本時間です。

| 日時 | 取り組むこと |
| --- | --- |
| 12月17日 · Week 12 | 使う人を決めて、機能を一つ動かす。入力を変えて2回試す。 |
| 1月7日 13:10 · Week 13 | **授業開始までに試作版を提出**。機能が一つ動く .py または .ipynb と必要なファイルに、使う人・実行方法・次に直す点を短く添える。 |
| 1月7日 · 授業中 | クラスメイトに試してもらい、一か所改善する。 |
| 1月13日 23:59 | 下記の提出物をそろえて**完成版を提出**。最終作品は成績の20%。 |

1月14日は別に**30分のPython基礎試験**を行います。個人で解答し、生成AIは使用不可。成績の20%です。

## 完成版の提出物 / Final deliverables
EN:

1. **Runnable work** — A notebook or small program, plus the data and other files it needs. State one clear question or user need.
2. **Short README** — What it does, how to run it, sources, and one known limit.
3. **Explain two parts of your code** — Mark two short excerpts from your own project. In Markdown or the README, point to the cell or file and explain each excerpt in your own words. Show what goes in, what the code does step by step, and how the result is used in your project. Use a concrete input and be ready to explain what a small edit would change.
4. **Process and judgment** — Show one meaningful revision. If you used AI, record a specific suggestion, what you changed, and why you accepted, revised, or rejected it. If not, explain a decision you made yourself.
5. **Three checks** — Test a normal case, an edge or failure case, and a result checked with a person or source.
6. **Brief reflection** — About 120–180 English words (or 200–300 Japanese characters) on one decision, one limitation, and what you would improve next.

**Examples for requirement 3**

- **Loop** — `for sleep in [2, 5, 8]` tries three amounts of sleep with three assignments left. Each time I call `form(sleep, 3)` and print the character it returns so I can compare the three results.
- **Function** — `form(5, 3)` subtracts three assignments from five hours of sleep. That leaves 2 HP, so the function returns `BROCCOLI`. With five assignments I get 0 HP and the character changes to `GHOST`.

AI may help generate, revise, or explain code, but you are responsible for understanding and testing it. AI access is not required for the project grade. Do not accept a large unexplained rewrite. Credit data, images, libraries, and outside code.

JP:

1. **動く作品** — Notebookまたは小さなプログラムと、実行に必要なデータ・関連ファイル。問いか使う人を明確にする。
2. **短いREADME** — 何ができるか、実行方法、出典、限界を一つ書く。
3. **自分のコードを二か所説明する** — 自分の作品から短いコードを二か所選びます。MarkdownセルやREADMEに該当するセルやファイルを示し、それぞれ「何を受け取るか」「どんな順番で処理するか」「結果を作品のどこで使うか」を自分の言葉で書きます。具体的な入力を一つ使い、コードを少し変えると何が変わるかも説明できるようにします。
4. **制作過程と判断** — 意味のある修正を一つ示す。AIを使った場合は、提案内容、変更点、採用・修正・却下の理由を記録する。使わなかった場合は、自分で下した判断を説明する。
5. **三つの確認** — 通常の入力、端や失敗する入力、人または資料と照合した結果を一つずつ確かめる。
6. **短い振り返り** — 判断一つ、限界一つ、次に直したいことを日本語200〜300字程度（または英語120〜180語）で書く。

**要件3の説明例**

- **ループ** — `for sleep in [2, 5, 8]` で睡眠時間を2時間、5時間、8時間と変えます。残りの課題は3つに固定し、毎回 `form(sleep, 3)` が返すキャラ名を表示して、結果を比べます。
- **関数** — `form(5, 3)` は睡眠5時間から課題3つを引いて、体力を2と計算します。体力は0より大きく4未満なので、`BROCCOLI` を返します。課題が5つに増えると、体力は0になり `GHOST` に変わります。

AIに生成・修正・説明を手伝わせてもかまいませんが、理解と検証は自分の責任です。AIへのアクセスの有無は評価に影響しません。説明できない大きな書き換えをそのまま使わないでください。データ、画像、ライブラリ、外部コードの出典も示します。
## 評価（20点） / Assessment (20 points)
EN:

| Criterion | Points | Evidence |
| --- | ---: | --- |
| Creativity, uniqueness, and design | 6 | A clear purpose, a reasoned adaptation for its audience, and a thoughtful change. A GUI, advanced library or entirely new topic is not required. |
| Working Python and human understanding | 7 | Another person can run it. In two passages, you can trace a concrete input, explain how the result is used, and describe what a small edit would change. |
| Testing, documentation, and judgment | 7 | Three checks, README, sources, limits, reflection, and a reasoned revision (including review of AI help, if used). |

JP:

| 項目 | 点 | 見るところ |
| --- | ---: | --- |
| 創造性・独自性・デザイン | 6 | 明確な目的、読み手に合わせた工夫、理由のある変更。GUI・高度なライブラリ・まったく新しいテーマは必須ではない。 |
| 動くPythonと人の理解 | 7 | 他の人が実行できる。コード二か所で具体的な入力を追い、結果の使い道と、少し修正すると何が変わるかを説明できる。 |
| テスト・記録・判断 | 7 | 三つのテスト、README、出典、限界、振り返り、修正の理由（AIを使った場合は提案の確認も）。 |
## 提出方法 / Submission
EN: Submit through **UNIPA by Wed, Jan 13, 2027 at 11:59 PM JST**: a completed, executed `.ipynb` file or runnable `.py` files, all required data/assets, a README, and the brief workflow/test record. A zip folder is fine when the project has several files. A GitHub link may be included, but it does not replace the UNIPA file submission.

JP: **2027年1月13日（水）23:59 JSTまでにUNIPA**で提出します。実行済みの`.ipynb`または動く`.py`ファイル、必要なデータ・画像、README、短い作業／テスト記録を入れてください。ファイルが複数ならzipでもかまいません。GitHubのリンクは補助として添えられますが、UNIPAへのファイル提出の代わりにはなりません。
