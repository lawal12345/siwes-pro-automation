# SIWES Pro Automation

A sanitized export of the server-side n8n workflow behind SIWES-PRO, a React Native and Expo application for managing student industrial placements and verified attendance. This 82-node snapshot defines five HTTPS webhook entrypoints for attendance check-ins, selfie-based identity verification, OTP delivery and verification, and reference-letter requests.

The workflow is the automation boundary between the mobile client and Firebase Cloud Firestore. It validates student tokens, checks placement and attendance conditions, applies identity and rate-limit gates, and controls the trusted attendance-record write path. The student app and the separate SIWES admin console are not part of this repository. This is a sanitized workflow snapshot, not an active service deployment.

## What is included

- An 82-node sanitized n8n workflow export with five webhook entrypoints.
- A text architecture diagram based on the exported node graph.
- Static tests for the export structure and credential hygiene.
- A verification checklist with expected outcomes and clear execution status.

## Workflow behavior

- **Attendance check-in:** Validates the student's Firebase ID token, checks for a same-day duplicate, retrieves placement details, and verifies site eligibility. The attendance write is gated by location and identity results.
- **Identity verification:** Retrieves the student's reference photo for an AI-assisted selfie comparison. A successful vision check creates a short-lived pass that the attendance path fetches, validates, and consumes before writing the record.
- **Email OTP:** Separate send and verify endpoints generate and store a code, apply rate and attempt limits, deliver it through Gmail, and mark a successfully verified code as used.
- **Reference letters:** Validates the request, sanitizes submitted fields, applies request limits, records a notification, and returns a result through its own webhook path.

The workflow integrates with Google OAuth token verification, Google Maps geocoding, OpenAI vision and classification, Gmail, and Firebase Cloud Firestore. Credential references are intentionally removed from the public export. Configure provider credentials through n8n's private credential store, then review project settings and node versions before importing or running the workflow.

```text
┌──────────────────────┐       HTTPS        ┌──────────────────────────┐
│ SIWES Pro mobile app │ ─────────────────▶ │ n8n workflow, 82 nodes   │
│ React Native / Expo  │                    │ five webhook entrypoints │
└──────────────────────┘                    └────────────┬─────────────┘
                                                         │
                                                         ▼
                                      ┌────────────────────────────────┐
                                      │ Server-side verification       │
                                      │ token, placement, duplicates,  │
                                      │ geofence, vision, OTP limits   │
                                      └───────────────┬────────────────┘
                                                      │
                        ┌─────────────────────────────┼──────────────────────────┐
                        │                             │                          │
                        ▼                             ▼                          ▼
              ┌──────────────────┐       ┌──────────────────────┐    ┌──────────────────┐
              │ Firebase         │       │ Google identity and  │    │ OpenAI vision    │
              │ Cloud Firestore  │       │ Maps geocoding       │    │ and classification│
              └──────────────────┘       └──────────────────────┘    └──────────────────┘
```

The workflow also uses Gmail for OTP and notification delivery. The services shown are integrations used by separate workflow paths, not a sequential chain. The same diagram is available as [`architecture/workflow-architecture.txt`](architecture/workflow-architecture.txt). It describes the integration boundaries represented by the workflow export. It is not a screenshot or a claim that the external services are currently deployed.

## Sanitization

The source export contained credential references, a Firebase project identifier, runtime metadata, and an active flag. The published copy removes credential objects and deployment metadata, replaces the project identifier with `YOUR_FIREBASE_PROJECT_ID`, clears execution data, and sets the workflow inactive. Node identifiers needed by n8n connections are retained. No provider keys, OAuth tokens, passwords, or private-key material are included in these public repositories. Supply credentials privately in n8n rather than adding them to the export.

The export is a sanitized workflow snapshot, not a guarantee that every node can run without configuration. Imported nodes require credentials and a compatibility review. Do not activate it until endpoints, data handling, rate limits, retention, and provider terms have been reviewed.

## Local checks

Use Python 3 to run the static export checks:

```text
python -m unittest discover -s tests -v
```

These checks validate JSON integrity, unique node identities, connection targets, inactive state, and removal of credential references. They do not execute n8n or prove the external integrations work.

Expected integration cases are listed in [`tests/test-cases.json`](tests/test-cases.json). They are marked `not_run` because no live n8n instance or credentials were supplied.

## Screenshots

No n8n editor or SIWES Pro dashboard screenshots were included with the supplied files, so this repository does not present mock images as product evidence. The architecture is shown above as text and is not a screenshot.

When real captures are available, add:

- An n8n editor view with the complete workflow canvas visible. Hide credential panels, project identifiers, webhook URLs, and execution payloads.
- A dashboard view populated only with synthetic student and attendance data.
- Separate test run captures for a denied request and an accepted request, with personal identifiers removed.

The current integration scenarios remain `not_run`. Static export tests do not count as live workflow screenshots or service integration results.

## Data and security notes

- Student identity and attendance data are sensitive. Use synthetic data for demonstrations.
- The vision workflow sends image data to the configured vision provider. Review consent, retention, and provider settings before use.
- OTP delivery and verification depend on configured email and database credentials.
- This repository does not include credentials, a deployed n8n instance, or live test results.

## Repository layout

```text
siwes-pro-automation/
  architecture/
    workflow-architecture.txt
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
