# 04　目的別スレッドへの引継ぎ

## 確認した事実と再確認手順
作成元スレッドIDと依頼文を受信。対話でプロダクトとハーネスをともに育て、次回に続ける目的、人が決める方針、対象、条件、合言葉「若葉46」を確認。会話全文やファイルの自動継承、親側の受信は確認していない。d47f74c は取りまとめ時にGitで照合。版3は例示。

指定の Jamlow 2 で AGENTS.md、CURRENT.md、02-Concept/Jamlow/Principles.md、01-Guide/04-Handoff.md の順に読む。03-Demo/Jamlow/README.md:7 の JL-06 は「見本から迷わず元の項目に戻る」。02-Concept/Jamlow/Architecture-Proposal.md:25 は連携候補、LOCAL-GO.md:35 はこの版の連携を対象外と明記。以下の検索でも該当なし。別名の実装までは否定できない。

    rg -il 'agent[-_]?coordinator' -g '!*.md' -g '!*.html' -g '!04-History/**'

## 最小形式案と模擬
依頼IDで目的と条件を参照する。成果IDは再送時に維持。以下をPowerShellで一括実行。依頼の版を現行版と仮定。受領は判断材料への追加のみ。画面変更や採用は行わない。

~~~powershell
$request = @{id='s04'; goal='前回の続きから戻る位置を比較できるか'; target='d47f74c/JL-06'; version=3; keep='色と文言を維持'}
$seen = @{}
function Receive-JamlowExample($reply) {
  if ($reply.request -ne $request.id -or $reply.target -ne $request.target -or $reply.version -ne $request.version) { return 'stale' }
  if ($seen.ContainsKey($reply.id)) { return 'duplicate' }
  $seen[$reply.id] = $reply
  return 'received'
}
$reply = @{request='s04'; target='d47f74c/JL-06'; version=2; id='r1'; result='03-Demo/Jamlow/index.html の戻る位置を比較候補にする'; open='左上案を試すか人が決める'}
$actual = @(Receive-JamlowExample $reply
$reply.version=3
Receive-JamlowExample $reply
Receive-JamlowExample $reply)
if (($actual -join ',') -ne 'stale,received,duplicate' -or $seen.Count -ne 1) { throw 'unexpected' }
$actual
$seen.Count
~~~

## 未決・未検証
現行版の照会先と成果IDの保存期間は未決。外部実機でのagent-coordinator往復、再起動後や同時受信時の重複防止は未検証。次に人が決めるのは、この形式で実機試験に進むか。

## 模擬結果
架空の版2、版3初回、同一再送、受領件数の順に stale / received / duplicate / 1。
