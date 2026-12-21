"""
Bibliotheca Vivens — GitHub adapter

Repository and viewer integration. Publishes discovered records as JSON
artifacts or triggers viewer updates without migrating originals.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import requests


class GitHubAdapter:
    def __init__(self, config: Dict[str, Any]):
        self.config = config["github"]
        self.token = self.config.get("token")
        self.owner = self.config["owner"]
        self.repo = self.config["repo"]
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {self.token}" if self.token else "",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def _request(self, method: str, path: str, **kwargs) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        resp = requests.request(method, url, headers=self.headers, **kwargs)
        resp.raise_for_status()
        return resp.json() if resp.content else {}

    def create_or_update_file(self, path: str, content: str, message: str, branch: Optional[str] = None, sha: Optional[str] = None) -> Dict[str, Any]:
        """Create or update a file in the repository."""
        branch = branch or self.config.get("branch", "main")
        body = {
            "message": message,
            "content": content,  # base64 expected by API; caller must encode
            "branch": branch,
        }
        if sha:
            body["sha"] = sha
        return self._request("PUT", f"/repos/{self.owner}/{self.repo}/contents/{path}", json=body)

    def get_file(self, path: str, ref: Optional[str] = None) -> Dict[str, Any]:
        params = {"ref": ref} if ref else {}
        return self._request("GET", f"/repos/{self.owner}/{self.repo}/contents/{path}", params=params)

    def dispatch_workflow(self, workflow_id: str, ref: str = "main", inputs: Optional[Dict] = None) -> Dict[str, Any]:
        """Trigger a GitHub Actions workflow."""
        body = {"ref": ref}
        if inputs:
            body["inputs"] = inputs
        return self._request("POST", f"/repos/{self.owner}/{self.repo}/actions/workflows/{workflow_id}/dispatches", json=body)

    def publish_records(self, records: List[Dict[str, Any]], path: str = "docs/assets/bibliotheca-discovered.json") -> None:
        """Publish a JSON catalogue of discovered records for viewers."""
        content = json.dumps({"schema": "bibliotheca.vivens.records.v1", "records": records}, indent=2)
        # In production: base64 encode and handle SHA for updates.
        print(f"Would publish {len(records)} records to {path}")
        # self.create_or_update_file(path, base64.b64encode(content.encode()).decode(), "Update discovered records")
