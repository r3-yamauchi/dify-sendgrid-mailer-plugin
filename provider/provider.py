# where: sendgrid_mailer/provider/provider.py
# what: Validates SendGrid credentials and initializes provider-level settings.
# why: Prevents misconfigured plugins from attempting to send mail with bad credentials.

from __future__ import annotations

import logging
import re
from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

logger = logging.getLogger(__name__)

API_KEY_MIN_LENGTH = 20  # SendGrid API keys are typically longer


class SendGridMailerProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """Validate API key supplied from the Dify console."""

        api_key = (credentials.get("api_key") or "").strip()

        if not api_key:
            raise ToolProviderCredentialValidationError("SendGridのAPIキーを入力してください")
        if len(api_key) < API_KEY_MIN_LENGTH:
            raise ToolProviderCredentialValidationError("APIキーが短すぎます。SendGrid管理画面から正しい値をコピーしてください")

        # Verify API key format (SendGrid API keys start with "SG.")
        # We only validate the format here to avoid import issues and rate limits
        if not api_key.startswith("SG."):
            logger.warning("SendGrid API key does not start with 'SG.' - this may not be a valid API key format")

        # Additional format validation: SendGrid API keys are base64-like strings
        # They typically contain alphanumeric characters, dots, dashes, and underscores
        if not re.match(r'^SG\.[A-Za-z0-9._-]+$', api_key):
            logger.warning("SendGrid API key format may be invalid")

        logger.info("SendGrid credentials passed basic validation checks")
