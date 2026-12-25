# ScoutSuite — DEFERRED

Version targeted: 5.14.0 (tag 5.14.0, verified on GitHub).

## Blocker
ScoutSuite bundles every cloud provider SDK as a hard dependency, many pinned
to exact versions (`==`) that do not exist in Fedora 45:

- Azure: `azure-mgmt-resource==15.0.0`, `azure-mgmt-storage==17.0.0`,
  `azure-mgmt-network==17.1.0`, `azure-mgmt-compute==18.2.0`, ~12 more, plus
  `azure-identity==1.5.0`, `msgraph-core==0.2.2`.
- GCP: `google-cloud-monitoring==1.1.0`, `google-cloud-kms==1.3.0`,
  `google-cloud-*` (10+), `oauth2client`, `httplib2shim`.
- Alibaba: `aliyun-python-sdk-*` (10 packages).
- Oracle: `oci`; DigitalOcean: `pydo`; plus `sqlitedict`, `cherrypy-cors`,
  `asyncio-throttle==0.1.1`, `coloredlogs<=10.0`.

None of the cloud SDKs are in Fedora, and the exact pins would not match even
if they were. `%pyproject_buildrequires` cannot resolve the set.

## Alternative
ScoutSuite is designed to run in a virtualenv (`pip install scoutsuite`) which
pulls its exact pinned SDK matrix from PyPI. Ship it via pipx/venv or a
container in the crosscut extras layer. A native RPM is impractical without
packaging the full multi-cloud SDK matrix for Fedora.
