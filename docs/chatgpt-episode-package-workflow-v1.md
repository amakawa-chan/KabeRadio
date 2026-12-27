# ChatGPTから壁ラジ正式台本を保存する手順 v1

## 目的

ChatGPTで壁打ちログを台本化するとき、会話本文だけでなく、Remote Productionが必要とするepisode directory一式を同じ形式で保存するための手順です。

詳細な編集思想は[Canonical Script Converter v0.4](canonical-script-converter-v0.4.md)、実行用プロンプトは[ChatGPT Episode Package Generator v1](../prompts/chatgpt-episode-package-v1.md)を正本とします。note制作記は[note記事契約 v1](note-article-contract-v1.md)を正本とします。

OpenAIの公式ガイダンスにある、目標・制約・成功条件・出力形を具体的に示し、代表的な形式で検証する考え方を採用しています。

## 「壁ラジにして」の解釈ルール

「壁ラジ台本にして」「壁ラジ化して」「正式に壁ラジにして」「壁ラジのエピソードにして」など、ユーザーが会話や壁打ちを壁ラジとして残す意図を示した場合は、単にMarkdown本文を返す依頼ではなく、**KabeRadioの正式Episode Packageを作成・保存する依頼**として扱います。

特に次を混同しないでください。

- `amakawachan-assistant/Radio/` は再生・Render・配信などのRuntime実装です。
- `KabeRadio/episodes/` は壁ラジのコンテンツ正本です。
- 正式Episodeを作る依頼では、入口の会話がAssistantやRadioの機能実装についてであっても、保存先はKabeRadio側です。
- `Radio/scripts/` 等へ単独台本を追加することを「正式な壁ラジ化」の完了条件にしません。

Repositoryへ書き込める環境では、ユーザーが「台本を書いて見せて」など出力だけを明示していない限り、現行Workflow / Prompt / Templateを確認してepisode packageを保存し、通常のGit運用に従って変更を提示します。

判断に迷った場合は、まずKabeRadioの`README.md`とこの文書を確認し、既存Episodeを1件参照してから保存先・形式を決めます。過去の会話記憶よりRepository上の現行正本を優先します。

## 保存単位

新しい台本には [Shorts台本契約](shorts-script-contract-v1.md) に沿ったJSON Front Matterを付けます。
本文完成後に0〜6件の候補を選び、通常回では原則6件を目標にTurn番号・短い見出しを確認します。候補なしも正常です。
台本化の工程で、各候補の開始発話の実字幕を1〜40文字の連続した引用として `hookQuote`、同じ開始発話の `Host` または `Guest` を `hookRole` に指定し、短い導入から会話が自然につながることを確認します。`hook` は選定理由のメモであり、引用とは別です。冒頭の新形式vNext準備はChatGPTの台本化段階で行い、採用・レンダー・公開は別工程とします。既定のRuntime・予約済み本編は変更しません。
ローカル動画生成の対象は `selectedClipIds` で指定します。候補だけでは自動採用しません。
この設定は `script.md` に含め、4つ目のファイルや環境設定をPackageへ追加しません。

正式台本はMarkdownファイル1つではなく、次のepisode packageとして保存します。

```text
episodes/<episode-key>/
├─ README.md
├─ script.md
└─ production.json
```

| ファイル | 正本とする内容 |
|---|---|
| `README.md` | 人がGitHubで読むepisode案内、Cast、台本リンク、検証目的 |
| `script.md` | Radio ParserとTTSへ渡す正式台本、Episode Description |
| `production.json` | Remote Workerが読む制作状態、初期Casting、公開状態 |

## note companion

正式Episode Packageは従来どおり3ファイルで固定し、Radio Runtimeの契約を変更しません。
同じ壁打ちログに制作記として残す思考の移動がある場合だけ、別treeへnote companionを保存します。

```text
notes/<episode-key>/
├─ article.md
├─ article.html
└─ index.html
```

