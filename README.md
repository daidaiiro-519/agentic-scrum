# Jamlow ｜ もっと、プロダクトの話をしよう。

Jamlow（ジャムロー）は、いつものチャットで仲間やAIと試作を囲み、利用者に何を届けるかを考えるためのプロダクトです。名前には、仲間と即興で創る **Jam** と、夢中で取り組む **Flow** を重ねました。

[プロダクト構想](02-Concept/Jamlow/01-Product.png) ・ [AIと共創する9つの原則](02-Concept/Jamlow/02-Principles.png) ・ [原則の全文](02-Concept/Jamlow/Principles.md) ・ [2枚の絵と全文をダウンロード（ZIP）](02-Concept/Jamlow/Jamlow.zip)

<a href="02-Concept/Jamlow/01-Product.png"><img src="02-Concept/Jamlow/01-Product.png" width="360" alt="袋の絵でコーヒーを選ぶ見本をチャットで試すチーム"></a> <a href="02-Concept/Jamlow/02-Principles.png"><img src="02-Concept/Jamlow/02-Principles.png" width="360" alt="JamlowのAIと共創する9つの原則"></a>

## これまでの構想と試作

以前の資料やデモには、当時の名称「Agentic Scrum」「Relay」を残しています。

[珈琲便りの5つの世界を見比べる](02-Concept/worlds/README.md) ・ [設計の経緯](04-History/Dialogue/FromRelay.md) ・ [4つの価値と12の原則（旧草案）](04-History/Dialogue/Principles.md) ・ [名称の検討](04-History/Dialogue/Naming.md)

[Go 製ローカル検証版の起動・ビルド手順](LOCAL-GO.md)　｜　MCP Apps から候補を保留・採用し、SQLite のイベント履歴から復元します。

[構想から試作までの対話記録（発言と応答要約）](04-History/Dialogue/README.md) ・ [一週間の漫画を読む](04-History/Dialogue/Agentic-Scrum.pdf) ・ [発言87以降の試作と対話](04-History/Dialogue/PO.md)

## 最新の試作 ｜ RelayのPOワークスペース

人間のPOが「よりみち」の見本を試し、開発を任せ、別のプロダクトに集中する。成果は自分のタイミングで開きます。

[設計判断と未決事項](01-Guide/07-PO-Experience.md) ・ [試し方と過去の場面集](03-Demo/Playground/README.md)

リポジトリを展開し、直下の `index.html` で「POのワークスペースを試す」を選んでください。GitHub上では下の画像で確認できます。

<img src="03-Demo/Playground/studio/home.png" width="240" alt="複数プロダクトの一覧"> <img src="03-Demo/Playground/studio/sample.png" width="240" alt="散歩道の見本"> <img src="03-Demo/Playground/studio/bell.png" width="240" alt="自分で開くお知らせ">

[ユーザーごとの表示とチーム共有の設計](01-Guide/06-Team-and-Personal.md)では、全員で同じ成果物を見ながら、下書きや既読を本人ごとに分ける方法を整理しています。現在のデモはブラウザ内の模擬体験です。

## 2枚で見る Agentic Scrum

美咲さんはChatGPTで再購入の試作を触り、杏さんはClaudeで価格差の表示を確認し、蓮さんはGitHub.comのCopilot Chatで成果物を確認する。各PCのコーディネータが共有基盤からPBIを取得し、ローカルで開発する構想です。

GitHub.comのチャット内でMCP Appsを表示・操作できるかは未確認です。 [調査結果と実機での確認手順](08-Copilot/README.md)

![3つのチャットで同じPBIを共有し、各PCが作業を取得する構想図](02-Concept/v3/09-Copilot-Chat.png)

一週間の例では、「再購入」は次のスプリントに向けてお客さまと試す候補です。同じ週にチームは「お気に入り」を完成させ、金曜の振り返りでSkillsとAgentsを見直します。

![次の候補を育てながら、今週の成果と開発ハーネスを改善する一週間](02-Concept/v3/07-Sprint-Week.png)

## この資料について

**Agentic Scrum** は開発中の仮称です。最新のPO体験でも初期の呼び名 Relay を使っています。実用化が進んだ段階で、親しみやすい名前を改めて検討します。過去の議論、旧版PDF、検証記録は当時の表記を残しています。

ZIPを展開し **index.html** を開くと、日本語のガイド、図版、デモ、原資料を順に閲覧できます。資料はローカルで読めます。外部の一次資料を開く場合だけインターネット接続が必要です。

## 第3.1版の一枚絵（全9枚）

