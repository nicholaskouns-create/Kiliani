"""
Bibliotheca Vivens — Independent adapter execution

Orchestrates Drive discovery and independent consumption by GitHub, Linear,
Notion, and other destinations. Maintains local state for incremental runs.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, List

# The folder name has a hyphen, so it runs as a script (python -m sync) and is
# imported as a package elsewhere. Both routes work.
try:
    from .drive import DriveAdapter, DriveKeyError
    from .github import GitHubAdapter
    from .linear import LinearAdapter
    from .notion import NotionAdapter
    from .iiif import IIIFResolver
    from .annotations import AnnotationAdapter
except ImportError:
    from drive import DriveAdapter, DriveKeyError
    from github import GitHubAdapter
    from linear import LinearAdapter
    from notion import NotionAdapter
    from iiif import IIIFResolver
    from annotations import AnnotationAdapter


def fingerprint(file_id: str) -> str:
    """state.json is committed to a public repository, and a Drive ID opens any file
    shared by link, so only a one-way SHA-256 of each ID is stored."""
    return hashlib.sha256(file_id.encode()).hexdigest()


def load_config(path: str) -> Dict[str, Any]:
    """config.json when present, otherwise the example, with secrets from the environment."""
    source = Path(path) if Path(path).exists() else Path(__file__).with_name("config.example.json")
    config = json.loads(source.read_text())
    config["linear"]["api_key"] = os.environ.get("LINEAR_API_KEY") or config["linear"].get("api_key")
    config["notion"]["token"] = os.environ.get("NOTION_TOKEN") or config["notion"].get("token")
    return config


def drive_connected(config: Dict[str, Any]) -> bool:
    drive = config["drive"]
    return bool(os.environ.get("GOOGLE_TOKEN")) or any(os.path.exists(drive.get(k, "")) for k in ("token_path", "credentials_path"))


class SyncOrchestrator:
    def __init__(self, config_path: str = "config.json"):
        self.config = load_config(config_path)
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
        if not self.state.get("change_token"):  # first run: take everything already there
            token = self.drive.start_token()
            records = self.full_discover()
            self.state["change_token"] = token
            self._save_state()
            return records
        changes = self.drive.get_changes(self.state["change_token"])
        new_records = []
        for change in changes.get("changes", []):
            if change.get("removed"):
                continue
            file = change.get("file")
            if file and fingerprint(file["id"]) not in self.state["known_ids"]:
                new_records.append(file)
                self.state["known_ids"].append(fingerprint(file["id"]))
        self.state["change_token"] = changes.get("newStartPageToken") or changes.get("nextPageToken")
        self._save_state()
        return new_records

    def full_discover(self) -> List[Dict[str, Any]]:
        """One-time full recursive discovery."""
        records = list(self.drive.recursive_discover())
        self.state["known_ids"] = [fingerprint(r["id"]) for r in records]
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
                results["github"] = "dry run, nothing published"
            except Exception as e:
                results["github"] = str(e)

            try:
                if self.linear.api_key and self.linear.team_id:
                    self.linear.sync_discoveries(records)
                    results["linear"] = "synced"
                else:
                    results["linear"] = "not connected"
            except Exception as e:
                results["linear"] = str(e)

            try:
                if self.notion.token and self.notion.database_id:
                    self.notion.sync_notebook(records)
                    results["notion"] = "synced"
                else:
                    results["notion"] = "not connected"
            except Exception as e:
                results["notion"] = str(e)

        return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Bibliotheca Vivens sync")
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    if not drive_connected(load_config(args.config)):
        print("::warning title=Google Drive is not connected::Nothing was read or synced. Add the repository secret GOOGLE_TOKEN to connect it.")
        raise SystemExit(0)
    try:
        orch = SyncOrchestrator(args.config)
    except DriveKeyError as error:
        print(f"::notice title=Google Drive is not connected::Nothing was read or synced. {error}")
        raise SystemExit(0)
    print(orch.run(full=args.full))
