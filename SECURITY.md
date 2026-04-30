# Security Policy

## Supported Scope

This project is currently maintained as a Windows desktop browser build based on Python and Qt WebEngine.

## Reporting

If you find a security issue, do not publish exploit details immediately in a public issue.

Open a private channel with the maintainer first, then provide:

- affected version
- reproduction steps
- impact
- screenshots or logs when relevant

## Current Security Notes

- Master password verification uses PBKDF2-HMAC-SHA256
- Windows DPAPI is used where available
- Private tabs use a separate off-the-record profile
- The built-in blocker is lightweight and not a full security product

See also:

- `docs/SECURITY_REVIEW.md`

