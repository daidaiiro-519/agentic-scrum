# JL-06 例示版3 ｜ 戻る位置の比較

## 検証した事実
指定のローカル作業ツリー（d47f74c、取りまとめ時に照合）の 03-Demo/Jamlow/index.html 631–646 行と関連 CSS を参照。入力元の SHA-256 は check.mjs に固定した。版3は今回の入力条件。
Node.js v24.24.0 で PASS。右上（現行 right.html）と左上（提案 left.html）を各2回生成し、同じ入力で HTML が一致。並び順と配置クラス leading を戻すと両案の全文が一致。白地、文字と枠 #07594f、「← 項目に戻る」を共通化。
未知操作、範囲外の位置、配列の位置、文字列の版、別版、別項目、色追加、文言追加、null、配列、必須不足の11件を拒否。

## 再現
このフォルダで Node.js 24 を使って実行。元ファイルはリポジトリ内の相対位置から読む。生成先はこのフォルダの2ファイル。
~~~powershell
node check.mjs
~~~
通常の Node.js 24 環境では node check.mjs でも可。期待出力は PASS 2 renders, repeat, placement-only diff, rejected 11。
入力例は {"item":"JL-06","version":3,"op":"placeBack","position":"right"}。position のみ left も可。追加キー不可。

## 模擬
見出し部分のみを抜き出した静的 HTML。明るい背景、強調なし。共通書体や角丸は簡略化。クリック動作なし。元の試作への組み込みなし。

## 未検証・未決
ブラウザ描画、外部実機、MCP Apps、会話からの生成や復元は未検証。次は案を選んだ直後に強調なしで戻る場所を見つけられるかを比較する。採用は人が決める。
