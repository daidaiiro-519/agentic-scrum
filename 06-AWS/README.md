# Agentic Scrum をチームの AWS で試す

同じテンプレートをチームごとに使い、各メンバーは同じスタックの接続先を利用します。個々のPCにスタックを作る必要はありません。

**これは読み取り専用の接続検証版です。** Lambda のコードと簡易な Inbox の HTML を agentic-scrum.yaml に同梱しました。S3への事前アップロードや npm ビルドは不要です。以前の操作デモで見せた承認・差し戻し、PBI登録、agent-coordinator への委譲は未実装です。SQS、常駐サーバー、生成AIのAPIは使いません。

## 1　展開モードを選ぶ

| パラメーター | Team（既定） | Sample（任意） |
|---|---|---|
| 認証 | Cognito。管理者が招待したメンバー向け | なし。URLを知る人は誰でも呼び出せる |
| データ | スタック専用のDynamoDBから先頭20件。初期は空 | 固定の架空データ2件。DB、Cognitoを作らない |
| 用途 | 1チームでの認証・データ取得検証 | チャットでカードが描画されるかの確認 |

どちらもインターネットから到達できる HTTPS エンドポイントです。呼び出し、ログ、DB等は課金対象になり得ます。Sampleに実データを入れないでください。モードごとに異なるスタック名を使い、既存TeamをSampleへ変更しないでください。既存の認証設定が削除されます。

## 2　チームの管理者が一度だけ行うこと

AWS CloudFormation の「スタックの作成」で **agentic-scrum.yaml** を直接アップロードします。例は東京リージョンです。モードとスタック名を選び、IAMロールの作成内容を確認してから展開します。CLIを使う場合はこのフォルダで次のコマンドを実行します。どちらか一方で十分です。

```sh
aws cloudformation deploy --region ap-northeast-1 --stack-name agentic-scrum-team --template-file agentic-scrum.yaml --capabilities CAPABILITY_IAM --parameter-overrides AccessMode=Team
aws cloudformation describe-stacks --region ap-northeast-1 --stack-name agentic-scrum-team --query 'Stacks[0].Outputs' --output table
```

出力の **McpUrl** が両ホストで使う接続先です。末尾の /mcp までそのまま使います。ブラウザのアドレス欄から開くとGETは405です。MCPの通信にはPOSTを使います。Teamで認証前のPOSTが401になるのは想定どおりです。

## 3　ChatGPT と Claude に接続する

利用プランや管理者設定で独自のリモートMCP接続とMCP Apps表示が許可されていることを先に確認します。

1. ChatGPTのアプリ／コネクタ作成画面、またはClaudeのカスタムコネクタ追加画面で、表示名 Agentic Scrum、URLに McpUrl を設定します。画面名や登録の単位はホストごとに変わります。
2. **Sample** は認証なしを選び、手順5へ進みます。**Team** はOAuthを選びます。接続先ホストが示す正確なHTTPSリダイレクトURIを控えます。推測した共通URLは使いません。
3. 同じスタックを更新し、1つ目のホストのURIを CallbackURL、2つ目を SecondCallbackURL に指定します。片方だけでも構いません。登録前はそのホストのクライアントが作られず、サインインできません。Cognitoの該当ユーザープールでメンバーを招待します。
4. 出力の FirstClientId または SecondClientId と、Cognito管理画面の対応するクライアントシークレットをホストの事前登録設定に入力します。シークレットはZIP・会話・ソースに書き込みません。認可コードフロー、スコープ relay/inbox.read、リソースは McpUrl です。許可したメンバー全員が同じInboxを読めます。
5. 各自が接続し「Agentic ScrumでチームのInboxを開いて」と依頼します。ツール名は relay_inbox です。対応した画面では項目を開いて詳細を読めます。テキストだけでも一覧の取得を確認できます。

**実機で確認が必要な点**　これは事前登録したOAuthクライアントを使う試案です。動的クライアント登録やCIMD専用のフローは実装していません。MCPの保護リソース情報は /.well-known/oauth-protected-resource/mcp とルート配下に提供します。API Gatewayの401は標準応答です。ホストによる発見、CognitoのメタデータとPKCE、アクセストークンの aud が McpUrl になるリソース指定、要求スコープ、再認可時の互換性を確認してください。ホストが事前登録やこの方式を使えない場合は認証の仲介が別途必要です。認証を外してチーム用データを公開しないでください。

## 4　Teamの表示用データ

認証を確認したら、管理者が出力 InboxTable のテーブルへ次の架空の1件を登録できます。例は DynamoDB の型付き JSON 形式です。Lambdaには Query だけを許可しています。

```json
{
  "pk": {"S": "INBOX"},
  "sk": {"S": "PBI 01"},
  "title": {"S": "いつもの豆を再購入"},
  "note": {"S": "追加前に価格差に気づけるか確認してください。"}
}
```

## 5　検査と後片付け

- Python 3.10以上で `python test_local.py` を実行できます。AWS接続なしでLambdaの通知、ツール、UIリソース、権限不足の拒否、模擬DB取得を確認します。実際のJWT署名検証はAPI Gateway側で行います。
- `cfn-lint -r ap-northeast-1 -t agentic-scrum.yaml` で静的に検査できます。実環境での展開、ホストの認証やUI表示の保証はありません。ステートレスなJSON応答のみで、SSEは提供しません。
- 検証終了後はホストの接続を解除し、不要になった検証スタックを確認して削除します。ユーザープールとロググループも削除されます。DynamoDBテーブルはデータ保護のため残り、料金がかかる場合があります。出力のテーブル名を控え、データが不要な場合に限って別途削除します。

## 参考資料

- [OpenAI のOAuthとリダイレクトURI](https://developers.openai.com/plugins/build/auth)
- [Cognitoの認可エンドポイントとresource指定](https://docs.aws.amazon.com/cognito/latest/developerguide/authorization-endpoint.html)
- [API GatewayのJWTオーソライザー](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)
- [MCP Apps の概要](https://modelcontextprotocol.io/extensions/apps/overview)
