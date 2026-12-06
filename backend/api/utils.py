from email.utils import parseaddr
from pathlib import Path

import requests
from django.conf import settings as django_settings
from django.core.mail import EmailMultiAlternatives


def resolve_dataset_path(filename: str) -> Path:
    """Resolve a dataset CSV path, checking `dataset/` at repo root first."""
    backend_dir = Path(__file__).resolve().parent.parent
    repo_root = backend_dir.parent
    candidates = [
        repo_root / 'dataset' / filename,
        repo_root / filename,
        backend_dir / filename,
    ]
    for path in candidates:
        if path.exists():
            return path
    return candidates[0]


def send_ventureiq_email(
    subject: str,
    text_body: str,
    recipient_email: str,
    html_body: str | None = None,
    reply_to: str | None = None,
) -> None:
    """Send an email via Brevo/Resend HTTPS API when configured, else Django email backend."""
    from_email = getattr(django_settings, 'DEFAULT_FROM_EMAIL', 'VentureIQ <noreply@ventureiq.com>')
    brevo_key = getattr(django_settings, 'BREVO_API_KEY', '').strip()
    resend_key = getattr(django_settings, 'RESEND_API_KEY', '').strip()

    if brevo_key:
        sender_name, sender_addr = parseaddr(from_email)
        payload = {
            'sender': {'name': sender_name or 'VentureIQ', 'email': sender_addr or from_email},
            'to': [{'email': recipient_email}],
            'subject': subject,
            'textContent': text_body,
        }
        if html_body:
            payload['htmlContent'] = html_body
        if reply_to:
            payload['replyTo'] = {'email': reply_to}
        resp = requests.post(
            'https://api.brevo.com/v3/smtp/email',
            headers={'api-key': brevo_key, 'Content-Type': 'application/json'},
            json=payload,
            timeout=15,
        )
        if not resp.ok:
            raise RuntimeError(f"Brevo API error {resp.status_code}: {resp.text}")
        return

    if resend_key:
        payload = {
            'from': from_email,
            'to': [recipient_email],
            'subject': subject,
            'text': text_body,
        }
        if html_body:
            payload['html'] = html_body
        if reply_to:
            payload['reply_to'] = reply_to
        resp = requests.post(
            'https://api.resend.com/emails',
            headers={'Authorization': f'Bearer {resend_key}', 'Content-Type': 'application/json'},
            json=payload,
            timeout=15,
        )
        if not resp.ok:
            raise RuntimeError(f"Resend API error {resp.status_code}: {resp.text}")
        return

    msg = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=from_email,
        to=[recipient_email],
        reply_to=[reply_to] if reply_to else None,
    )
    if html_body:
        msg.attach_alternative(html_body, 'text/html')
    msg.send(fail_silently=False)
