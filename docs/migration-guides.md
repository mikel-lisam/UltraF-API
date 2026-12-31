# Migration guides

When upgrading, review the changelog and update configuration profiles before changing application code.

1. Back up Studio storage and database data.
2. Update dependency versions in a isolated environment.
3. Run Python, native, Go, and Studio tests.
4. Verify health probes and deployment manifests.
5. Roll back through your deployment platform if health checks fail.
