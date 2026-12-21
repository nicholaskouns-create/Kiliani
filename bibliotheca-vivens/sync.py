"""
Bibliotheca Vivens — Independent adapter execution

Orchestrates Drive discovery and independent consumption by GitHub, Linear,
Notion, and other destinations. Maintains local state for incremental runs.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List

from .drive import DriveAdapter
from .github import GitHubAdapter
from .linear import LinearAdapter
from .notion import NotionAdapter
from .iiif import IIIFResolver
from .annotations import AnnotationAdapter


class SyncOrchestrator:
    def __init__(self, config_path: str = "config.json"):
        with open(config_path) as f:
            self.config = json.load(f)
        self.state_path = Path(self.config.get("sync", {}).get("state_file", "state.json"))
        self.state = self._load_state()
        self.drive = DriveAdapter(self.config)
        self.github = GitHubAdapter(self.config)
        self.linear = LinearAdapter(self.config)
        self.notion = NotionAdapter(self.config)
        self.iiif = IIIFResolver(self.config)
        self.annotations = AnnotationAdapter(self.config)

    def _load_state(self) -> Dict[str, Any]:
        if self.state_path.exists():
            with open(self.state_path) as f:
                return json.load(f)
        return {"change_token": None, "known_ids": []}

    def _save_state(self) -> None:
        with open(self.state_path, "w") as f:
            json.dump(self.state, f, indent=2)

    def discover_incremental(self) -> List[Dict[str, Any]]:
        """Return new or changed files since last run."""
        changes = self.drive.get_changes(self.state.get("change_token"))
        new_records = []
        for change in changes.get("changes", []):
            if change.get("removed"):
                continue
            file = change.get("file")
            if file and file["id"] not in self.state["known_ids"]:
                new_records.append(file)
                self.state["known_ids"].append(file["id"])
        self.state["change_token"] = changes.get("newStartPageToken") or changes.get("nextPageToken")
        self._save_state()
        return new_records

    def full_discover(self) -> List[Dict[str, Any]]:
        """One-time full recursive discovery."""
        records = list(self.drive.recursive_discover())
        self.state["known_ids"] = [r["id"] for r in records]
        self._save_state()
        return records

    def run(self, full: bool = False) -> Dict[str, Any]:
        """Execute independent adapters against discovered records."""
        records = self.full_discover() if full else self.discover_incremental()
        results = {"discovered": len(records)}

        if records:
            # Independent consumers
            try:
                self.github.publish_records(records)
                results["github"] = "published"
            except Exception as e:
                results["github"] = str(e)

            try:
                self.linear.sync_discoveries(records)
                results["linear"] = "synced"
            except Exception as e:
                results["linear"] = str(e)

            try:
                self.notion.sync_notebook(records)
                results["notion"] = "synced"
            except Exception as e:
                results["notion"] = str(e)

        return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Bibliotheca Vivens sync")
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    orch = SyncOrchestrator(args.config)
    print(orch.run(full=args.full))