[GitHub.comのCopilot Chatを含む構想図](02-Concept/v3/09-Copilot-Chat.png) ／ [ChatGPT・Claude版](02-Concept/v3/08-Chat-Apps.png) ／ [全体像](02-Concept/v3/01-Product.png) ／ [システム構成](02-Concept/v3/02-Architecture.png) ／ [美咲さんの一日](02-Concept/v3/03-Misaki.png) ／ [蓮さんの一日](02-Concept/v3/04-Ren.png) ／ [杏さんの一日](02-Concept/v3/05-An.png) ／ [AWS構成案](02-Concept/v3/06-AWS.png) ／ [スプリントの一週間](02-Concept/v3/07-Sprint-Week.png)

AIが提案したPBI候補を美咲さんが試し、蓮さんが今週の成果物を確認する間に、杏さんは複数のPBIで繰り返す手直しの原因を探ります。図は構想で、数値は架空です。PDFと操作デモは従来版です。

## 最初に見るもの

1. [旧称時の第2版コンセプトブック](02-Concept/Relay-v2.pdf)　5枚で全体を把握できます。
2. [Inboxの画面遷移デモ](03-Demo/Agentic-Scrum-Inbox.html)　「いつもの豆を再購入」で変更前後の比較・拡大・PRの確認・承認や差し戻しを試せます。「ギフト」で候補からPBIに登録できます。下の「画面遷移をまとめて見る」で全体の流れを確認できます。操作状態はブラウザ内に保存される場合があります。実際の依頼や登録は行いません。
3. [MCP Apps体験デモ](03-Demo/Agentic-Scrum-MCP.html)　再購入の試作、差し戻し、ハーネス調整の仮説を試せます。JavaScript対応ブラウザで開いてください。
4. [構想と一週間](01-Guide/01-Agentic-Scrum.md) ／ [MCP AppsとSSR](01-Guide/02-MCP-Apps.md) ／ [対話の経緯](01-Guide/03-Discussion.md) ／ [引き継ぎ](01-Guide/04-Handoff.md)
5. [ご相談の言葉を時系列で読む](01-Guide/05-Voice.md)

## 収録方針

- 01-Guide と 02-Concept が現在の構想です。03-Demo には初期デモのほか、[スプリント初版](03-Demo/Agentic-Scrum-Week.html)、[改善版と振り返り](03-Demo/Team-Review.md)、[みんなのテーブル](03-Demo/Playground/README.md)があります。
- 04-History は過去のメモ、試作HTML 2本、初期スケッチ2枚、修正途中の構成図、初版のPDFとPNGです。役割別UIや担当の指名、テスト単体の改善は旧案です。03-superseded.png は矢印に誤読の余地があり、現行の構成図を優先してください。
- 05-Source は提供された Agentic Scrum.html 原本です。そこでの役割表現と本対話で調整した表現には違いがあります。
- PDFと元のPNGを両方収録し、重複する旧ZIPや同一画像の別名コピーは省きました。画面キャプチャに含まれる個人のアカウント情報は収録していません。
- 会話については確認できる発言と資料から再構成した議事録です。全メッセージの逐語エクスポートではありません。デモの承認、PR、指標、AIの応答はすべて架空です。

## 作業の始め方（第3.1版）

スプリントバックログから自分でPBIを選ぶか、優先順位と依存関係を踏まえた選択を各PCのコーディネータに任せます。どちらも、各PCがローカルMCP経由で認証し、必要なときに共有基盤から取得するPull型です。

現行のAWSテンプレートはInboxの読み取り専用です。着手の確定、二重着手の防止、成果の登録は今後の実装です。

## AWSの接続検証版

[展開・接続手順](06-AWS/README.md)　／　[CloudFormationテンプレート](06-AWS/agentic-scrum.yaml)

同梱のオフライン操作デモとは別の、読み取り専用Inboxです。実際のスタック作成にはAWS環境とネットワークが必要です。

## 個人向けローカル版

[SQLite + stdio で試す手順](07-Local/README.md)　対応するデスクトップのチャット内で簡易Inboxを開くための試作です。

[ChatGPT Work の検証結果と次の確認事項](07-Local/verification.md) を参照してください。ローカル版は SQLite の確認待ち一覧を取得する段階です。承認・差し戻しの体験は 03-Demo で試せます。

## 開発時の確認

Python 3.10 以上でリポジトリ直下から実行します。AWS への接続は発生しません。ローカル版は初回にデモ用 DB を作成します。

```sh
python3 06-AWS/test_local.py
python3 07-Local/agentic_scrum_local.py --check
```

## 旧版からの移行

ローカルMCPの起動ファイルは `07-Local/agentic_scrum_local.py` に変更しました。既存の設定向けに旧名の起動ファイルも残しています。SQLiteの保存先、MCPツール名 `relay_inbox`、UIのURI、Cognitoスコープ `relay/inbox.read` は互換性のため維持しています。AWSの既存スタックを更新する場合は従来のスタック名を指定してください。
