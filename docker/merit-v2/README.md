# MERIT v2 Docker release — 2026-11-12

Build from the repository root:

```sh
docker build -f docker/merit-v2/Dockerfile -t merit-ml:v2-live-20261204-r23 .
```

The Dockerfile copies only this runtime and its pinned dependencies. `Dockerfile.dockerignore` excludes downloads, generated outputs and the old application. `relocate_bundle.py` verifies and rewrites captured absolute source paths inside the image.

For a later authorized update on the development machine:

```sh
python3 scripts/sync_merit_v2_runtime.py --source /path/to/ML-ready/online-tool
python3 docker/merit-v2/runtime/relocate_bundle.py
```

This explicitly whitelists source files, control rules, the fixed R1 and versioned global references and context checksum index. It never copies `runs`, cohort outputs, reviewed per-study design labels, Pan-ReDU snapshots or credentials. Per-study contextual references are retrieved on demand and verified against the same file index used by 8791/browser; they are identified as reference evidence, never freshly computed matrix metrics. Review the diff, rerun `scripts/test_merit_v2.py` with fresh-input fixtures, build the image and test it before committing. If a native bridge hook no longer matches the source, synchronization fails for manual review. Update the release date/version, workflow tag and validation report together for a new published release.

```sh
python3 scripts/package_merit_v2.py
```

The source archive goes to `release-artifacts/`, excluded from Git. It includes only the v2 Docker runtime, requirements, Dockerfile, Compose file, README, workflow, scripts, license and release documentation. It is small relative to a Docker image, but requires an internet-connected Docker build. For offline installation of the software, distribute `docker save merit-ml:v2-live-20261204-r23 | gzip > merit-v2-image.tar.gz`; Workbench retrieval still needs the internet. Do not distribute local downloaded study data as part of this source bundle.

The GitHub workflow builds AMD64 and ARM64 images and publishes the distinct `v2-live-20261204-r23` tag to GHCR. It never commits generated files. Package visibility may initially be private: an organisation maintainer may need to set the GHCR package to Public. See the root README for launch commands and resource controls.

## Source terms and assessment exports

MERIT-ML is independent research software; it is not affiliated with or endorsed by Metabolomics Workbench or the NIH NMDR. Source data are fetched from Workbench for local assessment. The report displays the available study licence declaration and links to the original record.

Downloads contain MERIT-derived scores, counts and numerical settings, with study ID/title and separate licence/attribution notices. Source measurements, original response bodies, deposited labels/identifiers and copied metadata are excluded. Assessment ZIPs contain `assessment.json` and `LICENSE_AND_CITATION.txt`. Source-labelled sessions and bulk matrix archives are unavailable. Get original data and publication details from Workbench. The application must still receive source inputs to calculate results; local processing files and browser inspection are distinct from offered assessment downloads.

The MIT software licence does not relicense third-party data or reference databases. Follow the source study terms and cite its authors/publication, accession, Metabolomics Workbench and NIH Common Fund NMDR. See [Workbench terms](https://www.metabolomicsworkbench.org/about/termsofuse.php), [data-sharing policy](https://www.metabolomicsworkbench.org/data/datasharing.php), [citation guidance](https://www.metabolomicsworkbench.org/about/howtocite.php) and [manual licence chapter](https://merit-ml.in/live/manual/#24-licences-attribution-and-independence). This policy does not provide a legal assurance or control users’ independent actions.

Bulk assessment and reference updates pause between studies. Repository-scale updates can take hours or days; run one at a time and stop if the repository reports rate limiting or service errors.
