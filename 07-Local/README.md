# Agentic Scrum Local ｜ SQLite とローカル MCP Apps の接続試作

1人・1台向けの簡易Inboxです。AWS、公開URL、ポート開放、モデルAPIキー、外部Pythonパッケージは不要です。普段のチャットアプリが必要なときにプログラムを起動し、標準入出力（stdio）でやり取りします。Python 3.10 以上（sqlite3を含むもの）が必要です。

## できること

- 初回にホームフォルダの .relay-local-demo/relay.sqlite3 を作り、架空の2件を登録。以降は読み取り専用の relay_inbox ツールで最大20件を返します。
- ホストが対応していれば、チャットに表示したカードで各項目を開閉できます。対応しない場合でもツール結果のテキスト一覧を利用できます。
- 前の操作デモと異なり、承認・登録・自動実行は未実装です。HTMLを直接開いてもツール結果は届きません。agentic_scrum_local.py と inbox.html は同じフォルダに置いてください。

## Claude Desktop で試す

1. 展開先で `python3 agentic_scrum_local.py --check` を実行します。Windowsなら `py -3 agentic_scrum_local.py --check` も使えます。SQLiteの保存先と Items: 2 が出れば準備完了です。Pythonの絶対パスは `python3 -c "import sys; print(sys.executable)"` または `py -3 -c "import sys; print(sys.executable)"` で分かります。
2. 設定 → Developer → Edit Config を開き、次の例の2つのパスを実際の絶対パスに直します。既存の mcpServers がある場合は、その中に agentic-scrum-local の項目だけを足します。Windows環境では C:/Users/… のように / が使えます。

```json
{
  "mcpServers": {
    "agentic-scrum-local": {
      "command": "/absolute/path/to/python3",
      "args": ["/absolute/path/to/agentic-scrum/07-Local/agentic_scrum_local.py"]
    }
  }
}
```

3. Claude Desktop を完全に終了して再起動し、「relay_inbox で確認待ちを取得し、Agentic Scrumのカードを表示して」と依頼します。表示許可が出た場合は内容を確認します。通常のローカルツールとMCP AppsのUIは別機能です。利用中の組織設定やバージョンを確認してください。

## ChatGPT デスクトップのローカル Codex ホスト

Settings → Plugins → MCP servers → Add で STDIO を選べる場合、名前 agentic-scrum-local、command にPythonの絶対パス、引数に agentic_scrum_local.py の絶対パスを1つ指定し、保存・再起動します。利用するローカルホストの画面でツール一覧と会話内UIの両方を確認してください。Web版のカスタムMCP登録画面へファイルパスを貼り付けても動きません。Web版で使うには別途リモート接続経路が必要です。

## データの扱い

サーバー自身は外部通信をしません。ツール結果には項目のID、件名、メモが含まれ、ホストやクラウドのAIに渡り得ます。まず架空データで試してください。別のDBを使う場合は引数に --db と専用の新規ファイルの絶対パスを追加します。既存の業務DBは指定しないでください。添付ファイルや別サイトを埋め込む機能は試作に含みません。

公式Python MCPクライアントによるstdio接続、SQLiteの再起動後の読み出し、模擬ホストのブラウザ描画と開閉を確認しました。ChatGPT Work の保存済み会話ではツール結果を確認できました。カード表示は未確認です。[検証結果と診断方法](verification.md)

- [Claude Desktop のローカル MCP Apps 公式例](https://claude.com/docs/connectors/building/mcp-apps/getting-started)
- [OpenAI のローカル MCP 設定](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)
- [ChatGPT のカスタムMCPとトンネル](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)
