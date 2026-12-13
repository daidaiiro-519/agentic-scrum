# GitHub.com の Copilot Chat で MCP Apps を試す

目的は会話内でボタンを押せるかの判定。開発の実行やリポジトリの変更は行いません。開発者PCのPull型はそのままです。

## 調査結果

[GitHubのMCP設定](https://docs.github.com/en/copilot/concepts/customizations/mcp) では、個人用MCPサーバーをクラウドサンドボックスで利用できると説明しています。従来のチャットにはあらかじめツールが設定されており、リポジトリのエージェント設定とは別です。利用できる環境はプランや組織のポリシーにも依存します。

[MCPの対応表](https://modelcontextprotocol.io/extensions/client-matrix) にある VS Code GitHub Copilot の対応だけでは、GitHub.com のチャットでもカードが表示されるとは判断できません。[構想図](../02-Concept/v3/09-Copilot-Chat.png) の右側が今回の検証対象です。

このテストはサンドボックス内で架空のデータを返すだけです。外部HTTPサーバーとの認証や、各PCからの作業取得は検証範囲外です。

[検証サーバー](probe.cjs) ／ [貼り付け用引数](argument.txt) ／ [再現テスト](check.py)

## 画面での検証（未実施）

1. https://github.com/copilot で Customize → Add → MCP server を探します。個人用サーバーはクラウドサンドボックス向けです。項目がなければ契約、管理ポリシー、利用中の画面を確認してください。従来のChatやリポジトリのエージェント設定とは異なります。
2. 検証専用の架空データのみを使用。起動コマンド型が選べて Node.js が利用可能なら、名前 scrum-probe、方式 stdio、コマンド node、引数は1つ目に -e、2つ目に argument.txt の全文を1つの値として指定します。シェル用の引用符は付けません。引数入力がない、長さ制限にかかる、node が起動しない場合はこの方法では判定できません。ツールを選べる場合は scrum_probe のみ。秘密情報は不要です。
3. 新しいCloudセッションで以下を送信します。通常の利用枠を消費することがあります。

> scrum_probe を1回だけ呼んで、返されたコードと UI_ADVERTISED の値をそのまま教えてください。MCP Appsの画面があればそのまま表示してください。代わりのHTMLや画像は作らず、ファイルも変更しないでください。

4. ツール実行履歴で呼び出しを確認。カードに BEAN-27 が表示されたら「差額を確認」をクリック。カード内が「1,600円 → 1,800円（＋200円）」に変わるか確認します。
5. 個人用サーバーは他のクラウドセッションにも適用されるので、終了後にテスト用登録を削除してください。

## 結果の読み方

- 呼び出し失敗なら接続段階で未判定です。
- BEAN-27 のテキストのみならツール疎通まで。UI_ADVERTISED は接続元の初期化時の拡張宣言です。中継やクライアント差があるため、true でも表示の証明にはならず、false でも非対応とは断定できません。
- ボタンを押してカード内の金額が変われば、この環境で描画・データ受信・カード内操作が成功。共有DB書き込みや追加のツール呼び出しは別の検証です。

## ローカルで確認した範囲

probe.cjs はファイルアクセスやネットワーク通信を行わない固定応答サーバー。argument.txt は同じコードを1行にしたものです。check.py は Node.js、Python の Playwright と /usr/bin/chromium があるLinuxで python check.py として実行。2種類の初期化、ツール実行、UI取得、模擬ホスト上のクリックを確認しました。mock.png はその結果です。

- https://docs.github.com/en/copilot/concepts/customizations/mcp
- https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-on-github
- https://modelcontextprotocol.io/extensions/client-matrix

![模擬ホストでボタンを押した後の表示](mock.png)
