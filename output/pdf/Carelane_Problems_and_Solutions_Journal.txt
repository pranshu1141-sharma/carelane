# Carelane - Complete Problems and Solutions Journal

Team: Pranshu Sharma, Shashwat, Mayank
Compiled: 17 November 2026

This is a retrospective consolidation of every distinct problem located in the available project journals, selected build/test logs, source files and this conversation through 17 November 2026. It cannot establish unlogged events. Dates identify the evidence period, not invented daily or weekly attendance. Machine logs may use UTC; narrative dates use the local project chronology. Earlier entries were originally reconstructed on 14 September. Preventive changes, observed failures, warnings, model limitations and unfinished scope are labelled separately. No individual team-member contribution is inferred; substantial implementation and verification were performed by the coding assistant. The team should record only contributions it can substantiate.

## Register
- PS-01: CUDA dependency download stalled - Resolved locally
- PS-02: Duplicate data could weaken evaluation - Mitigated; residual risk
- PS-03: Upstream test-client deprecation warnings - Open
- PS-04: Dashboard missing requests and connection reset - Cause unconfirmed
- PS-05: Repeated or competing bookings - Implemented and tested
- PS-06: Some test descriptions remain misclassified - Open research issue
- PS-07: PowerPoint import check lacked a runtime setting - Resolved for that export
- PS-08: Diagram connector layout warnings - Open visual review
- PS-09: LaTeX underfull line warnings - Review pending
- PS-10: Missing staff roles and hospital boundaries - Implemented and tested locally
- PS-11: New directory component collided with module naming - Resolved
- PS-12: Real provider directory was missing from the tested flow - Directory added; integration limited
- PS-13: More training did not improve accuracy - Experiment completed; improvement not achieved
- PS-14: Android native build failed in a deeply nested path - Resolved by environment workaround
- PS-15: Offline sign-out trapped staff in the workspace - Resolved and regression-tested
- PS-16: Windows launch checked only the website - Implemented; launch verified
- PS-17: Consumer appointment status could remain stale - Resolved and verified end to end
- PS-18: Unrelated text still received department rankings - Mitigated, not comprehensively solved
- PS-19: Whitespace input passed the new gate - Resolved and regression-tested
- PS-20: Phone cannot reach the laptop through localhost - Configuration provided; device test pending
- PS-21: Build labels and native version differed - Resolved
- PS-22: Dependency warnings remain in Android build - Open maintenance work
- PS-23: Older reports described superseded status - Current guidance added
- PS-24: Moving the project could break the lab demo - Resolved for this laptop
- PS-25: Local demo login details needed simplifying - Completed and verified locally
- PS-26: Unfinished validation and real-world integration - Open / explicitly excluded where stated

## PS-01 - CUDA dependency download stalled
Date: 6 Sep 2026
Type: Setup failure
Status: Resolved locally

Problem and cause: The normal pip download of the PyTorch CUDA wheel stalled before writing wheel bytes. An earlier package-resolution attempt was cancelled to install the CUDA build first; this was not a failed training run.

Solution or next action: Used a range-based downloader for the same official PyTorch 2.7.1 CUDA 12.6 wheel. Checked the published SHA-256 before installation; other dependencies were installed independently.

Verification and evidence: TRAINING_JOURNAL.txt; scripts/download_cuda_wheel.py; logs/gpu_job.log; reports/environment.json. Later GPU training completed.

Lesson learned: Separate download/setup failures from model-training failures and verify downloaded binaries.

## PS-02 - Duplicate data could weaken evaluation
Date: 6-7 Sep 2026
Type: Data-quality issue
Status: Mitigated; residual risk

Problem and cause: The audit found five exact duplicates and seven publisher-training rows similar to held-out test records. Shared or near-identical examples can overstate generalisation.

Solution or next action: Removed exact duplicates, grouped text using character TF-IDF similarity at 0.90, and excluded training rows linked to test groups. Retained 673 training, 168 validation and 212 test examples.

Verification and evidence: reports/data_audit.json; healthcare_ml/prepare.py; tests/. The audit records exclusions and split counts.

Lesson learned: Audit before training. Similarity filtering cannot prove the absence of all semantic leakage or source-data artifacts.

## PS-03 - Upstream test-client deprecation warnings
Date: 6 Sep-17 Nov 2026
Type: Maintenance warning
Status: Open

Problem and cause: Tests report warnings for the httpx/Starlette test-client path and the anyio BlockingPortal alias. These are dependency warnings, not assertion failures.

