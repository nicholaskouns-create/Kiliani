"""
Bibliotheca Vivens — IIIF 3.0 resource resolution

Resolves IIIF Presentation 3.0 and Image API resources from discovered
Drive files or external manifests. Portable, no external service required
for resolution logic.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


class IIIFResolver:
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get("iiif", {})

    def resolve_manifest(self, manifest_url: str) -> Dict[str, Any]:
        """Fetch and normalize an IIIF Presentation 3.0 manifest."""
        import requests
        resp = requests.get(manifest_url)
        resp.raise_for_status()
        return resp.json()

    def extract_canvases(self, manifest: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract canvas items from a Presentation 3.0 manifest."""
        items = manifest.get("items", [])
        canvases = []
        for item in items:
            if item.get("type") == "Canvas":
                canvases.append({
                    "id": item.get("id"),
                    "label": item.get("label"),
                    "width": item.get("width"),
                    "height": item.get("height"),
                    "items": item.get("items", []),
                })
        return canvases

    def build_image_url(self, service_id: str, region: str = "full", size: str = "max", rotation: str = "0", quality: str = "default", format: str = "jpg") -> str:
        """Construct an IIIF Image API URL."""
        return f"{service_id}/{region}/{size}/{rotation}/{quality}.{format}"

    def from_drive_file(self, file_meta: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Attempt to resolve IIIF if the Drive file is a manifest or image."""
        name = file_meta.get("name", "")
        if name.endswith(".json") and "manifest" in name.lower():
            # Caller would download and pass content
            return {"type": "manifest", "drive_id": file_meta["id"]}
        if file_meta.get("mimeType", "").startswith("image/"):
            return {"type": "image", "drive_id": file_meta["id"], "link": file_meta.get("webViewLink")}
        return None
