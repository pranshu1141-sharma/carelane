# Patient app development journal

## 9 September 2026 — first implementation

Created the Carelane patient prototype in `patient-app`, using Expo SDK 57, React Native, TypeScript, Lucide icons and AsyncStorage. Added the independent `healthcare_ml.patient_api` FastAPI service and local SQLite persistence. Existing model training scripts and research dashboard are preserved.

Implemented symptom input and local model guidance, fictional doctor search, time-slot booking, appointment persistence/cancellation, queue check-in and simulated desk controls. Native back handling and safe-area layout are included. The model used for specialty suggestions is the saved TF-IDF + Logistic Regression pipeline; this work did not retrain it. CatBoost is used only for the three departments supported by its simulated queue training data.

Appointment creation uses an idempotency key and a SQLite unique index inside a transaction, so a duplicate submission cannot reserve a second appointment and concurrent requests cannot reserve the same doctor/time slot. All appointment reads and actions require ownership of the anonymous demo session. Cancellation and check-in transitions also run inside transactions.

Validation artifacts are stored in `reports/app/`. Backend tests cover ownership, missing credentials, idempotency, competing reservations, cancellation releasing a slot, queue progression, invalid inputs and actual saved-model inference. Browser checks cover the patient journey, reload persistence, search, mobile layout and service-unavailable feedback. Web and Android JavaScript bundle exports are build checks, not proof of a phone installation.

Known limits: fictional directory and appointments; no production authentication or hospital integrations; simulated waiting times; no physical-device test or signed APK yet. Screenshots should be described as prototype software screens in documentation. Do not present demo bookings, software checks or simulated waiting times as clinical research results.

## 2026-11-16: Shared application expansion
User approved autonomous implementation across website, desktop, Android and iOS. Added salted scrypt staff passwords, expiring/revocable staff sessions, role and hospital permission checks. Connected staff login/logout/profile, filtered appointment listing and admin overview API routes. Verification: staff unit tests, staff API tests and existing patient API tests: 7 passed (25.71 seconds). Staff screens, account provisioning, rate limiting, operational actions and broader tenant tests remain pending. No new model training or native packaging claimed.


### Shared workspace UI
Added Workspace.tsx as Expo entry point, preserving consumer App.tsx. Role selection, staff login/logout, hospital appointment filtering, search, refresh and admin summary cards implemented. Staff tokens remain in memory. TypeScript check and production web export passed. Browser interaction verification and operational controls remain pending.


### Reception operations
Implemented hospital-scoped check-in, call and complete controls. Server validates status transitions and writes an audit event atomically with each change. Added cross-hospital mutation denial, consumer rejection, invalid-transition and audit-record tests. Added interactive staff provisioning utility; no default public credentials. Current verification processes must be checked before claiming success.


## 2026-11-17: Model experiment and directory foundation
Completed eight regularization candidates in experiments/specialty-20261117-025202. Validation macro-F1 selected C=8 at 0.9673816168796527, matching the existing setting; no accuracy improvement or broader knowledge claimed. Existing deployed artifact preserved. Added five official-source hospital listings across Delhi, Noida, Mumbai, Bengaluru and Patiala with evidence level and check date. Individual doctor verification and consumer directory UI remain pending. Latest workspace TypeScript check completed successfully.
