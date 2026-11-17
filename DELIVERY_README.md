# Carelane delivery

## Open the website
Double-click `START_APP.bat`. Open http://localhost:8081. The workspace chooser offers consumer, reception and administrator views.

## Windows desktop
Run `output/desktop/Carelane 0.2.0.exe`. Keep it in this project folder structure so it can find the local service launcher. This is an unsigned portable desktop client, not a self-contained backend installer. The Python environment, model files and app dependencies in this project are required for local startup. To use a different deployed website, set CARELANE_URL before launch; CARELANE_PROJECT_ROOT can override the local project path.

## Android
Install `output/android/Carelane-0.2.0-arm64.apk` on an ARM64 Android device. This is a locally signed demonstration build, not a Play Store release. A physical device was not connected during packaging.

For a phone demonstration, connect the phone and computer to the same trusted Wi-Fi, run `START_PHONE_SERVICE.bat`, then open Connection settings on the app's first screen. Enter `http://YOUR_COMPUTER_WIFI_IP:8002` and save. Keep the service window open. A firewall may require allowing Python on the private network. Do not enter localhost on the phone; that points to the phone itself. The demonstration supports local HTTP; use HTTPS for a remotely hosted service.

## Staff accounts
Local demonstration accounts and generated passwords are in `.env.demo.json` in the project root. This file is excluded from Git. Use the matching reception or administrator workspace. Do not publish this file. An administrator can create additional staff accounts and assign reception to a demo hospital. Disabling an account revokes its sessions. Staff sessions expire after eight hours and are not persisted in browser storage.

## Demonstrate the workflow
1. Consumer: open For you, use the symptom guide or browse fictional doctors, reserve a slot, and open My visits.
2. Reception: sign in, find the appointment, check in, call the patient and complete the visit. Doctor schedules can close or reopen future slots.
3. Administrator: view aggregate activity and use Manage staff to create or disable accounts.
4. Public directory: open Real hospital directory from the consumer toolbar, choose a city and follow an official provider link. These listings do not reserve real appointments.

## Presentation report
`output/report/Carelane_Technical_Presentation_Guide.pdf` explains tools, rationale, alternatives, training, architecture and storage. The maintained text is `docs/TECHNICAL_PRESENTATION_GUIDE.md`.

## Evidence and limits
- Browser and desktop evidence: `reports/app/`.
- Build logs: `logs/android-short-build.log`, `logs/desktop-build.log`.
- November training: `experiments/specialty-20261117-025202/` and `experiments/distilbert-20261117-12epochs/`.
- Additional training did not improve the previous held-out metrics. Coverage remains narrow and unreviewed. Abdominal symptom prompts are sourced informational guidance, not a trained diagnostic or emergency detector.
- Bookings, doctors in the booking flow and queue timing are demonstration data. Public provider listings have source links and check dates, with verification evidence level shown.
- Public cloud deployment, real hospital integrations and physical Android validation are not established by these local builds.
- iOS was explicitly removed from scope.
