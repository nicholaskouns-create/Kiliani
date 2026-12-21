# Bibliotheca Kiliani · original release

The five files under `.openai/` and `dist/` are the complete tracked tree from Sites release 1, source commit `a239ffdd71e45d432e424b8544e69b176d028b40`. Serve `dist/` unchanged. The original reader fetches the current Kiliani public catalogue and has a bundled catalogue fallback. It requests institutional IIIF imagery on demand and uses the original OpenSeadragon CDN address for zoom. The current GitHub-native edition is at [Bibliotheca](../../bibliotheca.html).

The original integration fragment and three pilot research scripts are included separately for reference. The scripts assume the original pilot directory layout and local receipts. They are historical source, not the current scheduled acquisition job. Private receipts, credentials and restricted images are excluded.

To verify the snapshot, run `sha256sum -c SHA256SUMS` from this directory.
