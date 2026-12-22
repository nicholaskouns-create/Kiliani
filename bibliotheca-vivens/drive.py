"""
Bibliotheca Vivens — Drive adapter

Recursive retrieval and incremental discovery of Google Drive resources.
Uses Drive REST API and Changes API. Private documents remain private.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Iterator, List, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


class DriveAdapter:
    def __init__(self, config: Dict[str, Any]):
        self.config = config["drive"]
        self.service = self._authenticate()

    def _authenticate(self):
        creds = None
        token_path = self.config.get("token_path", "token.json")
        credentials_path = self.config.get("credentials_path", "credentials.json")
        scopes = self.config.get("scopes", ["https://www.googleapis.com/auth/drive.readonly"])

        if os.environ.get("GOOGLE_TOKEN"):
            creds = Credentials.from_authorized_user_info(json.loads(os.environ["GOOGLE_TOKEN"]), scopes)
        elif os.path.exists(token_path):
            creds = Credentials.from_authorized_user_file(token_path, scopes)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(credentials_path, scopes)
                creds = flow.run_local_server(port=0)
            if not os.environ.get("GOOGLE_TOKEN"):  # a secret is never written to disk
                with open(token_path, "w") as token:
                    token.write(creds.to_json())

        return build("drive", "v3", credentials=creds)

    def list_files(self, folder_id: Optional[str] = None, page_token: Optional[str] = None) -> Dict[str, Any]:
        """List files in a folder or root."""
        query = f"'{folder_id}' in parents and trashed = false" if folder_id else "trashed = false"
        try:
            results = self.service.files().list(
                q=query,
                pageSize=self.config.get("page_size", 100),
                pageToken=page_token,
                fields="nextPageToken, files(id, name, mimeType, modifiedTime, parents, webViewLink, size, md5Checksum)",
            ).execute()
            return results
        except HttpError as error:
            raise RuntimeError(f"Drive API error: {error}") from error

    def recursive_discover(self, folder_id: Optional[str] = None) -> Iterator[Dict[str, Any]]:
        """Recursively yield all files under a folder."""
        folder_id = folder_id or self.config.get("root_folder_id")
        stack = [folder_id] if folder_id else [None]
        seen = set()

        while stack:
            current = stack.pop()
            page_token = None
            while True:
                result = self.list_files(current, page_token)
                for file in result.get("files", []):
                    fid = file["id"]
                    if fid in seen:
                        continue
                    seen.add(fid)
                    yield file
                    if file["mimeType"] == "application/vnd.google-apps.folder":
                        stack.append(fid)
                page_token = result.get("nextPageToken")
                if not page_token:
                    break

    def get_changes(self, page_token: Optional[str] = None) -> Dict[str, Any]:
        """Fetch incremental changes via Changes API."""
        if not page_token:
            start = self.service.changes().getStartPageToken().execute()
            page_token = start.get("startPageToken")

        try:
            changes = self.service.changes().list(
                pageToken=page_token,
                fields="nextPageToken, newStartPageToken, changes(fileId, removed, file(id, name, mimeType, modifiedTime, parents, webViewLink))",
                includeRemoved=True,
            ).execute()
            return changes
        except HttpError as error:
            raise RuntimeError(f"Changes API error: {error}") from error

    def get_file_metadata(self, file_id: str) -> Dict[str, Any]:
        try:
            return self.service.files().get(
                fileId=file_id,
                fields="id, name, mimeType, modifiedTime, parents, webViewLink, size, md5Checksum, description",
            ).execute()
        except HttpError as error:
            raise RuntimeError(f"File metadata error: {error}") from error

    def download_file(self, file_id: str, dest_path: str) -> None:
        """Download binary content of a file."""
        request = self.service.files().get_media(fileId=file_id)
        # Implementation of media download left as exercise; use MediaIoBaseDownload in production.
        raise NotImplementedError("Use googleapiclient.http.MediaIoBaseDownload for full download.")