- `article.md`: 編集・履歴管理用Markdown
- `article.html`: note貼り付け用のsemantic HTML本文断片
- `index.html`: 壁ラジ公式側で一般公開する制作ノートページ。iPhone / Safariから読めて本文コピーもできる
- note companionを生成したら`episodes/<episode-key>/README.md`へ公開ページの「Webで読む」リンクを追加する
- `notes/index.html` / `notes/README.md` の一覧にも新しい制作ノートを追加する
- note記事は壁ラジの会話台本を文章化するのではなく、あまかわちゃん側の思考記録として編集する
- モブ子の発言は思考が動いた箇所だけ引用する
- 太字強調などのAI的な文章癖を原則避ける
- 内容が薄い検証回や告知回では無理に作らない

noteへの公開処理、Credential、Cookie、非公開APIやブラウザ自動化設定はKabeRadioの保存対象にしません。

## ChatGPTでの使い方

### 通常のChatGPT

1. 最新の `prompts/chatgpt-episode-package-v1.md` を読み込む（Repositoryにアクセスできなければコピーして送信）。既に会話内に古い版があっても最新の台本契約を優先
2. その後へ元ログを貼り付ける
3. 出力されたepisode keyと3ファイルを同じdirectoryへ保存
4. `episodes/README.md` のEpisode一覧へ新しいEpisodeを追加
5. note companion対象なら3ファイルを`notes/<episode-key>/`へ保存し、Episode READMEと制作ノート一覧のリンクも反映
6. `production.json`と`script.md`先頭のJSON Front Matterが有効であることを確認。各候補のTurn番号・`hookQuote`原文・`hookRole`・見出しを本文と照合し、制作申し送りの先見せOPとShorts形式を確認
7. GitHubへcommitする前に、タイトル、事実関係、公開してよい内容を人が確認

### Repositoryへ書き込めるChatGPT／Codex

KabeRadio Repositoryを作業対象として渡し、実行用プロンプトと元ログを指定します。AIには新規episode directoryだけを作成させ、既存episodeやRender済みArchiveを変更させません。

保存後は次を実行します。

```powershell
.\RemoteRadio.ps1 status <episode-key> --json
.\RemoteRadio.ps1 prepare <episode-key> --json
```

`status`でCastingと解決音声を確認し、`prepare`で必要なTTS ProviderとFFmpegを確認してから`render`します。

## episode key

- ASCII英数字で開始
- 使用可能文字は英数字、`.`、`_`、`-`
- 日本語、空白、`/`、`\`、`..`を使用しない
- 内容が分かる短いslugにする

例：

```text
remote-production-casting-validation
why-search-keeps-growing
feature-telegram-command-boundary
```

## Guestの選定方針（モブ子を基本、モブ美を選択肢に）

- 通常の壁打ち回は原則としてHost=`amakawachan-layered`、Guest=`mobuko-v2`。モブ子主体の運用を維持する。
- 題材や会話の転がり方から、反論・認識のズレ・現実との突き合わせ・価値観の違いが自然に生まれる場合はGuest=`mobumi`を選んでもよい。
- 技術ならモブ子、生活ならモブ美、というジャンル固定にはしない。**どちらとの会話が、その回の思考の移動をより自然に引き出すか**で選ぶ。
- モブ美を無理に辛口・否定役にせず、独自の意見、納得、迷いも残す。モブ子も単なる肯定役には固定しない。
- ユーザーが出演者を指定した場合は指定を優先。指定がない場合は基本モブ子とし、モブ美を採用する回だけ制作時に理由を簡潔に説明する。毎回キャスティングの確認質問は不要。
- キャラクター主体回ではHostをモブ美にしてもよいが、通常の壁打ち回とは別判断とする。
- これは**台本制作時の配役ルール**であり、アイデア相談や「やってみたい」という発言だけでエピソード制作・GitHub保存を開始する許可ではない。明確な制作依頼に従う。
- 配役決定後はREADME、script.md冒頭CAST、production.json.castingを一致させる。

## CastingとVoice

初期Castingは`production.json.casting`へCharacter Pack IDで保存します。

```json
"casting": {
  "Host": "amakawachan-layered",
  "Guest": "mobuko-v2"
}
```

Character Pack IDは動画の見た目を決めます。VoiceはPackの`defaultVoice`から決まるため、同じAivisSpeech Voiceを使用する次の2つも見た目で区別できます。

- `mobuko-layered`: 旧モブ子
- `mobuko-v2`: モブ子v2

デスクトップRadioでも同じ出演者で生成できるよう、`script.md`の`## 本編`直後、最初の発話見出しより前に、`production.json.casting`と同じHost・Guestの指定を必ず記載します。

