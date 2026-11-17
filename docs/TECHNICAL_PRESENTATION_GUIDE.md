# Carelane: implementation and presentation guide

Team: Pranshu Sharma, Shashwat, Mayank.

## What the project does
Carelane combines a patient care-navigation prototype with appointment and queue workflows. Consumers can enter symptoms, explore experimental specialty suggestions and book fictional providers. Reception staff can see their hospital's appointments, check patients in, call them and complete visits. Administrators see aggregate activity and can create, enable and disable staff accounts. Reception and administrators can close or reopen their permitted appointment slots. Public hospital listings are separate from the fictional booking system.

## How a request travels
The Expo interface calls the FastAPI service over HTTP. The server validates the submitted data and session, checks permissions, and reads or changes SQLite records. Responses update the interface. The UI never receives a staff password hash. Staff tokens are currently kept in memory and expire after eight hours; signing out revokes the token server-side.

For symptoms, the server calls the saved scikit-learn classifier. Word and character TF-IDF convert text into numerical features. Logistic Regression ranks specialty labels. The model does not generate a diagnosis or medical explanation. Specialty labels are author-defined proxies over a small research dataset.

## Technology decisions
| Choice | Why used | Alternative and tradeoff |
|---|---|---|
| Expo / React Native / TypeScript | Reuse interface code for browser, Android and iOS; check types before bundling | Separate Swift, Kotlin and web applications allow deeper platform customization but require multiple implementations |
| FastAPI / Python | Direct integration with trained Python models, typed request validation and automatic API documentation | A JavaScript-only server simplifies one-language development but requires model conversion or a separate inference service |
| SQLite | Local setup without a database server; transactions and unique constraints protect bookings | PostgreSQL is preferable for a hosted service with multiple backend replicas; that migration is not yet implemented |
| TF-IDF + Logistic Regression | Fast inference and a reproducible baseline suited to limited text data | DistilBERT can represent context more richly but uses more memory and needs careful evaluation; larger is not automatically better |
| DistilBERT | Existing fine-tuning experiment on local CUDA GPU | Full BERT or a generative LLM costs more memory/compute; neither automatically supplies validated clinical knowledge |
| CatBoost | Existing queue-duration regression experiment on structured features | Arithmetic estimates are easier to inspect; both currently depend on simulation rather than real hospital timing data |
| Salted scrypt passwords | Passwords are not stored in plaintext; each account gets a random salt | Plain hashes are too fast for password storage; managed authentication would add deployment/provider dependencies |

## Training and evidence
The prepared data contains 673 training, 168 validation and 212 test examples across 22 conditions and nine departments. Exact duplicates and near-test duplicates were filtered by the existing preparation pipeline. Label provenance remains unreviewed, and source text is LLM-rewritten; internal metrics cannot establish clinical validity.

The November 17 experiment tried Logistic Regression C values 0.25, 0.5, 1, 2, 4, 8, 16 and 32. C=8 was selected using validation macro-F1, with 0.9673816168796527. C=16 and C=32 tied it. The existing deployed setting was already C=8: this experiment did not demonstrate an improvement and did not expand clinical coverage. Its output is in `experiments/specialty-20261117-025202/`. The deployment artifact was preserved.

Accuracy is the proportion of correct predictions. Macro-F1 gives each class equal weight, helping expose performance on smaller departments. Repeating training on the same data does not create new medical knowledge; new datasets need licensing, label-quality checks and independent evaluation.

## Activity flow
1. Choose consumer, reception or administrator workspace.
2. A consumer can browse public hospitals or use the fictional appointment flow. Staff must authenticate.
3. Appointment creation checks the slot and writes inside a transaction. A unique index prevents two active bookings for the same provider and slot.
4. Reception can move a visit from booked to checked-in, then ready, then completed. The server rejects invalid transitions and visits belonging to other hospitals.
5. Every successful staff appointment action records the actor, appointment, action and time in the same transaction as the status update.
6. Consumers view their own appointment and queue state. Existing queue estimates are simulated.

