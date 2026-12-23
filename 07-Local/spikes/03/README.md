# 03 ｜ JL-06 の対話をどこから再開できるか

指定の Jamlow 2 ローカル作業ツリー（d47f74c、取りまとめ時に照合）。AGENTS、CURRENT、Principles、04-Handoffを確認。例示版3を試験キーに使用。既存の色・文言・設定は変更していない。

## 確認した境界

- [ChatGPT 公式](https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt) ではアプリに関連する会話内容や、有効な場合はメモリ由来の情報が渡り得る。要約にも私的な内容が混ざり得る。
- [Claude 公式](https://support.claude.com/en/articles/13730515-manage-claude-s-tool-access) は会話ごとにコネクタの読み込みを制御できると説明する。読み込みだけで発言がサーバーに届いたとは判断できない。
- [MCP Tools 2025-06-18](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) の tools/call では名前と引数を受け取る。通常発言の全件配信や過去チャットの自動取得はこの契約にない。引数に発言が含まれる可能性はある。ツール利用許可と記録への同意は別に扱う。
- 03-Demo/Jamlow/index.html 363, 445, 529行付近にJL-06の例と定型応答がある。internal/transport/mcp.go 24行以降では relay_inbox は一覧、relay_propose は候補、relay_decide はアプリ限定指定の採用・保留。internal/backlog/backlog.go の提案は id/title/outcome/criterion、判断は id/version/action。internal/sqlite/store.go の relay_events にイベントを保存する。対話同意と要約の再開専用ツールはこの登録にない。自由な文字列への混入防止や本人確認を保証しない。

## 模擬と再現

このREADMEのフォルダで Python 3 の python -B test.py を実行。架空入力だけを使い、同じフォルダ内に一時SQLiteを作り終了時に削除。Go本体とは独立した試験。

実測 PASS 0 -> 3 -> 3 -> 4 / reopen twice / isolation

拒否・同意不明・許可外の全文指定で書込0件。人が許した想定の対話要約・保留判断・次の問いだけ3行。拒否した採用と改善案の追記を試みても累計3行。接続を開き直して3項目の完全一致を確認。追加検証でハーネス改善案を別途許可し、再接続して4項目の完全一致を確認。全文は保存しない。別人・別項目・別版は各0件。拒否は今回の追記を止めるだけで既存記録の削除ではない。

架空の再開例「JL-06のB案で条件02に戻す案は保留です。元の段落が消えていたら、どう戻れるとよいですか？」

## 未検証・人が決めること

ChatGPT・Claude実機、実際の送信内容、ホスト側の保持やログ、認証、複数回更新は未検証。試験はDB書込だけを制御する。次は各ホストで架空の通常発言と明示的な保存依頼を比較し、拒否時に保存呼出し自体がないか、別チャットで許可した範囲だけ読めるかを確認する。

同意の単位、共有先、期限、撤回時の削除は未決。テストの同意フラグと対象フィールドは模擬入力。実際の認可や、要約に混ざる個人情報の検出は含まない。
