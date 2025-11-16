# sendgrid_mailer

**Author:** r3-yamauchi  
**Version:** 0.0.1  
**Type:** tool

English | [Japanese](https://github.com/r3-yamauchi/dify-sendgrid-mailer-plugin/blob/main/readme/README_ja_JP.md)

> ⚠️ **Note: This is an unofficial plugin**  
> This plugin is not developed or maintained by sendgrid's official provider. It is a community-developed plugin created by independent developers. Use at your own discretion.

## Description

`sendgrid_mailer` provides direct REST API integration with sendgrid email service for Dify workflows. Send transactional alerts or bulk campaigns with attachments without requiring the official Python SDK. This implementation uses the `requests` library to call sendgrid APIs directly, making it compatible with restricted Dify environments.

The source code of this plugin is available in the [GitHub repository](https://github.com/r3-yamauchi/dify-sendgrid-mailer-plugin).

[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/r3-yamauchi/dify-sendgrid-mailer-plugin)

## Highlights

- **Transactional email tool**: `send_transactional_email` for instant notifications with CC/BCC support and attachment support.
- **Attachment support**: Full support for email attachments (up to 10 files, total ≤10 MB) with validation and security checks.
- **Attachment guardrails**: rejects disallowed extensions (`.exe`, `.bat`, `.js`, `.vbs`, `.zip`, `.gz`, `.dll`, `.scr`), enforces ≤10 files, and ensures the aggregated size stays under 10 MB limit.
- **Credential safety**: `api_key` is validated up front, and every tool inherits the same initialization logic.
- **Direct REST API**: No dependency on the official sendgrid SDK. Uses HTTP client with built-in retry logic and rate-limit handling.
- **Security**: Debug logs are properly sanitized to prevent sensitive information leakage in production environments.
- **Test scaffolding**: pytest suites stub HTTP requests to verify mapping logic without hitting the real API.

## Provider Setup

1. Upload/package the plugin in Dify.
2. Configure credentials:
   - `api_key` *(secret, required)* – SendGrid API key (starts with "SG.").
   - `default_from_address` *(optional)* – fallback From address.
   - `default_from_name` *(optional)* – fallback display name.
3. Drop the tools into your workflow nodes and map parameters.

## Tools

### `send_transactional_email`
- Inputs: recipients array (≤1000 for TO, CC, BCC each), subject, text and/or HTML body, optional from/reply-to overrides, custom headers, CC/BCC recipients, and up to 10 attachments.
- Outputs: `message_id`, recipient echo (including CC/BCC), attachment summary, human-readable status.

## Attachment & Recipient Rules

- Attachments: ≤10 files, total size ≤10 MB per message, restricted extensions blocked before the API call.
- Recipients: transactional tool allows up to 1000 addresses per invocation (TO, CC, BCC each).

## License

MIT License — full text in `LICENSE`.