Solution or next action: Kept the warnings visible. No compatible dependency migration is recorded, so no fix is claimed. A future update should check compatible versions and rerun tests.

Verification and evidence: logs/cpu_tests.log; logs/gpu_job.log; logs/full-tests.log. Latest recorded suite: 24 passed, two warnings.

Lesson learned: A passing suite does not mean all warnings have been corrected.

## PS-04 - Dashboard missing requests and connection reset
Date: 7 Sep 2026
Type: Server observation
Status: Cause unconfirmed

Problem and cause: The dashboard server logged two HTTP 404 responses and a ConnectionResetError. The saved log does not establish the initiating user action or exact cause.

Solution or next action: No specific corrective change is documented. Later dashboard QA passed; this is evidence of later functionality, not proof of a repair to those particular requests.

Verification and evidence: logs/report_server_stderr.log; reports/report_qa/verification.json. QA records five sections and 48 checked download links.

Lesson learned: Do not invent a root cause from an isolated log entry. Reproduce it if it recurs.

## PS-05 - Repeated or competing bookings
Date: 9 Sep 2026
Type: Preventive reliability change
Status: Implemented and tested

Problem and cause: A retry could otherwise create a second appointment, and concurrent requests could compete for one provider/slot. The record documents a design risk, not a production incident.

Solution or next action: Added an idempotency request identifier, a unique constraint for active provider/slot pairs and transactional booking. Conflicting requests are rejected; cancellation releases an eligible slot.

Verification and evidence: healthcare_ml/patient_api.py; tests/test_patient_api.py; reports/app/browser-checks.json. Tests cover retries, conflicts and booking persistence.

Lesson learned: Enforce consistency in the database and server, not only by disabling a button.

## PS-06 - Some test descriptions remain misclassified
Date: 7 Sep-17 Nov 2026
Type: Model limitation
Status: Open research issue

Problem and cause: Saved held-out predictions contain seven specialty-baseline errors, nine DistilBERT errors and twelve condition-baseline errors. A software test passing does not eliminate prediction errors.

Solution or next action: Retained row-level predictions for review. Later tuning did not remove the measured error rate. Clinician review and independent external data remain proposed work, not completed correction.

