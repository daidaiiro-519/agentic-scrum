# Relay Local 0.1 ｜ Go 製のローカル検証版

個人用のバックログを1台のPCに保存します。PBI候補の提案・保留・採用が対象です。採用後に開発を起動する機能はありません。既存のPython試作とDBを分離しています。

## 試す

1. 自分のOSに合う実行ファイルを固定の場所に置きます。Go、Node.js、Pythonは配布済みバイナリの起動には不要です。
2. stdio と MCP Apps の両方を扱えるローカルホストに登録します。例は Windows x64 向けです。既存の設定を残し、実際の絶対パスを指定します。Linux x64 は実行権限を確認し、例のパスを /home/ユーザー名/relay などに変えてください。

```json
{
  "mcpServers": {
    "relay-local": {
      "command": "C:\\Relay\\relay.exe",
      "args": []
    }
  }
}
```

3. ホストを再起動して、新しい会話で次のように依頼してください。初回の一覧は空です。

> relay_propose でID R-01、題名「再注文で前回との価格差を見せる」、目指す変化「値上げに購入前に気づける」、確認例「前回1100円、今回1200円なら＋100円と表示」で候補を保存して。relay_inbox で一覧を開いて。

4. カードで「保留する」を選び、保留タブから「PBIにする」を選びます。次回は relay_inbox を呼びます。別の画面で操作した場合は「更新」で再取得します。

起動したプロセスは標準入力を待ちます。Webサーバーや独立した画面は開きません。ホストで画面が出ないときは、ツール一覧の relay_inbox と resources/read の ui://relay/backlog-v1.html を確認してください。リモート専用ホストでは直接利用できません。

## データと制約

- 標準の保存先はホームディレクトリ配下の .relay/backlog.db です。起動引数 -db とファイルパスで変更できます。ローカルの信頼できるフォルダを使用してください。
- ID はバックログ内で一意です。同じID、版、同じ内容の再送は重複記録しません。異なる判断が先に確定していたら更新して確認します。採用はこの試作では取り消せません。
- サーバーは全項目をホストに返します。ホストのモデルに内容が送られる可能性があります。個人情報や機密情報には使用しないでください。DBは暗号化していません。
- relay_decide は UI 専用として宣言しています。visibility はホストへの指定で、認証や権限の強制には使えません。信頼できる個人環境でのみ試してください。
- この版に AWS・GitHub・agent-coordinator 連携、PO認証、複数人共有、完成イメージの生成は含まれません。実際のチャットホストとの互換性は未確認です。

## 実装と検証

Go 1.26以上、Node.js 24、npm を使用します。Svelteのビルドを先に実行してください。ui/dist/index.html は生成物です。

```sh
(cd ui && npm ci && npm run check && npm run build)
CGO_ENABLED=0 go test ./...
CGO_ENABLED=0 go vet ./...
CGO_ENABLED=0 go build -trimpath -o bin/relay ./cmd/local
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -o bin/relay.exe ./cmd/local
python3 tests/local_flow.py
```

最後の操作試験には Python の Playwright と Chromium が必要です。模擬ホストが sandbox 内の実際の同梱UIを起動し、stdio でGoプロセスを呼びます。一時DBを使用します。

| 層 | 実装 |
|---|---|
| 操作画面 | ui/ の Svelte 5、TypeScript、Vite、MCP Apps SDK。HTMLを go:embed で同梱 |
| 接続 | cmd/local、internal/transport。公式 MCP Go SDK の stdio |
| 状態遷移 | internal/backlog。CandidateProposed → CandidateDeferred（任意）→ CandidateAdopted |
| 保存 | internal/sqlite。modernc.org/sqlite、WAL、BEGIN IMMEDIATE、ストリームと版の一意制約 |
| 参照 | 小規模な個人利用を想定し読み出し時に履歴を再生。独立した集計テーブルや非同期処理は未導入 |

業務ルールが依存するのは Store インターフェースです。チーム版での認証・競合制御・データ分離は別途設計が必要です。
