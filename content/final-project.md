---
title: Final Project Requirements
title_ja: 最終プロジェクト要項
bilingual: true
due_at: 2027-01-13T23:59:00+09:00
---
## 何をつくる？ / What will you make?
EN: Choose your own subject and format. Create something you want to share, explore a question or try an idea just for fun. Start fresh or develop an earlier assignment. Show what your version adds to a technique from class. For example, a weather app could suggest the best day to shoot a video outdoors.

JP: テーマも表現方法も自由です。人に見せたいもの、調べたいこと、ちょっと笑えるアイデアなど、何から始めてもかまいません。新しいテーマでも、これまでの作品の続きでもOKです。授業で学んだことに、自分なりの機能や工夫を加えましょう。例えば、天気予報を使って屋外での撮影日を提案するアプリが考えられます。
## 授業で学んだPythonの基本 / Python basics
EN: Use **variables**, an **`if` statement**, a **`for` or `while` loop** and **a function you write and call** with a parameter and return value. Each should do something for your project. Try two different inputs or settings. A printed result is fine. Be ready to explain **every part of your code**, including library calls and any code you adapted from AI or other sources.

JP: **変数**、**`if` による条件分岐**、**`for` または `while` による繰り返し**、**引数と戻り値のある自作関数**を作品の中で使います。入力や設定を変えて2通り試しましょう。文字だけの出力でもOKです。ライブラリの呼び出しやAI・参考サイトを使った部分も含め、**コード全体を自分の言葉で説明できること**が条件です。

## 進め方 / Milestones
EN: Start building in Week 12. Submit both versions through **UNIPA**. All times are JST.

| Date | What to do |
| --- | --- |
| Dec 17 · Week 12 | Choose your idea. Get one part working and explain a line a classmate picks. |
| Jan 7 · 13:10 · Week 13 | **Submit your prototype by the start of class.** Show one working feature. Upload your .py or .ipynb and any required files. Zip multiple files together. In comments or Markdown, describe your idea, what you added, how to run it and one next step. |
| Jan 7 · In class | Let a classmate test it and fix one issue. |
| Jan 13 · 23:59 | **Submit the finished project** with the evidence below. The final project is worth 20%. |

The separate **30-minute Python basics exam** on January 14 is individual, without AI, and worth 20%.

JP: Week 12に制作を始めます。**試作版と完成版をUNIPAに提出**してください。時刻は日本時間です。

| 日時 | 取り組むこと |
| --- | --- |
| 12月17日 · Week 12 | 自由にテーマを決めて、一部を動かす。相手が選んだ行を説明する。 |
| 1月7日 13:10 · Week 13 | **授業開始までに試作版を提出**。機能が1つ動く .py または .ipynb と実行に必要なファイルを提出。複数ならZIPにまとめる。ねらいと工夫・実行方法・次に改善したい点をコメントかMarkdownに書く。 |
| 1月7日 · 授業中 | クラスメイトに試してもらい、一か所改善する。 |
| 1月13日 23:59 | 下記の提出物をそろえて**完成版を提出**。最終作品は成績の20%。 |

1月14日は別に**30分のPython基礎試験**を行います。個人で解答し、生成AIは使用不可。成績の20%です。

## 完成版の提出物 / Final deliverables
EN:

1. **Runnable work** — A notebook or program and any files it needs. Tell us what you set out to make or explore.
2. **Short README** — What it does, how to run it, sources, and one known limit.
3. **Explain your whole program** — Be ready to explain what any line does, why it is there, and what would change if you edited it. For the written part, choose two short excerpts. Identify the file or cell and trace an example through each one in your own words in Markdown or the README.
4. **Process and judgment** — Show one meaningful revision. If you used AI, record a specific suggestion, what you changed, and why you accepted, revised, or rejected it. If not, explain a decision you made yourself.
5. **Three checks** — Test a normal case, an edge or failure case, and a result checked with a person or source.
6. **Brief reflection** — About 120–180 English words (or 200–300 Japanese characters) on one decision, one limitation, and what you would improve next.

**Examples for requirement 3**

