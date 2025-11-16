# where: sendgrid_mailer/tools/base.py
# what: Shared helper utilities for SendGrid tools (credentials, messaging, validation hooks).
# why: Avoid duplicated logic across transactional tool implementations.

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from .http_client import SendGridHttpClient

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class ProviderContext:
    api_key: str
    default_from_address: str | None = None
    default_from_name: str | None = None


class BaseSendGridTool(Tool):
    """Base class that takes care of credential loading and HTTP client creation."""

    def _load_provider_context(self) -> ProviderContext:
        credentials: dict[str, Any] = getattr(self.runtime, "credentials", {}) or {}
        api_key = (credentials.get("api_key") or "").strip()
        default_from_address = (credentials.get("default_from_address") or "").strip() or None
        default_from_name = (credentials.get("default_from_name") or "").strip() or None

        if not api_key:
            raise ValueError("SendGridのAPIキーを設定してください")

        return ProviderContext(
            api_key=api_key,
            default_from_address=default_from_address,
            default_from_name=default_from_name,
        )

    def _create_http_client(self, context: ProviderContext) -> SendGridHttpClient:
        """Create a SendGrid HTTP client from the provider context."""
        logger.debug("Creating SendGrid HTTP client")
        return SendGridHttpClient.from_context(context)

    # ---- Messaging helpers -------------------------------------------------

    def _create_text_message(self, text: str) -> ToolInvokeMessage:
        return self.create_text_message(text)

    def _create_json_message(self, payload: dict[str, Any]) -> ToolInvokeMessage:
        return self.create_json_message(payload)

    def _handle_error(self, error: Exception, action: str) -> list[ToolInvokeMessage]:
        logger.exception("Failed to %s: %s", action, error)
        hints: list[str] = []
        message = str(error)
        lowered = message.lower()
        
        # SendGridHttpErrorの場合は詳細情報を取得
        from .http_client import SendGridHttpError
        if isinstance(error, SendGridHttpError):
            # ステータスコードとエラーメッセージを取得
            status_code = error.status_code
            if status_code:
                message = f"SendGrid APIエラー (HTTP {status_code}): {error}"
            else:
                message = f"SendGrid APIエラー: {error}"
            
            # エラーボディに詳細情報が含まれている場合
            if hasattr(error, "body") and error.body:
                body_str = str(error.body)
                if body_str and len(body_str) > 0:
                    # JSON形式のエラーボディから詳細を抽出
                    try:
                        import json
                        body_json = json.loads(body_str)
                        if isinstance(body_json, dict) and "errors" in body_json:
                            errors = body_json["errors"]
                            if isinstance(errors, list) and len(errors) > 0:
                                error_details = []
                                for err in errors[:3]:  # 最大3件まで
                                    if isinstance(err, dict):
                                        err_msg = err.get("message", "")
                                        err_field = err.get("field", "")
                                        if err_msg:
                                            if err_field:
                                                error_details.append(f"{err_field}: {err_msg}")
                                            else:
                                                error_details.append(err_msg)
                                    elif isinstance(err, str):
                                        error_details.append(err)
                                if error_details:
                                    message += f"\n詳細: {'; '.join(error_details)}"
                    except (json.JSONDecodeError, ValueError):
                        # JSON解析に失敗した場合は生のテキストを使用
                        message += f"\n詳細: {body_str[:500]}"
        
        # エラーメッセージに基づいてヒントを追加
        if "401" in message or "403" in message:
            if "not authorized" in lowered or "authorized" in lowered or "not authorized to send mail" in lowered:
                hints.append("SendGridのAPIキーにメール送信権限がありません。")
                hints.append("SendGrid管理画面（Settings > API Keys）で、使用しているAPIキーに「Mail Send」権限が付与されているか確認してください。")
                hints.append("APIキーを作成する際は「Full Access」または「Restricted Access」で「Mail Send」権限を有効にしてください。")
            elif "authentication" in lowered or "api key" in lowered:
                hints.append("SendGridのAPIキーが無効です。APIキーを再確認してください")
            else:
                hints.append("SendGridのAPIキーを再確認してください")
        if "rate" in lowered or "429" in lowered:
            hints.append("短時間にリクエストしすぎている可能性があります。数秒待って再実行してください")
        if "attachment" in lowered:
            hints.append("添付ファイルの拡張子・サイズ・個数制限を確認してください")
        if "400" in message or "validation" in lowered or "invalid" in lowered:
            hints.append("リクエストパラメータの形式を確認してください（件名、本文、宛先など）")

        text = f"{action} に失敗しました: {message}"
        if hints:
            text += "\n\n" + "\n".join(f"ヒント: {hint}" for hint in hints)

        return [self._create_text_message(text)]
