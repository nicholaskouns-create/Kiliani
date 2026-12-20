# Local Cantaloupe IIIF Image Server

A local Cantaloupe 5.0.7 instance is configured against the study images extracted from Google Drive.

## Configuration
- Binary: `/tmp/cantaloupe-5.0.7/cantaloupe-5.0.7.jar`
- Config: `/tmp/cantaloupe-5.0.7/cantaloupe.properties`
- Source path: `/workspace/artifacts/vatlat8565-study/images/`
- Port: 8182
- Endpoints: IIIF Image API 2 and 3

## Example requests
- Info: `http://localhost:8182/iiif/3/Vat.lat.8565-p375.jpg/info.json`
- Full: `http://localhost:8182/iiif/3/Vat.lat.8565-p375.jpg/full/max/0/default.jpg`
- Region (matches V375a1 coordinates): `http://localhost:8182/iiif/3/Vat.lat.8565-p375.jpg/534,424,795,101/max/0/default.jpg`

## Wiring to the zone index
The coordinates stored in `tei_regions_alignment_index.json` can be used directly as the region parameter against this local server. The public region explorer continues to use the Vatican Image API endpoints. Switching a request from the Vatican base URL to the local Cantaloupe base URL requires only a prefix change; the `xywh` fragment remains identical.

## Notes
The study images are medium-resolution derivatives. Zone coordinates from the TEI (which were taken from the full-resolution Vatican service) will not align pixel-perfectly on these local images. Use the local server for offline verification of request construction, not for precise overlay of the original TEI zones.