```markdown
## 本編

[CAST: Host=amakawachan-layered]
[CAST: Guest=mobuko-v2]

### Host
```

モブ美をGuestにする回は`Guest=mobumi`へ変更します。冒頭のCAST、`production.json.casting`、READMEのCastは常に一致させ、後から初期Castを変更する場合も3箇所を更新します。READMEや概要への名前の記載だけでは指定になりません。

本編途中の交代も、交代後の最初の発話より前に`[CAST: Guest=mobuko-layered]`のように記述します。CAST行は発話ではなく、ShortsのTurn番号には数えません。

## GitHubとM6ローカルの状態

GitHub上の正式台本は、再現可能な入力として`status: ready`、`render.audio/video: pending`で保存します。M6でRenderすると、ローカルcloneのproduction.jsonだけが`rendering`から`rendered`へ更新されます。

MVPではWorkerがGit commit／pushを行わないため、GitHubの`ready`とM6ローカルの`rendered`は意図した違いです。Archiveが存在するepisodeは、GitHubが`ready`でも再Renderしません。

## 機能実装会

実TTS・Podcast・Videoが必要な機能検証では、新しいepisode keyと短い紹介台本を作ります。検証台本は使い捨てにせず「壁ラジ機能実装会」の配信素材として扱います。

```text
機能実装
→ pure logicテスト
→ ChatGPTで短い正式台本化
→ GitHubへready episodeを保存
→ cast / status / prepare
→ Render once
→ Archive / Delivery / hash確認
→ 配信
```

既存episodeをテストのために再Renderしません。修正版が必要なら新しいepisode keyを使用します。

## 保存前チェック

- 元ログにない事実や結論を追加していない
- 個人情報、Token、ローカル絶対パスを台本へ含めていない
- H1タイトルと`## Episode Description`がある
- 発話対象は`## 本編`以降にある
- 見出しは`### Host`、`### Guest`、必要時だけ`### Host + Guest`
- 1 Turnが長すぎず、TTSで読める口語になっている
- `radioProduction.clips`は0〜6件（通常6件）、開始・終了Turnは本文と一致し、`hookQuote` と `hookRole` が開始発話と一致。候補だけでは公開許可ではない
- 制作申し送りに本編先見せOPとShorts新形式の採否・理由がある
- `production.json`はコメントなしの有効なJSON
- `episodes/README.md` のEpisode一覧に新しいEpisodeが追加されている
- note companionを作った場合、Episode READMEにその回の制作ノート公開リンクがある
- note companionを作った場合、制作ノート一覧に新記事が追加されている
- `status`は`ready`
- CastingはVoice IDではなくCharacter Pack ID
- script.mdの本編冒頭にHost・GuestのCASTがあり、production.json.castingとREADMEのCastに一致している
- `publish.spotify/youtube`は初期値`false`
- 公開後は初期値のまま放置しない。`publication.json`に公開が記録されたら、`tools/sync_publish_status.py`で`production.json.publish`を同期し、同じコミットに含める（正本は`publication.json`。詳細はAGENTS.md「公開状態の同期」）

## Render後チェック

- Remote Productionでは`manifest.json.initialCasting`がproduction.jsonと一致
- デスクトップRadioでは`initialCasting`がGUI設定のままでも、時刻0のCASTイベントと各Roleの最初の発話の`characterId`が台本指定に一致
- manifestのTurnに期待した`characterId`とProviderが記録されている
- manifestの出演・音声クレジットと投稿用概要欄が実際に生成された出演者・音声に一致している
- ArchiveにMP3、MP4、master、manifest、source、説明文がある
- iCloudには投稿用5ファイルだけがある
- ArchiveとDeliveryの投稿用ファイルhashが一致
- 再DeliveryでArchive hashが変わらない
