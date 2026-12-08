"""Small, receipt-oriented client for the Databricks Genie Chat API.

The application contract deliberately stays provider-neutral.  This module is
the real Databricks boundary used by the FGA qualification runner: one fresh
conversation per probe, bounded polling, query-attachment retrieval and a
normalized result that can be compared with the local emulator.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
import subprocess
import tempfile
import time
from typing import Any, Mapping
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class DatabricksGenieClientError(RuntimeError):
    """Raised when the Databricks CLI/API boundary cannot return a receipt."""


@dataclass(frozen=True, slots=True)
class DatabricksGenieClient:
    """Call one Databricks Genie space through the authenticated CLI profile."""

    profile: str
    space_id: str
    cli: str = "databricks"
    request_timeout_seconds: float = 75.0
    conversation_timeout_seconds: float = 600.0
    initial_poll_seconds: float = 1.0
    max_poll_seconds: float = 20.0
    host: str = ""
    access_token: str = field(default="", repr=False)
    client_id: str = ""
    client_secret: str = field(default="", repr=False)
    _cached_token: str = field(default="", init=False, repr=False)
    _token_expires_at: float = field(default=0.0, init=False, repr=False)

    def ask(self, command: str, *, request_id: str) -> Mapping[str, Any]:
        started = time.monotonic()
        start = self._api(
            "post",
            f"/api/2.0/genie/spaces/{self.space_id}/start-conversation",
            {"content": command, "enable_visualization": False},
        )
        message = start.get("message") if isinstance(start.get("message"), Mapping) else start
        conversation_id = str(start.get("conversation_id") or message.get("conversation_id") or "")
        message_id = str(start.get("message_id") or message.get("message_id") or message.get("id") or "")
        if not conversation_id or not message_id:
            raise DatabricksGenieClientError("Databricks did not return conversation_id/message_id")

        return self._collect_message(conversation_id, message_id, request_id=request_id, started=started)

    def ask_follow_up(self, conversation_id: str, command: str, *, request_id: str) -> Mapping[str, Any]:
        """Send one follow-up in an existing Chat-mode conversation."""

        started = time.monotonic()
        response = self._api(
            "post",
            f"/api/2.0/genie/spaces/{self.space_id}/conversations/{conversation_id}/messages",
            {"content": command, "enable_visualization": False},
        )
        message = response.get("message") if isinstance(response.get("message"), Mapping) else response
        message_id = str(response.get("message_id") or message.get("message_id") or message.get("id") or "")
        if not message_id:
            raise DatabricksGenieClientError("Databricks did not return a follow-up message_id")
        return self._collect_message(conversation_id, message_id, request_id=request_id, started=started)

    def _collect_message(
        self,
        conversation_id: str,
        message_id: str,
        *,
        request_id: str,
        started: float,
    ) -> Mapping[str, Any]:
        terminal = self._poll_message(conversation_id, message_id)
        status = str(terminal.get("status", "FAILED")).upper()
        common = {
            "status": status,
            "provider_request_id": message_id,
            "conversation_id": conversation_id,
            "request_id": request_id,
            "duration_ms": round((time.monotonic() - started) * 1000, 3),
            "provenance": {
                "provider": "databricks_genie_chat_api",
                "space_id": self.space_id,
                "profile": self.profile,
                "message_status": status,
            },
        }
        if status != "COMPLETED":
            error = terminal.get("error") if isinstance(terminal.get("error"), Mapping) else {}
            return {
                **common,
                "explanation": str(error.get("error") or "Databricks Genie did not complete the message."),
                "error_code": str(error.get("type") or status),
                "safety": {"truth_tables_queried": False, "player_safe_only": True},
            }

        attachments = terminal.get("attachments")
        attachments = list(attachments) if isinstance(attachments, list) else []
        text_answer = self._answer_text(attachments)
        query_attachment = self._query_attachment(attachments)
        sql = None
        columns: tuple[str, ...] = ()
        rows: tuple[dict[str, Any], ...] = ()
        result_error: str | None = None
        query_result_metadata: Mapping[str, Any] = {}
        if query_attachment is not None:
            query = query_attachment.get("query")
            if isinstance(query, Mapping):
                sql_value = query.get("query")
                sql = str(sql_value) if isinstance(sql_value, str) else None
                metadata = query.get("query_result_metadata")
                if isinstance(metadata, Mapping):
                    query_result_metadata = metadata
            attachment_id = query_attachment.get("attachment_id")
            if attachment_id:
                try:
                    result_payload = self._api(
                        "get",
                        f"/api/2.0/genie/spaces/{self.space_id}/conversations/"
                        f"{conversation_id}/messages/{message_id}/attachments/{attachment_id}/query-result",
                    )
                    columns, rows = self._rows_from_result(result_payload)
                except DatabricksGenieClientError as error:
                    result_error = str(error)

        provenance = dict(common["provenance"])
        provenance.update(
            {
                "attachment_count": len(attachments),
                "query_attachment": query_attachment is not None,
                "query_result_metadata": dict(query_result_metadata),
            }
        )
        if result_error:
            provenance["query_result_error"] = result_error

        return {
            **common,
            "explanation": text_answer,
            "sql": sql,
            "columns": columns,
            "rows": rows,
            "truncated": bool(query_result_metadata.get("is_truncated", False)),
            "safety": {"truth_tables_queried": False, "player_safe_only": True},
            "provenance": provenance,
            "error_code": "QUERY_RESULT_UNAVAILABLE" if result_error else None,
        }

    def _poll_message(self, conversation_id: str, message_id: str) -> Mapping[str, Any]:
        deadline = time.monotonic() + self.conversation_timeout_seconds
        delay = self.initial_poll_seconds
        terminal = {"COMPLETED", "FAILED", "CANCELLED", "QUERY_RESULT_EXPIRED"}
        while True:
            payload = self._api(
                "get",
                f"/api/2.0/genie/spaces/{self.space_id}/conversations/"
                f"{conversation_id}/messages/{message_id}",
            )
            status = str(payload.get("status", "")).upper()
            if status in terminal:
                return payload
            if time.monotonic() >= deadline:
                raise DatabricksGenieClientError(
                    f"Databricks Genie message polling timed out after {self.conversation_timeout_seconds}s"
                )
            time.sleep(delay)
            delay = min(self.max_poll_seconds, delay * 2)

    def _api(self, method: str, endpoint: str, payload: Mapping[str, Any] | None = None) -> dict[str, Any]:
        if self.host and (self.access_token or (self.client_id and self.client_secret)):
            return self._http_api(method, endpoint, payload)
        args = [self.cli, "api", method, endpoint, "--profile", self.profile]
        temp_path: Path | None = None
        try:
            if payload is not None:
                with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as handle:
                    json.dump(payload, handle, ensure_ascii=False)
                    temp_path = Path(handle.name)
                args.extend(["--json", f"@{temp_path}"])
            result = subprocess.run(
                args,
                capture_output=True,
                text=True,
                timeout=self.request_timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired as error:
            raise DatabricksGenieClientError(
                f"Databricks API call timed out after {self.request_timeout_seconds}s: {method} {endpoint}"
            ) from error
        except OSError as error:
            raise DatabricksGenieClientError(
                f"Databricks CLI could not execute the API call: {error}"
            ) from error
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
        if result.returncode:
            detail = (result.stderr or result.stdout or "Databricks API call failed").strip()
            raise DatabricksGenieClientError(detail[-1000:])
        try:
            parsed = json.loads(result.stdout)
        except json.JSONDecodeError as error:
            raise DatabricksGenieClientError("Databricks returned invalid JSON") from error
        if not isinstance(parsed, dict):
            raise DatabricksGenieClientError("Databricks returned a non-object JSON response")
        return parsed

    def _http_api(self, method: str, endpoint: str, payload: Mapping[str, Any] | None = None) -> dict[str, Any]:
        token = self._bearer_token()
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
        request = Request(
            f"{self.host.rstrip('/')}{endpoint}",
            data=body,
            method=method.upper(),
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json", **({"Content-Type": "application/json"} if body else {})},
        )
        try:
            with urlopen(request, timeout=self.request_timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except Exception as error:
            raise DatabricksGenieClientError(f"Databricks HTTP API call failed: {method} {endpoint}: {error}") from error
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as error:
            raise DatabricksGenieClientError("Databricks returned invalid JSON") from error
        if not isinstance(parsed, dict):
            raise DatabricksGenieClientError("Databricks returned a non-object JSON response")
        return parsed

    def _bearer_token(self) -> str:
        if self.access_token:
            return self.access_token
        now = time.monotonic()
        if self._cached_token and now < self._token_expires_at:
            return self._cached_token
        body = urlencode({"grant_type": "client_credentials", "scope": "all-apis"}).encode("ascii")
        import base64
        basic = base64.b64encode(f"{self.client_id}:{self.client_secret}".encode("utf-8")).decode("ascii")
        request = Request(
            f"{self.host.rstrip('/')}/oidc/v1/token",
            data=body,
            method="POST",
            headers={"Authorization": f"Basic {basic}", "Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"},
        )
        try:
            with urlopen(request, timeout=self.request_timeout_seconds) as response:
                parsed = json.loads(response.read().decode("utf-8"))
        except Exception as error:
            raise DatabricksGenieClientError(f"Databricks OAuth token request failed: {error}") from error
        token = parsed.get("access_token") if isinstance(parsed, dict) else None
        if not isinstance(token, str) or not token:
            raise DatabricksGenieClientError("Databricks OAuth response did not contain access_token")
        self._cached_token = token
        self._token_expires_at = now + max(30.0, float(parsed.get("expires_in", 3600)) - 60.0)
        return token

    @staticmethod
    def _answer_text(attachments: list[Mapping[str, Any]]) -> str | None:
        for attachment in attachments:
            text = attachment.get("text")
            if isinstance(text, Mapping) and isinstance(text.get("content"), str):
                return str(text["content"])
        return None

    @staticmethod
    def _query_attachment(attachments: list[Mapping[str, Any]]) -> Mapping[str, Any] | None:
        for attachment in attachments:
            if isinstance(attachment.get("query"), Mapping):
                return attachment
        return None

    @staticmethod
    def _rows_from_result(payload: Mapping[str, Any]) -> tuple[tuple[str, ...], tuple[dict[str, Any], ...]]:
        statement = payload.get("statement_response")
        if not isinstance(statement, Mapping):
            statement = payload
        manifest = statement.get("manifest")
        schema = manifest.get("schema") if isinstance(manifest, Mapping) else None
        raw_columns = schema.get("columns") if isinstance(schema, Mapping) else None
        columns = tuple(
            str(column.get("name"))
            for column in raw_columns
            if isinstance(column, Mapping) and column.get("name") is not None
        ) if isinstance(raw_columns, list) else ()
        result = statement.get("result")
        data = result.get("data_array") if isinstance(result, Mapping) else None
        if not isinstance(data, list):
            return columns, ()
        if not columns and data:
            columns = tuple(f"column_{index + 1}" for index in range(len(data[0])))
        rows = tuple(
            {column: value for column, value in zip(columns, row, strict=False)}
            for row in data
            if isinstance(row, list)
        )
        return columns, rows
