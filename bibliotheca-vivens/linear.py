"""
Bibliotheca Vivens — Linear adapter

Synchronizes research tasks and discoveries as Linear issues.
Uses GraphQL API. Independent consumption of discovered records.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import requests


class LinearAdapter:
    def __init__(self, config: Dict[str, Any]):
        self.config = config["linear"]
        self.api_key = self.config.get("api_key")
        self.team_id = self.config.get("team_id")
        self.endpoint = "https://api.linear.app/graphql"
        self.headers = {
            "Authorization": self.api_key or "",
            "Content-Type": "application/json",
        }

    def _graphql(self, query: str, variables: Optional[Dict] = None) -> Dict[str, Any]:
        payload = {"query": query, "variables": variables or {}}
        resp = requests.post(self.endpoint, json=payload, headers=self.headers)
        resp.raise_for_status()
        data = resp.json()
        if "errors" in data:
            raise RuntimeError(data["errors"])
        return data.get("data", {})

    def create_issue(self, title: str, description: str, project_id: Optional[str] = None) -> Dict[str, Any]:
        """Create a research task from a discovered document."""
        mutation = """
        mutation IssueCreate($input: IssueCreateInput!) {
          issueCreate(input: $input) {
            success
            issue { id identifier title url }
          }
        }
        """
        variables = {
            "input": {
                "teamId": self.team_id,
                "title": title,
                "description": description,
                "projectId": project_id or self.config.get("project_id"),
            }
        }
        return self._graphql(mutation, variables)

    def sync_discoveries(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create issues for new documentary material."""
        created = []
        for rec in records:
            title = f"Review: {rec.get('name', rec.get('id', 'unknown'))}"
            desc = f"Drive ID: {rec.get('id')}\nLink: {rec.get('webViewLink')}\nModified: {rec.get('modifiedTime')}"
            result = self.create_issue(title, desc)
            created.append(result)
        return created
