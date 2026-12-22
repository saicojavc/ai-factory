# Índice · security

- `security/client-side-encryption.md` — **Encrypt data client-side with WebCrypto**: Use the Web Cryptography API (`crypto.subtle`) to establish shared secrets over untrusted networks using quantum-resistant Key Enc
- `security/digital-signatures.md` — **Sign and verify data with WebCrypto**: Use the Web Cryptography API (`crypto.subtle`) to sign and verify messages, tokens, or artifacts in the browser using quantum-resi
- `security/local-network-access.md` — **Local Network Access**: When a web application served from a `public` origin (or an intranet `local` origin) connects to a user's private local network (s
- `security/passkey-authentication.md` — **Passkey Authentication**: This guide details how to implement returning user authentication using discoverable credentials, both through explicit button tri
- `security/passkey-conditional-create.md` — **Passkey Conditional Create (Post-Login Promotion)**: This guide details how to automatically and silently register a passkey for a user immediately after a successful password-based s
- `security/passkey-management.md` — **Passkey Management**: This guide details how to enable users to view, rename, and delete their registered passkeys while keeping saved credentials and u
- `security/passkey-reauthentication.md` — **Passkey Reauthentication**: This delta-focused guide details how to implement step-up authentication or re-verification for a signed-in user before they perfo
- `security/passkey-registration.md` — **Passkey Registration**: This guide details how to enable users to register a passkey for their account, providing a highly secure, phishing-resistant pass
- `security/passkeys.md` — **Passkeys Orientation**: This guide provides high-density, action-oriented orientation for implementing secure, framework-agnostic passkey authentication a
- `security/quick-sign-ins.md` — **Quick sign-ins with immediate UI mode**: Navigating an unauthenticated user to a dedicated sign-in page when they click a "Sign in" link, start checkout, save an item to f
- `security/restrict-outbound-connections.md` — **Restrict outbound network connections with Connection Allowlists**: The `Connection-Allowlist` HTTP response header restricts a document or worker to communicating only with an explicit list of netw
- `security/sanitize-untrusted-html.md` — **Sanitizing Untrusted HTML**: Safely displaying user-generated HTML is a common security challenge. The native **Sanitizer API** provides a built-in, browser-op
- `security/secure-external-subresources.md` — **Secure external subresources with Subresource Integrity, CORS, and Referrer Policy**: When loading scripts, stylesheets, fonts, or images from third-party CDNs or external origins, verify their cryptographic integrit
- `security/security.md` — **Web Security**: Guidelines for implementing preventative security measures on the web safely and incrementally.
- `security/trusted-types.md` — **Prevent DOM-based XSS attacks with Trusted Types**: Trusted Types is a security feature that helps prevent DOM-based Cross-Site Scripting (DOM XSS) by requiring that data being passe
- `security/validate-origins.md` — **Compare and validate web origins and sites**: While comparing `event.origin` against a fixed, port-normalized string literal (such as `event.origin === 'https://app.example.com
- `security/verify-email-ownership.md` — **Verify email address ownership**: When collecting an email address during sign-up, sign-in, checkout, or account recovery, verifying ownership traditionally require
