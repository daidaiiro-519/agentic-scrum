# Jamlowで前の対話から再開する

Windowsの同じユーザー、同じローカル作業フォルダで使う個人向け試作。新しいCodexチャットで「Jamlowを前の続きから」と頼む。コーディネータは [AGENTS.md](AGENTS.md) に沿って保存済みの判断を短く伝え、残った問いから対話を再開する。このフォルダ外からは作業フォルダの指定も必要。

## このPCで試す

ビルド済みなら、リポジトリ直下で次を実行。画面を開かずに再開もできる。

```powershell
.\bin\jamlow.exe resume
.\bin\jamlow.exe view
```

view が表示したURLを同じPCで開く。終了は Ctrl+C。再起動時にURLは変わる。接続先はループバック限定。URLを共有しない。画面では「プロダクト」「ハーネス」「指定なし」を選べる。選択が保存されてから、同じ作業フォルダのチャットで「今選んだ方の続きから」と話す。画面は表示中に約3.5秒ごとに再取得する。選択は判断の採用ではない。

## チャットから記録する

人が保存を依頼したら、コーディネータが resume で現行版を読み、保存を依頼された情報を要約して save の標準入力へUTF-8のJSONで渡す。ユーザー自身の転記は不要。下記は空のテストDB向けの例。

```powershell
$OutputEncoding = [Text.UTF8Encoding]::new($false)
$db = Join-Path $env:TEMP ("jamlow-" + [guid]::NewGuid() + ".sqlite3")
@{
  expected = 0
  confirm = $true
  includeHarness = $true
  note = @{
    item = '例-01'
    title = '前の議論の続きから'
    decision = '優先順位は保留'
    next = '今の案で誰が困る？'
    harness = '次は提案の前に前提を短く示す'
  }
} | ConvertTo-Json -Compress | .\bin\jamlow.exe -db $db save
.\bin\jamlow.exe -db $db resume
```

1台・1人・1DBにつき最新の1件を返す。毎回の保存は全項目を含むスナップショット。expected は直前の revision を指定し、競合時は読み直して人の意図を確認する。ハーネスの保存依頼がなければ includeHarness は false にし、harness を省く。前の版は履歴に残る。確認フラグは本人認証ではない。対話全文の監視・自動取得、認可、削除管理、複数人での共有は含まない。

保存先はホーム直下の `.jamlow/continuity.sqlite3`。ローカルの平文ファイルであり、機密情報は入れない。新しいチャットで読み込んだ情報はホストに渡る。ローカル画面の利用とMCPの利用は同じDBを参照する。引数なし起動は従来のRelay専用DBとバックログ機能を維持する。

## ビルドと接続

Go 1.26以上、Node.js 24で [ローカル版](LOCAL-GO.md) と同じ依存を利用する。

```powershell
npm.cmd ci --prefix ui
npm.cmd run check --prefix ui
npm.cmd run build --prefix ui
go test ./...
go build -o bin/jamlow.exe ./cmd/local
```

stdioの接続設定は実行ファイルの絶対パスに引数 `mcp` を付ける。ホスト設定は自動で変更しない。jamlow_resume / jamlow_save / jamlow_focus（画面専用）を提供。ホスト内では画面から選択を保存した後に updateModelContext で項目・版・対象を通知する。新しい会話や曖昧な指示では保存先から再取得する。表示中の会話から自動で別の会話へ通知しない。

## 検証範囲

- 実際のCodexローカルチャットで、同じフォルダと再開指示を渡し、第1版の判断・工夫・次の問いを読み戻した。元の会話は渡していない。
- PythonとPlaywrightで `python tests/continuity.py bin/jamlow.exe` と `python tests/local_flow.py bin/jamlow.exe` を実行。必要なら環境変数 CHROME にChromeの実行ファイルを指定する。テストは一時DBを使う。
- ChatGPT・Claudeでの実機連動は未検証。Chromeの模擬ホストで通知を確認済み。ローカル表示はCodexで実際に試すための補助で、独立したサービスの提供を前提にしない。

## Jamlow自身のプロダクトバックログ

このPCでは起動中の旧版を維持するため、新しい実行ファイル名を jamlow-board.exe とした。新規環境では上記のビルド出力名を変更するか、以下の実行ファイル名を合わせる。初回は一時DBで試せる。

```powershell
go build -o bin/jamlow-board.exe ./cmd/local
$db = Join-Path $env:TEMP ("jamlow-" + [guid]::NewGuid() + ".sqlite3")
python 07-Local/import.py bin/jamlow-board.exe $db
.\bin\jamlow-board.exe -db $db backlog
.\bin\jamlow-board.exe -db $db view
```

表示されたURLから「バックログ」を開く。個人用の既定DBを使うときは import.py の最後のDB引数と、実行ファイルの `-db $db` を省く。view が初回のテーブル作成も行う。初期候補は [product.json](07-Local/product.json) の6件。同一内容の再投入で採用・保留は変わらない。投入は1件単位で、競合で停止した場合は backlog で確認する。

新規候補は同じ形式のJSONオブジェクト1件をUTF-8で `propose` の標準入力に渡す。id、title、outcome、criterion が必須。context は背景、preview は体験例、question は未決の問い。会話全文を入れない。既存IDの内容変更は未対応。backlog の selected は明示的に選んだ項目で、最初の表示だけでは保存されない。個人の選択と採用状況はGitで同期されない。
