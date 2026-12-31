# Publish checklist

- [ ] Update `CHANGELOG.md` and the package version.
- [ ] Run Python, Rust, Go, C, and Studio tests.
- [ ] Build wheels and source distribution.
- [ ] Run `verify_distribution.py` and `verify_wheels.py`.
- [ ] Review dependency and license audits.
- [ ] Verify deployment manifests and documentation links.
- [ ] Publish to PyPI using a scoped API token (`PYPI_API_TOKEN` secret).
- [ ] Push a `v*` tag — the `release.yml` workflow builds wheels, verifies them,
      publishes to PyPI, and attaches all artifacts to a GitHub Release automatically.
