# CineVault

A Cloudflare Pages-ready movie discovery catalogue. The frontend is static; scheduled GitHub Actions can refresh metadata from configured, permitted public feeds and APIs.

## Stack
- Static frontend: HTML, CSS, JavaScript
- Catalogue: `data/movies.json`
- Metadata importer: Python
- Automation: GitHub Actions
- Hosting: Cloudflare Pages

## Local preview
Run `python -m http.server 8000` from the repository root and open http://localhost:8000.

## Configure Cloudflare Pages
1. Create a Cloudflare Pages project and connect this GitHub repository.
2. Framework preset: None.
3. Build command: leave blank.
4. Build output directory: `/` (repository root).

## Metadata importer
The importer supports configured RSS/Atom feeds and optional TMDB API metadata enrichment. Add feed URLs to `sources.json`. It only imports descriptive metadata and poster URLs; it does not extract protected streams or bypass provider restrictions.

## Playback
Add only video URLs you own or are authorized to distribute, or official provider embed URLs. External playback is opened/embedded only when the source permits it.

## License
Use this project with content and metadata sources whose terms permit your intended use.