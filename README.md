# SIWES Pro Automation

A server-side n8n workflow export for student industrial training attendance, identity checks, OTP verification, and reference-letter requests.

## What is included

- An 82-node sanitized n8n workflow export with five webhook entrypoints.
- A generated architecture diagram based on the exported node graph.
- Static tests for the export structure and credential hygiene.
- A verification checklist with expected outcomes and clear execution status.

## Verification process

The attendance webhook validates the caller token, checks placement eligibility and duplicate submissions, evaluates location and identity checks, then routes to a response or Firestore write. Separate endpoints handle OTP generation and verification, vision checks, and reference-letter requests.

The workflow integrates with Google OAuth token verification, Google Maps geocoding, OpenAI vision and classification, Gmail, and Firebase Cloud Firestore. Credential references are intentionally removed from the public export. Configure and review credentials, project settings, and node versions in your own n8n instance before importing or running it.

![Generated architecture diagram of the SIWES Pro workflow](architecture/workflow-diagram.png)

This diagram is generated from the workflow structure. It is not a screenshot of a running n8n instance.

To regenerate it, install the diagram dependency with `python -m pip install -r architecture/requirements.txt`, then run `python architecture/render_diagram.py`.

## Sanitization

The source export contained credential references, a Firebase project identifier, runtime metadata, and an active flag. The published copy removes credential objects and deployment metadata, replaces the project identifier with `YOUR_FIREBASE_PROJECT_ID`, clears execution data, and sets the workflow inactive. Node identifiers needed by n8n connections are retained.

The export is a sanitized workflow snapshot, not a guarantee that every node can run without configuration. Imported nodes require credentials and a compatibility review. Do not activate it until endpoints, data handling, rate limits, retention, and provider terms have been reviewed.

## Local checks

Use Python 3 to run the static export checks:

```text
python -m unittest discover -s tests -v
```

These checks validate JSON integrity, unique node identities, connection targets, inactive state, and removal of credential references. They do not execute n8n or prove the external integrations work.

Expected integration cases are listed in [`tests/test-cases.json`](tests/test-cases.json). They are marked `not_run` because no live n8n instance or credentials were supplied.

## Screenshots

No n8n editor or product dashboard screenshots were supplied for this project. The architecture image is a generated workflow summary, not a product screenshot. Add verified captures under `screenshots/` when they are available.

## Data and security notes

- Student identity and attendance data are sensitive. Use synthetic data for demonstrations.
- The vision workflow sends image data to the configured vision provider. Review consent, retention, and provider settings before use.
- OTP delivery and verification depend on configured email and database credentials.
- This repository does not include credentials, a deployed n8n instance, or live test results.

## Repository layout

```text
siwes-pro-automation/
  architecture/
    render_diagram.py
    workflow-diagram.png
  screenshots/
    README.md
  tests/
    test-cases.json
    test_workflow_export.py
  workflows/
    verification.json
  .gitignore
  LICENSE
  README.md
```
