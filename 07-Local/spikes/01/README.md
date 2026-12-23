# JL-06 の「これ」はどの案か

指定の Jamlow 2 作業ツリー（d47f74c、取りまとめ時に照合）、例示版3。色・文言・元ファイルは変更なし。

## 確認した事実

03-Demo/Jamlow/index.html の末尾で positionDemo() を呼び、643–648 行で初期表示は左上（提案）。600 行の通常比較と 651–655 行の補助関数 bigPositionは activePlan[0] を更新する。強調を消す操作は案の解除ではない。選択をホストに送る処理はこの HTML に見当たらず、現状は「これ」を選択と結び付けられない。初期表示も人の選択や反映を意味しない。

- [OpenAI](https://developers.openai.com/plugins/build/chatgpt-ui) は選択をモデルに知らせる手段に ui/update-model-context を案内。
- [MCP Apps 公式 API](https://apps.extensions.modelcontextprotocol.io/api/interfaces/app.McpUiUpdateModelContextRequest.html) では同じ View の前回の文脈を上書き。更新だけでは応答を開始せず、通常は次の発話時に最後に受信した更新だけを渡す。クリック時刻順の保証とは読めない。
- [Anthropic](https://claude.com/resources/articles/interactive-tools-in-claude) は Claude の MCP Apps 対応を説明。この資料から個別メソッドの対応や反映タイミングまでは確認できない。

## 再現と結果

このフォルダで Node.js 24 の node check.cjs を実行。元 HTML はリポジトリ内の相対位置から読む。positionDemo と bigPosition の関数本体だけを抽出し、描画先を代用。初期左上→右上→左上→引数なしで左上維持を確認。通常比較は静的確認のみ。

以下は単一画面の模擬。右上を A、左上を B とし、操作順に 1、2、解除に 3 を付けた。解除は仮の selection:null。配列順で到着を再現した。全5件の期待値と一致。

|発話までの到着順|最後に受信した案|受信済みで操作番号が最大の案|
|---|---|---|
|A→B|B|B|
|A→B→解除|なし|なし|
|B→A|A|B|
|解除→B|B|なし|
|B 操作後も A のみ到着|A|A|

## 未検証・未決

ChatGPT、Claude とも実機接続・通信順・解除の解釈・モデルの回答は未検証。番号だけ送ってもホストが比較する保証はない。比較できる受信側でも未着の B は検出できない。

次に両ホストで機能対応を確認し、切替直後と更新応答後に「これ」を尋ね、解除後も古い案を答えないか比較する。案を明示して応答し、対象が曖昧なら確認する運用を採るかは人が決める。選択を反映の意思として扱わない。
