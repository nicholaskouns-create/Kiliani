"""Basic tests for Bibliotheca Vivens adapters."""

import json
from pathlib import Path

import pytest

from bibliotheca_vivens.annotations import AnnotationAdapter
from bibliotheca_vivens.iiif import IIIFResolver


def test_annotation_creation():
    adapter = AnnotationAdapter({})
    ann = adapter.create_annotation("https://example.com/target", "test note")
    assert ann["type"] == "Annotation"
    assert ann["motivation"] == "commenting"
    assert "urn:uuid:" in ann["id"]


def test_iiif_image_url():
    resolver = IIIFResolver({})
    url = resolver.build_image_url("https://example.org/iiif/image", size="900,")
    assert url.endswith("/full/900,/0/default.jpg")


def test_config_example_valid():
    config_path = Path(__file__).parent.parent / "config.example.json"
    with open(config_path) as f:
        config = json.load(f)
    assert "drive" in config
    assert "github" in config
