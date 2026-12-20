# KabeRadio制作ルール

## 新規制作前に確認すること

- 台本・画案を作る前に [提案・先行実装の制作台帳](docs/production-adoption-register.md) と、対象の制作ルール・関連開発ナレッジを読む。
- 対象回に当てはまる項目は、**採否・理由を制作メモに記録**し、採用時は使う手順と完成版の確認箇所まで引き継ぐ。提案・単体試作・既定を混同しない。再利用できる提案や実装は作業を終える前に台帳へ戻す。

## 本編サムネイルとエンドカード

- 台本別の画像制作は [壁ラジのサムネイル・エンドカード生成ルール](docs/thumbnail-and-endcard-generation-v1.md) を参照する。
- 完成したキャラクター立ち絵は本人らしさの参照に使う。表情・視線・顔の向き・ポーズ・画角は、台本の会話に合わせて新しく指定する。
- 専用サムネイルには対象回の出演キャラを最低1人入れ、手や小物、目線、奥行きの整合を最終確認する。

## アーカイブス台本のGitHub保存

2026-10-24のユーザー指定により、壁ラジアーカイブス台本の作成依頼は原則としてGitHub既定ブランチへの保存（commit/push）まで含む。毎回の追加確認は不要。「ローカルのみ」「pushしない」等の明示指定があれば優先する。

- 現行の制作契約と手順は `docs/archives-script-contract-v1.md` と `prompts/chatgpt-archives-v1.md` を参照する。
- 作成した台本と必要な一覧・制作ルールのみを対象にし、無関係な作業中の変更は含めない。
- 出典Turn・CAST・Parser・重複・公開可能な情報だけであることを確認して保存する。
- リモートの保存コミットとファイルを確認して完了報告する。PRのみの場合は既定ブランチ未反映と明記する。
- 音声生成・レンダー・投稿・予約公開はこの保存依頼には含まない。

## 公開状態の同期

公開状態の正本は各Episodeの `publication.json`（アップロード側が記録する）。`production.json` の `publish` は作成時の初期値 `false` のままでは実態とズレるため、公開を確認したら `tools/sync_publish_status.py` を実行し、`production.json.publish` の同期を同じコミットに含めること。

- スクリプトは `publication.json` が公開を示す場合だけ `false → true` へ更新する（YouTubeは `actualPrivacy: public`、または `private` でも `publishAt` が過去。Spotifyは `status: published`）。
- 逆向きの不一致（production が `true` で publication が非公開）はスクリプトでは自動修正せず、警告として人が確認する。

## YouTube本編の投稿

通常は手動で投稿する。ユーザーから自動投稿を依頼された場合は、[放送局への公開引き継ぎ](docs/station-publication-handoff.md)の自動投稿ルールに従い、話数と「壁ラジ」プレイリストを確認してから本編を送信する。
