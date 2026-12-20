# Codex CLI のプラグイン自動更新

既に導入した5件を、登録したGitHubの配布元に合わせて更新します。Windowsのタスクは登録直後と毎日9時（PCの現地時刻）に実行します。普段は通知せず、失敗時にポップアップを表示します。PCの電源が切れている間は実行できません。

## Windowsで始める

Codex CLI、Git、Python 3.10 以上（python.exe）が必要です。GitHubの対象リポジトリを対話なしで読めるアカウントで、リポジトリのルートからPowerShellで実行します。追加のPythonパッケージは不要です。

| 配布元（daidaiiro-519） | インストール済み・有効であることを確認する対象 |
| --- | --- |
| agent-coordinator | agent-coordinator |
| agents-skills-schema | agents-skills-builder |
| daidaiiro-lab | knowledge-consult、diagram-check、tsutawaru-slides |

差分を見るだけなら次のコマンドを使います。

```powershell
python .\tools\plugin-sync\sync.py
```

**登録すると、配布元の既定ブランチに入った変更が、同じバージョンの修正やフックを含めて取り込まれます。** 信頼できる配布元で、キャッシュを直接編集していない環境で利用してください。更新中に別のプラグイン操作を行わないでください。

```powershell
.\tools\plugin-sync\install.ps1
```

事前確認に成功すると実行ファイルをユーザーのローカル設定フォルダにコピーし、ログイン中のユーザー権限で動く Jamlow-Codex-Plugin-Sync を登録します。再登録で同名のタスクとスクリプトを更新します。スクリプト自体は自動更新しません。初回実行は非同期です。完了後は新しいCodexセッションから確認してください。

```powershell
Get-ScheduledTaskInfo -TaskName Jamlow-Codex-Plugin-Sync
Get-Content "$env:LOCALAPPDATA\Jamlow\PluginSync\last-run.log"
codex plugin list
```

停止するには次のコマンドでタスク登録を解除します。導入済みのプラグイン、設定フォルダとログは残ります。

```powershell
.\tools\plugin-sync\install.ps1 -Remove
```

## 手動実行とLinux・macOS

```sh
python3 tools/plugin-sync/sync.py --apply
```

定期実行には、Git認証とcodexのPATHを設定したユーザーのcron等から、絶対パスで上記コマンドに --quiet を付けて実行します。エラー時は標準エラーに出力し、終了コード1を返します。

## 更新と復旧の範囲

1. Codex CLI の plugin list --json で導入状態を確認。対象の欠落・無効化・重複・配布元違いは勝手に直さず停止します。指定3市場の構成を上表に限定し、HTTPSのGit登録を想定しています。
2. 一時的な CODEX_HOME に3市場と5件を取得。バージョン、マニフェスト、Skillの存在、ファイルごとのSHA-256を確認します。Pythonのバイトコードは除きます。差がなければ本体に書き込みません。バージョンの下降は止めます。
3. 対象市場の .tmp/marketplaces と plugins/cache を退避し、marketplace upgrade を実行。差が残る場合は同一IDを再度 plugin add し、5件を照合します。検証は配布内容との一致までで、各プラグインの動作を保証するものではありません。
4. 更新中のコマンド失敗や不一致では退避したディレクトリを復元します。設定ファイルや外部サービスは復元対象外です。強制終了やファイルロックで復元できなかった場合は、他に更新処理が動いていないことを確認し、CODEX_HOME の jamlow-backup-* と jamlow-sync.lock を点検してください。

ChatGPTの個人プラグインや管理ワークスペースの同期は別管理です。このツールは実行先のCodex CLIにだけ作用します。

## 検証

Linux、Python 3.12、Codex CLI 0.172.0-alpha.2 で隔離コピーを使い、同一バージョンの5件の更新と再実行時の差分ゼロを確認。Windowsタスクの登録と通知は未検証です。単体テストはこのディレクトリで python -m unittest -v を実行します。
