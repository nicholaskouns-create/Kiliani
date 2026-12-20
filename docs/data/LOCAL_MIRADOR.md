# Local Mirador viewer

A minimal Mirador page is available in the workspace at `/workspace/artifacts/mirador/index.html`.

## Usage
Open the file in a browser while Cantaloupe is running on port 8182. It loads the Image Information document for `Vat.lat.8565-p375.jpg` from the local Cantaloupe instance.

## Wiring to the region explorer
The existing “Open in Mirador” button in the region explorer already constructs an IIIF Content State and opens a public Mirador instance. For local verification, replace the Content State target with the local Cantaloupe canvas URL:

```
http://localhost:8182/iiif/3/Vat.lat.8565-p375.jpg
```

The zone coordinates from `tei_regions_alignment_index.json` can be appended as a `#xywh=` fragment on that URL.

## Notes
The local study images are medium-resolution. Precise TEI zone overlays should continue to use the Vatican Image API endpoints in the public explorer.