## File map
| Location relative to healthcare-ai | Purpose |
|---|---|
| `patient-app/Workspace.tsx` | Workspace chooser, staff login and dashboards |
| `patient-app/App.tsx` | Existing consumer experience |
| `patient-app/src/HospitalDirectoryScreen.tsx` | Public hospital search and official source links |
| `patient-app/src/api.ts` | Consumer service client and data types |
| `healthcare_ml/patient_api.py` | Booking, inference and staff API routes |
| `healthcare_ml/staff.py` | Staff credentials, expiring sessions and permissions |
| `data/app_demo.sqlite3` | Local consumer sessions, appointments and staff action audit |
| `data/staff.sqlite3` | Staff identities and hashed session tokens |
| `data/public_directory.json` | Public listings, check dates and source evidence level |
| `models/` | Existing local trained artifacts; excluded from Git |
| `reports/` and `experiments/` | Metrics, predictions and experimental outputs |
| `scripts/create_staff_account.py` | Interactive local staff provisioning |
| `scripts/experiment_specialty.py` | Non-destructive additional model experiment |
| `tests/test_staff.py`, `tests/test_staff_api.py` | Credential and hospital-boundary checks |
| `tests/test_patient_api.py` | Existing booking and queue tests |

## Honest presentation answers
“Did you train an AI?” Yes: the project has trained classifiers and a simulated queue regressor. The November experiment is logged separately and did not improve the deployed classifier.

“Did PowerShell train it?” PowerShell launched Python. Python libraries performed preprocessing, optimization and evaluation; the saved model files contain the learned parameters.

“Are these real hospital appointments?” No. Public hospital entries link to official sources. Bookings in the prototype use fictional providers and have no hospital integration.

“Is every symptom covered?” No. The research dataset is narrow. The prototype is not a clinically validated diagnostic or triage system.

“Are the applications packaged?” A Windows portable executable and an ARM64 Android APK were produced. The packaged Windows client passed a launch test. The APK signature verifies, but no physical Android device was connected. iOS was removed from scope.

## Build and verification status
The Windows portable executable is output/desktop/Carelane 0.2.0.exe. Its launch test passed; it uses the local backend and website. Consumer booking and queue tests, staff sign-in tests and directory filtering checks passed.

A new 12-epoch DistilBERT run selected epoch 8 and matched the previous test accuracy (95.75%) and macro-F1 (95.96%). Extra epochs did not improve these metrics. Artifacts: experiments/distilbert-20261117-12epochs/.

iOS was removed from scope by the user. Android compiled successfully from C:/Users/HP/cl-build-20261117 after correcting a Windows path-length failure. The APK is output/android/Carelane-0.2.0-arm64.apk. Connection settings persist the backend address on the device. START_PHONE_SERVICE.bat starts a backend accessible on a trusted local network at port 8002.

## Verified scope and remaining limits
The local release includes staff account management, hospital-scoped reception actions, doctor slot blocking/reopening, a public directory with 14 sourced hospital/doctor listings, a Windows client, an Android APK and this report. The backend suite passed 24 tests. Browser checks passed for consumer booking and queue flows, staff sign-in and directory filtering.

It is a project demonstration, not a live hospital service. Physical Android validation, public cloud deployment, clinical validation and real provider booking integrations are not established. More training did not improve the saved benchmark; new reviewed data is still needed for broader coverage. Public directory entries use either official-page review or official-search excerpts as explicitly recorded; no medical-registration audit was performed.


## Reproduce and demonstrate this release
From the healthcare-ai folder, START_APP.bat starts the local website and API. START_PHONE_SERVICE.bat exposes the same backend on the trusted local network for Android. Use DELIVERY_README.md for staff account and device setup. Backend tests run with .venv/Scripts/python.exe -m pytest tests -q. In patient-app, npm run typecheck checks the UI, npm run build:web exports it, and node scripts/check-shared-visit.cjs verifies the consumer-to-reception lifecycle in separate browser sessions.

Electron wraps the shared website for Windows because this avoids maintaining another interface. A native Windows framework could provide deeper operating-system integration but requires a separate UI. The current portable client deliberately relies on the project backend and web server; it is not a standalone backend installation. The Android app is generated by Expo and built with Gradle, Java 21 and Android SDK 36. The ARM64 version targets Android 7 or later. The generated local release uses a development signing key, not a Play Store publishing identity.

The final shared-visit browser check passed: consumer booking, reception check-in, consumer status update without reload, reception call and consumer turn display, and reception completion reflected in the consumer view. Evidence: reports/app/shared-visit-check.json. Project and corrections journals are maintained separately in PROJECT_JOURNAL.md and ERRORS_AND_CORRECTIONS_JOURNAL.md.