- **Loop** — In `wave.py`, `enumerate(row, 1)` pairs each pose with a seat number from 1 to 7. I append every pose to the new list, including the ones that stay the same, so the audience keeps all seven seats.
- **Function** — With everyone’s hands down, `flip(row, 4)` raises hands in seats 3, 4 and 5. The condition `abs(i - seat) <= 1` includes anyone within one seat. Changing 1 to 2 also reaches seats 2 and 6.

AI may help generate, revise, or explain code, but you are responsible for understanding and testing it. AI access is not required for the project grade. Do not accept a large unexplained rewrite. Credit data, images, libraries, and outside code.

JP:

1. **動く作品** — Notebookまたはプログラムと実行に必要なファイル。何を作りたかったか、何を試したかったかを伝える。
2. **短いREADME** — 何ができるか、実行方法、出典、限界を一つ書く。
3. **コード全体を説明できること** — どの行を聞かれても、何をしているか、なぜ必要か、変えるとどうなるかを自分の言葉で説明できるようにします。文章で残すのは、そのうち2か所です。MarkdownやREADMEにファイル名やセルを示し、具体例を使って処理の流れと結果の使い道を書きます。
4. **制作過程と判断** — 意味のある修正を一つ示す。AIを使った場合は、提案内容、変更点、採用・修正・却下の理由を記録する。使わなかった場合は、自分で下した判断を説明する。
5. **三つの確認** — 通常の入力、端や失敗する入力、人または資料と照合した結果を一つずつ確かめる。
6. **短い振り返り** — 判断一つ、限界一つ、次に直したいことを日本語200〜300字程度（または英語120〜180語）で書く。

**要件3の説明例**

- **ループ** — `wave.py` の `enumerate(row, 1)` で、1〜7番の席番号とそれぞれのポーズを順に取り出します。ポーズが変わらない人も新しいリストに追加するので、観客は7人のままです。
- **関数** — 全員が手を下げた状態で `flip(row, 4)` を呼ぶと、3、4、5番の人が手を上げます。`abs(i - seat) <= 1` で4番からの距離が1以内か調べるからです。1を2に変えると、2番と6番の人も手を上げます。

AIに生成・修正・説明を手伝わせてもかまいませんが、理解と検証は自分の責任です。AIへのアクセスの有無は評価に影響しません。説明できない大きな書き換えをそのまま使わないでください。データ、画像、ライブラリ、外部コードの出典も示します。
## 評価（20点） / Assessment (20 points)
EN:

| Criterion | Points | Evidence |
| --- | ---: | --- |
| Creativity, uniqueness, and design | 6 | A clear idea, a choice that makes it yours, and a thoughtful change. Any topic or format is welcome. |
| Working Python and understanding | 7 | Others can run the work. You use the four basics, can explain any line and have documented two examples. |
| Testing, documentation, and judgment | 7 | Three checks, README, sources, limits, reflection, and a reasoned revision (including review of AI help, if used). |

JP:

| 項目 | 点 | 見るところ |
| --- | ---: | --- |
| 創造性・独自性・デザイン | 6 | 作品のねらい、自分なりの工夫、理由のある変更。テーマも形式も自由。 |
| Pythonの動作と理解 | 7 | 他の人が実行できる。基本の4要素を使い、どの行も説明できる。うち2か所は文章で説明している。 |
| テスト・記録・判断 | 7 | 三つのテスト、README、出典、限界、振り返り、修正の理由（AIを使った場合は提案の確認も）。 |
## 提出方法 / Submission
EN: Submit through **UNIPA by Wed, Jan 13, 2027 at 11:59 PM JST**: a completed, executed `.ipynb` file or runnable `.py` files, all required data/assets, a README, and the brief workflow/test record. A zip folder is fine when the project has several files. A GitHub link may be included, but it does not replace the UNIPA file submission.

JP: **2027年1月13日（水）23:59 JSTまでにUNIPA**で提出します。実行済みの`.ipynb`または動く`.py`ファイル、必要なデータ・画像、README、短い作業／テスト記録を入れてください。ファイルが複数ならzipでもかまいません。GitHubのリンクは補助として添えられますが、UNIPAへのファイル提出の代わりにはなりません。
