"""
Bibliotheca Vivens — W3C Web Annotation interoperability

Produces and consumes W3C Web Annotation Data Model annotations linking
Drive resources, IIIF canvases, and research notes.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional


class AnnotationAdapter:
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def create_annotation(self, target: str, body: str, motivation: str = "commenting", creator: str = "Bibliotheca Vivens") -> Dict[str, Any]:
        """Create a Web Annotation."""
        return {
            "@context": "http://www.w3.org/ns/anno.jsonld",
            "id": f"urn:uuid:{uuid.uuid4()}",
            "type": "Annotation",
            "motivation": motivation,
            "body": {"type": "TextualBody", "value": body, "format": "text/plain"},
            "target": target,
            "creator": {"type": "Software", "name": creator},
        }

    def annotate_drive_file(self, file_meta: Dict[str, Any], note: str) -> Dict[str, Any]:
        target = file_meta.get("webViewLink") or f"https://drive.google.com/file/d/{file_meta['id']}"
        return self.create_annotation(target, note)

    def annotate_iiif_canvas(self, canvas_id: str, note: str, xywh: Optional[str] = None) -> Dict[str, Any]:
        target = canvas_id
        if xywh:
            target = {"source": canvas_id, "selector": {"type": "FragmentSelector", "value": f"xywh={xywh}"}}
        return self.create_annotation(target, note, motivation="highlighting")

    def export_collection(self, annotations: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "@context": "http://www.w3.org/ns/anno.jsonld",
            "type": "AnnotationCollection",
            "label": "Bibliotheca Vivens annotations",
            "total": len(annotations),
            "items": annotations,
        }
