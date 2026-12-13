# ローカル MCP Apps の検証記録

2026年12月13日、Debian 13 上の ChatGPT Work（Linux 26.1209.41427、同梱 Codex 0.177.4）で、架空データと一時プロファイルを使用した。個人の契約アカウントや Windows では試していない。

| 条件 | 観測結果 |
|---|---|
| デスクトップの Settings → Plugins → MCP servers | relay_local が有効で、ツール1件を認識 |
| 同梱 Codex の app-server から stdio で呼び出し | SQLite の2件を取得。別途リソースを明示的に読んでカード用HTMLも取得 |
| ローカルでモデルの応答だけを模擬してツールを実行 | 旧版は mcpAppUi が null。表示方法を指定した版では inline を確認 |
| ChatGPT Work でその保存済み会話を開く | 作業履歴の Relay Local Inbox に plaintext と JSON が表示された。操作カードは表示されなかった |
| デスクトップから新規に会話を実行 | 検証用モデルへの通信が 403 Loopback targets forbidden で止まった。MCP の呼び出し前なので新規会話での表示可否は未確定 |
| Chromium の模擬ホスト | 同梱 Codex 経由で取得した HTML とデータで2件とも詳細を開閉できた。[検証画像](test-host.png) |

標準の _meta.ui.resourceUri に加えて _meta["openai/ui"].preferredModelDisplayMode を inline にした。最終版は互換指定 openai/outputTemplate も追加し、同梱 Codex で再検証した。自動承認レビューの利用上限で、互換指定追加後のデスクトップ画面の再確認は完了していない。

## 次の確認

実際に利用するデスクトップで README の手順を試す。新規会話で確認待ち2件がカードとして現れ、1件目をクリックして差額のメモを開閉できた場合に合格とする。テキスト一覧の表示だけでは合格にしない。Claude Desktop は公式に例があるが、この試作の実機表示は未確認。

診断が必要なら MCP 起動引数の末尾に `--trace` を追加する。DB と同じ場所の `relay.sqlite3.trace.log` に時刻、メソッド名、成否だけを追記する。tools/call は一覧取得、resources/read はリソース要求を示す。キャッシュの可能性があり、ログだけでは描画の有無を判断できない。

[OpenAI App Server](https://learn.chatgpt.com/docs/app-server) ／ [ウィジェットの配信元](https://developers.openai.com/plugins/guides/widget-origin-migration) ／ [検証イベントの抜粋](verification.json)
