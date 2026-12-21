"""
Bibliotheca Vivens — Notion adapter

Updates living research notebooks with links to original documentary witnesses.
Uses Notion API. Does not migrate files.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import requests


class NotionAdapter:
    def __init__(self, config: Dict[str, Any]):
        self.config = config["notion"]
        self.token = self.config.get("token")
        self.database_id = self.config.get("database_id")
        self.base_url = "https://api.notion.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.token}" if self.token else "",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json",
        }

    def _request(self, method: str, path: str, **kwargs) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        resp = requests.request(method, url, headers=self.headers, **kwargs)
        resp.raise_for_status()
        return resp.json()

    def create_page(self, properties: Dict[str, Any], children: Optional[List[Dict]] = None) -> Dict[str, Any]:
        body = {
            "parent": {"database_id": self.database_id},
            "properties": properties,
        }
        if children:
            body["children"] = children
        return self._request("POST", "/pages", json=body)

    def sync_notebook(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Add or update pages linking to Drive originals."""
        pages = []
        for rec in records:
            properties = {
                "Name": {"title": [{"text": {"content": rec.get("name", "Untitled")}}]},
                "Drive ID": {"rich_text": [{"text": {"content": rec.get("id", "")}}]},
                "Link": {"url": rec.get("webViewLink")},
                "Modified": {"date": {"start": rec.get("modifiedTime")}},
            }
            page = self.create_page(properties)
            pages.append(page)
        return pages
