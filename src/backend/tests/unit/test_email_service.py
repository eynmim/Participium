from __future__ import annotations

import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from participium.services.email_service import (
    BaseEmailGateway,
    ConsoleEmailGateway,
    SmtpEmailGateway,
    build_email_gateway,
)

pytestmark = pytest.mark.unit


class TestBaseEmailGateway:
    def test_send_does_not_raise(self, capsys):
        gw = BaseEmailGateway()
        gw.send("r@example.com", "Subject", "Body")
        captured = capsys.readouterr()
        assert "Simulating" in captured.out


class TestConsoleEmailGateway:
    def test_send_writes_file(self, tmp_path):
        gw = ConsoleEmailGateway(outbox_dir=tmp_path, sender="sender@example.com")
        gw.send("r@example.com", "Hello", "World")
        files = list(tmp_path.iterdir())
        assert len(files) == 1
        content = files[0].read_text()
        assert "r@example.com" in content
        assert "Hello" in content
        assert "World" in content
        assert "sender@example.com" in content

    def test_send_creates_outbox_dir(self, tmp_path):
        outbox = tmp_path / "outbox"
        gw = ConsoleEmailGateway(outbox_dir=outbox, sender="s@example.com")
        assert outbox.exists()

    def test_send_multiple_emails_creates_multiple_files(self, tmp_path):
        gw = ConsoleEmailGateway(outbox_dir=tmp_path, sender="s@example.com")
        gw.send("a@example.com", "S1", "B1")
        gw.send("b@example.com", "S2", "B2")
        assert len(list(tmp_path.iterdir())) == 2


class TestSmtpEmailGateway:
    def test_send_without_tls_or_auth(self):
        gw = SmtpEmailGateway(
            host="mail.example.com", port=25,
            username=None, password=None,
            sender="sender@example.com", use_tls=False,
        )
        with patch("smtplib.SMTP") as mock_smtp_cls:
            mock_smtp = MagicMock()
            mock_smtp_cls.return_value.__enter__ = MagicMock(return_value=mock_smtp)
            mock_smtp_cls.return_value.__exit__ = MagicMock(return_value=False)
            gw.send("r@example.com", "Subject", "Body")
            mock_smtp.starttls.assert_not_called()
            mock_smtp.login.assert_not_called()
            mock_smtp.send_message.assert_called_once()

    def test_send_with_tls_and_auth(self):
        gw = SmtpEmailGateway(
            host="mail.example.com", port=587,
            username="user", password="pass",
            sender="sender@example.com", use_tls=True,
        )
        with patch("smtplib.SMTP") as mock_smtp_cls:
            mock_smtp = MagicMock()
            mock_smtp_cls.return_value.__enter__ = MagicMock(return_value=mock_smtp)
            mock_smtp_cls.return_value.__exit__ = MagicMock(return_value=False)
            gw.send("r@example.com", "Subject", "Body")
            mock_smtp.starttls.assert_called_once()
            mock_smtp.login.assert_called_once_with("user", "pass")
            mock_smtp.send_message.assert_called_once()

    def test_send_sets_correct_headers(self):
        gw = SmtpEmailGateway(
            host="mail.example.com", port=25,
            username=None, password=None,
            sender="sender@example.com", use_tls=False,
        )
        with patch("smtplib.SMTP") as mock_smtp_cls:
            mock_smtp = MagicMock()
            mock_smtp_cls.return_value.__enter__ = MagicMock(return_value=mock_smtp)
            mock_smtp_cls.return_value.__exit__ = MagicMock(return_value=False)
            gw.send("recipient@example.com", "Test Subject", "Test Body")
            sent_message = mock_smtp.send_message.call_args[0][0]
            assert sent_message["From"] == "sender@example.com"
            assert sent_message["To"] == "recipient@example.com"
            assert sent_message["Subject"] == "Test Subject"


class TestBuildEmailGateway:
    def test_returns_console_gateway_when_no_smtp(self, tmp_path):
        settings = MagicMock()
        settings.mail_backend = "console"
        settings.smtp_host = None
        settings.mail_outbox_dir = tmp_path
        settings.mail_from = "noreply@example.com"
        gw = build_email_gateway(settings)
        assert isinstance(gw, ConsoleEmailGateway)

    def test_returns_console_gateway_when_backend_not_smtp(self, tmp_path):
        settings = MagicMock()
        settings.mail_backend = "file"
        settings.smtp_host = "smtp.example.com"
        settings.mail_outbox_dir = tmp_path
        settings.mail_from = "noreply@example.com"
        gw = build_email_gateway(settings)
        assert isinstance(gw, ConsoleEmailGateway)

    def test_returns_smtp_gateway_when_configured(self):
        settings = MagicMock()
        settings.mail_backend = "smtp"
        settings.smtp_host = "mail.example.com"
        settings.smtp_port = 587
        settings.smtp_username = "user"
        settings.smtp_password = "pass"
        settings.mail_from = "noreply@example.com"
        settings.smtp_use_tls = True
        gw = build_email_gateway(settings)
        assert isinstance(gw, SmtpEmailGateway)
