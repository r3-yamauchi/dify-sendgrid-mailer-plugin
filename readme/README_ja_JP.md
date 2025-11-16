# sendgrid_mailer

**作成者:** r3-yamauchi  
**バージョン:** 0.0.1  
**タイプ:** tool

[English](https://github.com/r3-yamauchi/dify-sendgrid-mailer-plugin/blob/main/README.md) | 日本語

> ⚠️ **注意: このプラグインは非公式です**  
> このプラグインは sendgrid の提供元が開発・保守しているものではありません。コミュニティによって開発された非公式のプラグインです。ご利用は自己責任でお願いいたします。

## 概要

`sendgrid_mailer` は、sendgrid メールサービスの REST API を使用してメールを送信できる Dify 用ツール・プラグインです。
添付ファイル付きのトランザクション/バルクメールを送信できます。

[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/r3-yamauchi/dify-sendgrid-mailer-plugin)

## 特長

- **トランザクションメールツール**: `send_transactional_email` (即時送信、CC/BCC対応、添付ファイル対応) を提供。
- **添付ファイル対応**: メールへの添付ファイル機能を完全サポート（最大10件、合計10MBまで）。
- **直接 REST API 呼び出し**: 公式 sendgrid SDK への依存なし。リトライロジックとレート制限ハンドリングを内蔵した HTTP クライアントを使用。
- **添付ガードレール**: 禁止拡張子（.exe/.bat/.js/.vbs/.zip/.gz/.dll/.scr）を事前にブロックし、1通あたり最大10件・合計10MBまでに制限。
- **宛先バリデーション**: トランザクションメールは最大1000件（TO、CC、BCCそれぞれ）に対応。重複や空行は自動除去。
- **セキュリティ**: デバッグログを適切にサニタイズし、本番環境での機密情報漏洩を防止。
- **資格情報チェック**: `api_key` を Provider 設定時に検証し、初期化エラーを早期発見。

## 前提条件

- プラグイン機能が有効な Dify インスタンス
- sendgrid アカウントと API 利用権限
- APIキー (`api_key`) - "SG."で始まる形式
- 任意: 既定の From アドレス/名前

## プロバイダー設定

| キー | 必須 | 説明 |
| --- | --- | --- |
| `api_key` | ✅ | SendGrid REST API認証に使用するAPIキー（"SG."で始まる形式）。
| `default_from_address` | ❌ | ツール全体の既定Fromアドレス。
| `default_from_name` | ❌ | From表示名の既定値。

## ツール

### `send_transactional_email`
- 内容: 単一の即時配信メールを送信。テキスト/HTMLどちらか一方は必須。CC/BCC対応。
- 入力: `to`(≤1000件), `cc`(≤1000件), `bcc`(≤1000件), `subject`, `text_body`/`html_body`, `attachments`(≤10件, 合計≤10MB), `custom_headers`, `reply_to`。
- 出力: `message_id`, 宛先サマリー（TO、CC、BCC含む）, 添付サマリー。

## ライセンス

MIT License