Verification and evidence: reports/*_test_predictions.csv; reports/*_metrics.json; experiments/specialty-20261117-025202/. Specialty baseline test accuracy remains 96.70%.

Lesson learned: Report model errors separately from application crashes and avoid claims of clinical accuracy.

## PS-07 - PowerPoint import check lacked a runtime setting
Date: 14 Sep 2026
Type: Export validation failure
Status: Resolved for that export

Problem and cause: The initial finalisation exported a candidate deck but the first-party import check failed with RUNTIME_NODE_MODULES is required. This was a validation-environment failure.

Solution or next action: Reran finalisation with RUNTIME_NODE_MODULES pointing to the bundled Node dependencies.

Verification and evidence: ERRORS_AND_CORRECTIONS_JOURNAL.md; output/presentation/.build/validation.json. Structural import, package, slide-count and font checks then passed for the 14-slide deck.

Lesson learned: Separate successful file creation, structural validation and visual review.

## PS-08 - Diagram connector layout warnings
Date: 14 Sep 2026
Type: Presentation warning
Status: Open visual review

Problem and cause: The layout validator reported six connector_over_text warnings on slides 5, 7 and 8. Zero hard findings did not establish good visual readability.

Solution or next action: No connector repair is evidenced. The user stopped the presentation task before planned full-size visual review. Inspect affected slides, adjust any crossing connectors and revalidate before submission.

Verification and evidence: output/presentation/.build/validation.json; output/presentation/final/Carelane_Project_Presentation_2026.pptx.

Lesson learned: A structurally valid presentation can still have readability problems.

## PS-09 - LaTeX underfull line warnings
Date: 14 Sep 2026
Type: Report formatting warning
Status: Review pending

Problem and cause: The report compilation log contains Underfull hbox notices although a PDF was produced. No confirmed content loss or exact repaired paragraph is documented.

Solution or next action: Preserved the PDF and source. Review flagged lines visually before deciding whether spacing or wording needs adjustment; no correction is claimed from compilation success alone.

Verification and evidence: output/report/overleaf/main.log; output/report/Carelane_Project_Report.pdf.

Lesson learned: Treat typography warnings as review prompts rather than automatically calling them fatal errors.

## PS-10 - Missing staff roles and hospital boundaries
Date: 16-17 Nov 2026
Type: Scope gap and preventive security work
Status: Implemented and tested locally

Problem and cause: The earlier patient prototype did not provide the requested reception/admin workflows. Client-side role selection alone would not prevent cross-hospital access.

Solution or next action: Added salted scrypt staff passwords, expiring hashed sessions, server-side role/hospital checks, account controls and an audit trail for staff appointment actions.

Verification and evidence: healthcare_ml/staff.py; healthcare_ml/patient_api.py; tests/test_staff.py; tests/test_staff_api.py. Tests cover unauthorised and cross-hospital operations.

Lesson learned: Authentication identifies the user; authorisation decides which records and actions they may access. Production security is not established.

## PS-11 - New directory component collided with module naming
Date: 17 Nov 2026
Type: Frontend integration defect
Status: Resolved

Problem and cause: A new Directory import resolved to the existing directory.ts module on Windows rather than the intended component. An existing Directory.tsx file also needed preservation.

Solution or next action: Renamed the new component HospitalDirectoryScreen.tsx, updated the import and restored the pre-existing Directory.tsx content.

Verification and evidence: patient-app/Workspace.tsx; patient-app/src/HospitalDirectoryScreen.tsx; logs/typecheck-final.log; reports/app/workspace-checks.json. Type checking and directory checks passed.

Lesson learned: Avoid filenames that differ only subtly in case or extension, and inspect existing files before replacing them.

## PS-12 - Real provider directory was missing from the tested flow
Date: 17 Nov 2026
Type: Scope gap
Status: Directory added; integration limited

Problem and cause: Earlier documentation said the real-provider file was empty and the booking directory was fictional. Those historical notes no longer describe the whole current app.

Solution or next action: Added a separate searchable directory of 14 hospital/doctor listings across Delhi, Noida/NCR, Mumbai, Bengaluru and Patiala, with official source URLs, dates and evidence levels.

Verification and evidence: data/public_directory.json; patient-app/src/HospitalDirectoryScreen.tsx; reports/app/workspace-checks.json. Patiala filtering passed.

Lesson learned: Source attribution does not imply hospital partnership, medical-registration verification or live appointment availability.

## PS-13 - More training did not improve accuracy
Date: 17 Nov 2026
Type: Experimental result
Status: Experiment completed; improvement not achieved

Problem and cause: Repeated training was requested to improve efficiency and coverage. Reusing the same small dataset cannot automatically add medical knowledge.

Solution or next action: Compared eight Logistic Regression C settings and ran DistilBERT for 12 epochs in isolated experiment folders. Validation retained C=8 and transformer epoch 8; deployed artifacts were preserved.

Verification and evidence: experiments/specialty-20261117-025202/; experiments/distilbert-20261117-12epochs/reports/; TRAINING_JOURNAL.txt. Baseline validation macro-F1 0.96738; transformer test accuracy 0.95755. Neither improved the earlier result.

Lesson learned: Report negative results honestly. Broader performance needs reviewed new data and independent evaluation, not just more epochs.

## PS-14 - Android native build failed in a deeply nested path
Date: 17 Nov 2026
Type: Build failure
Status: Resolved by environment workaround

Problem and cause: CMake/Prefab could not launch prefab_command.bat from the long OneDrive/pnpm path. The log records CreateProcess error=2. The recorded working diagnosis was path/tooling depth; the log alone does not isolate the exact Windows limitation.

Solution or next action: Copied build inputs into C:/Users/HP/cl-build-20261117 and installed a flatter npm dependency tree. Kept the original project intact and rebuilt with Gradle.

Verification and evidence: logs/android-build.log records failure; logs/android-short-build.log and logs/android-release-build.log record successful builds. Latest ARM64 APK signature verifies.

Lesson learned: Keep native build paths short and preserve the original failing log. A successful workaround is stronger evidence than a guessed error explanation.

## PS-15 - Offline sign-out trapped staff in the workspace
Date: 17 Nov 2026
Type: Application defect
Status: Resolved and regression-tested

Problem and cause: Staff sign-out originally cleared local state only after the server revocation request succeeded. Losing the connection could leave the workspace displayed.

Solution or next action: Moved local token/profile/visit cleanup into finally. Online sign-out still requests server token revocation; offline cleanup cannot guarantee immediate remote revocation.

Verification and evidence: patient-app/Workspace.tsx; patient-app/scripts/check-workspaces.cjs; logs/workspace-final-check.log. The browser aborts the logout request and verifies return to the chooser.

Lesson learned: Local recovery should not depend entirely on a network response.

## PS-16 - Windows launch checked only the website
Date: 17 Nov 2026
Type: Startup reliability defect
Status: Implemented; launch verified

Problem and cause: An available web server did not prove that the API and model service were running. The desktop client could open without a functioning backend.

Solution or next action: Changed desktop startup to check both the website and the Carelane API health response, and run the local launcher when services are unavailable.

Verification and evidence: desktop/main.cjs; scripts/start_patient_app.ps1; reports/app/desktop-check.json. Packaged launch passed; the health-check change was also source-reviewed.

Lesson learned: Check dependencies, not just the visible page. A dedicated forced-backend-outage browser test is not recorded.

## PS-17 - Consumer appointment status could remain stale
Date: 17 Nov 2026
Type: Cross-interface state defect
Status: Resolved and verified end to end

Problem and cause: Reception could change a visit while the consumer continued to see old appointment state.

Solution or next action: Added immediate fetching and five-second appointment polling on visits/queue screens, with cleanup when leaving the screen.

Verification and evidence: patient-app/App.tsx; patient-app/scripts/check-shared-visit.cjs; reports/app/shared-visit-check.json. Separate browser sessions verified check-in, calling and completion appearing to the consumer without reload.

Lesson learned: Test the same record across multiple users, not only one screen in isolation.

## PS-18 - Unrelated text still received department rankings
Date: 17 Nov 2026
Type: Model-input handling defect
Status: Mitigated, not comprehensively solved

Problem and cause: A classifier with fixed labels can assign a department to text outside its intended domain, including non-symptom inputs.

Solution or next action: Added a conservative symptom-keyword gate and an explanatory unsupported-input response with no specialty rankings. Added informational abdominal context and a source link separately from model predictions.

Verification and evidence: healthcare_ml/guidance_context.py; healthcare_ml/patient_api.py; tests/test_guidance_context.py. Focused guidance tests passed.

Lesson learned: A keyword gate can miss valid descriptions and accept misleading ones. It is not validated out-of-distribution or emergency detection.

## PS-19 - Whitespace input passed the new gate
Date: 17 Nov 2026
Type: Regression introduced by a correction
Status: Resolved and regression-tested

Problem and cause: After the unsupported-input gate was added, a request containing ten spaces returned HTTP 200 instead of the expected validation error. The existing API regression test exposed it.

Solution or next action: Added stripped-length validation before the keyword gate, returning HTTP 422 when the meaningful input is too short.

Verification and evidence: healthcare_ml/patient_api.py; tests/test_patient_api.py::test_real_model_guidance_and_invalid_input; logs/full-tests.log. Latest result: 24 passed, two warnings.

Lesson learned: Test malformed inputs through the entire request path when adding an early return.

## PS-20 - Phone cannot reach the laptop through localhost
Date: 17 Nov 2026
Type: Deployment configuration constraint
Status: Configuration provided; device test pending

Problem and cause: On Android, localhost refers to the phone itself. Reusing a laptop-local backend URL would not reach the computer. This is a configuration constraint; no physical-phone failure was observed.

Solution or next action: Added persistent backend connection settings and START_PHONE_SERVICE.bat for trusted-LAN port 8002. Documented the laptop Wi-Fi address, firewall considerations and the need for a running backend.

Verification and evidence: patient-app/Workspace.tsx; patient-app/src/api.ts; START_PHONE_SERVICE.bat; DELIVERY_README.md. APK builds; physical connectivity remains untested.

Lesson learned: Distinguish compiled native output from tested device networking.

## PS-21 - Build labels and native version differed
Date: 17 Nov 2026
Type: Release metadata inconsistency
Status: Resolved

Problem and cause: The packaged release was labelled 0.2.0 while the Android native configuration still reported 0.1.0 during final packaging.

Solution or next action: Aligned Expo/native version to 0.2.0 and Android versionCode to 2, rebuilt the APK, then checked its manifest and signature.

Verification and evidence: patient-app/app.json; generated android/app/build.gradle; logs/android-release-build.log; logs/android-signature-check.log. Final manifest reported org.carelane.patient, version 0.2.0, code 2, ARM64.

Lesson learned: Verify metadata inside the artifact rather than relying on the output filename.

## PS-22 - Dependency warnings remain in Android build
Date: 17 Nov 2026
Type: Maintenance warning
Status: Open maintenance work

Problem and cause: The Android build reports deprecated Kotlin/Expo APIs and Gradle compatibility warnings even though the build completes.

Solution or next action: Retained the warnings in build logs. No dependency upgrade removing them is documented; investigate supported upgrades separately and recheck native builds.

Verification and evidence: logs/android-short-build.log; logs/android-release-build.log. Gradle reports BUILD SUCCESSFUL alongside warnings.

Lesson learned: Do not rewrite upstream package code merely to hide warnings or claim a warning-free build.

## PS-23 - Older reports described superseded status
Date: 17 Nov 2026
Type: Documentation consistency issue
Status: Current guidance added

Problem and cause: Historical records said no APK or sourced directory existed, and early tools lists described a planned stack that differs from the implemented FastAPI/Expo system.

Solution or next action: Preserved historical records with dated updates, wrote a current technical guide and lab explanation, and labelled historical documents in the Desktop handoff. This consolidated journal states current status without rewriting old events.

Verification and evidence: DELIVERY_README.md; docs/TECHNICAL_PRESENTATION_GUIDE.md; PROJECT_JOURNAL.md; Desktop 01_Lab_Guide and 06_Journals_and_History/READ_FIRST.txt.

Lesson learned: Use dated status and explicit supersession. Do not treat an old plan as evidence of implementation.

## PS-24 - Moving the project could break the lab demo
Date: 17 Nov 2026
Type: Preventive delivery change
Status: Resolved for this laptop

Problem and cause: The Windows client depends on the existing Python environment, model files and website. Moving only the executable or source would not create a standalone installation.

Solution or next action: Copied a 259-file presentation snapshot to the Desktop instead of moving the live project. Added launchers pointing to the working installation and a content/hash manifest; excluded live credentials, databases and signing keys.

Verification and evidence: scripts/prepare_lab_folder.py; Desktop START_HERE.txt and CONTENTS_MANIFEST.json. Copied executable/APK hashes matched; the original website startup was checked.

Lesson learned: A presentation copy is not a portable runtime. Another computer needs dependency setup and new demo accounts.

## PS-25 - Local demo login details needed simplifying
Date: 17 Nov 2026
Type: User-requested configuration change
Status: Completed and verified locally

Problem and cause: The user requested simpler reception credentials and an administrator login ID change for the local demonstration. This was not an authentication bug.

Solution or next action: Updated only the requested local account records using fresh salted password hashes, synchronised the private login file, and revoked prior sessions. General account-creation password rules were not relaxed. Credential values are deliberately absent from this journal.

Verification and evidence: healthcare_ml/staff.py hashing/session implementation; live /api/staff/login checks performed in this chat. Reception and administrator authentication both succeeded; verification tokens were revoked.

Lesson learned: Keep private account changes out of shareable reports and sign in again after session revocation.

## PS-26 - Unfinished validation and real-world integration
Date: Current as of 17 Nov 2026
Type: Outstanding scope, not a corrected bug
Status: Open / explicitly excluded where stated

Problem and cause: No physical Android installation test, public cloud deployment, real hospital booking integration or clinical validation is established. Queue data are simulated; specialty labels are unreviewed proxies. Windows is a client dependent on project services.

Solution or next action: Documented these boundaries rather than marking them fixed. Next work is actual device testing, hosted HTTPS infrastructure, authorised hospital integration and independent reviewed data/evaluation. iOS was removed by the user, not completed.

Verification and evidence: DELIVERY_README.md; docs/TECHNICAL_PRESENTATION_GUIDE.md; reports/queue_catboost_metrics.json; config/specialty_mapping.json; release build/test evidence.

Lesson learned: Do not equate local software tests with clinical safety, hospital partnership or a production release.

## Evidence and maintenance notes
Evidence paths are relative to the original healthcare-ai folder. The Desktop snapshot contains many, but not all, historical raw logs. This document summarises recorded verification; it does not claim every check was rerun while writing the journal. Logs may be overwritten by later runs, so where the original failure output is missing the record relies on dated journals or conversation evidence. No new clinical or device testing was performed to write this document.

Future entry template: ID; observed date; category; reproduction steps; expected/actual behaviour; confirmed or suspected cause; exact correction; verification result and evidence; residual limitation; actual contributor; follow-up date.

Historical companion: ERRORS_AND_CORRECTIONS_JOURNAL.md. General timeline: PROJECT_JOURNAL.md. Training events: TRAINING_JOURNAL.txt. This journal is an updated consolidated view and preserves those originals.
