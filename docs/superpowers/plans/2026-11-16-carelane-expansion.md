# Carelane Expansion Implementation Plan

> Execute with superpowers:executing-plans. User approved autonomous shared-app implementation, including routine implementation decisions.

**Goal:** Website, Windows desktop, Android and iOS experiences for consumers, reception staff and platform administrators; evaluated model improvements, sourced provider directory and presentation guide.

**Architecture:** Extend Expo/React Native with role-specific navigation and a shared FastAPI service. Enforce staff permissions and hospital boundaries on the server. Preserve local data; use explicit migrations and configurable backend URLs. Package Windows with a desktop wrapper and configure native mobile builds.

**Tech stack:** Existing Expo 57, TypeScript, FastAPI, SQLite, scikit-learn, PyTorch and CatBoost; desktop packaging selected after toolchain inspection.

**Spec:** User requirements and autonomous approval in chat on 2026-11-16; this document records implementation choices.

## Global constraints
- All four platforms expose consumer, reception and admin experiences.
- Public source listings do not imply partnership or live appointment availability.
- Preserve current model artifacts before experiments; select using validation data, never tune on final test outcomes.
- Describe medical coverage honestly; unknown inputs must not produce confident invented diagnoses.
- Store provider source URLs and verification dates. Include Delhi/NCR, Mumbai, Bengaluru and Patiala.
- Never claim a native installer, signing, deployment or device test succeeded without evidence.

## Review focus
- Cross-hospital access and consumer privilege escalation must fail on the API.
- Double booking and invalid queue transitions must remain transactional.
- Expired credentials and unreachable backend must yield recoverable UI states.
- Ambiguous, misspelled and out-of-scope symptoms require explicit uncertainty.
- Provider citations and training results must remain reproducible and distinguish simulated data.

## Tasks
- [ ] Staff authentication and permissions: add healthcare_ml/staff.py and tests/test_staff.py; salted password hashes, expiring tokens, hospital-scoped reception operations, admin-only management, audit events. Run isolated API tests including wrong passwords, consumer tokens, cross-hospital calls and revoked sessions.
- [ ] Three-role UI: add patient-app/src role components and staff client, update App.tsx. Preserve consumer flow; add login/logout, reception schedules/check-in/queue and admin hospital/user/directory/model management. Verify TypeScript and end-to-end role isolation.
- [ ] Provider directory: research official provider sites; populate data/public_directory.json with city, specialty, hospital, citations and verification date; add search/filter UI and schema tests. No fabricated ratings, fees or availability.
- [ ] Model experiments: inspect training provenance, archive baseline, run tracked candidate experiments with validation selection; add uncertainty handling and evaluated spelling/abdominal symptom cases. Record accuracy, macro-F1, latency, coverage and limitations.
- [ ] Desktop and mobile: build web export, Windows package, Android installer if toolchain permits; configure iOS signing/build path. Test launch and API connections; record exact outputs and outstanding external requirements.
- [ ] Presentation guide and journals: document tools, reasons, alternatives, training methods, architecture, storage paths, commands, test evidence and limitations. Produce readable report artifact and update both project and corrections journals.
- [ ] Final verification: run API tests, typecheck, builds and browser workflows for each role; inspect native outputs and directory evidence. Completion requires evidence for every deliverable, not just passing unit tests.

## Scope and evidence update — 2026-11-17
The user removed iOS. The delivered local scope is website, Windows client and Android APK, each sharing consumer/reception/admin interfaces. Staff administration includes accounts and aggregate activity; reception schedules and appointment lifecycle are implemented. Dedicated hospital onboarding, directory editing and model administration screens from the exploratory task list are not implemented; directory/model maintenance currently uses repository files and scripts.

Verified: 24 backend tests, TypeScript, web export, consumer flow, staff sign-in/logout, city directory filter, cross-workspace appointment lifecycle and packaged Windows launch. APK compilation and signature verification passed. Physical Android testing, public hosting, clinical validation and live hospital integrations remain outstanding. The original unchecked list above is retained as the planning record, not a claim of completion.
