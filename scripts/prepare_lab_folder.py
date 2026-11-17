"""Copy an inspectable lab handoff without moving the working installation."""
from pathlib import Path
from datetime import datetime
import hashlib
import html
import json
import os
import shutil

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = Path(os.environ['CARELANE_DESKTOP'])
DEST = DESKTOP / 'Carelane_Lab_Presentation'
if DEST.exists():
    DEST = DESKTOP / ('Carelane_Lab_Presentation_' + datetime.now().strftime('%Y%m%d_%H%M%S'))
DEST.mkdir(parents=True)

SKIP_DIRS = {'node_modules', '.venv', '.git', '.cache', '__pycache__', '.pytest_cache', '.expo', '.gradle', '.cxx', '.kotlin', 'build', 'dist', 'ios'}
SKIP_SUFFIX = {'.pyc', '.sqlite3', '.db', '.jks', '.keystore', '.log', '.aux', '.out', '.toc'}
def copy_tree(source, target, extra_skip=()):
    if not source.exists():
        return
    target.mkdir(parents=True, exist_ok=True)
    for item in source.iterdir():
        if item.is_symlink() or (hasattr(item, 'is_junction') and item.is_junction()):
            continue
        if item.name in SKIP_DIRS or item.name in extra_skip or item.name.startswith('.env') or item.name == 'local.properties':
            continue
        if item.is_dir():
            copy_tree(item, target/item.name, extra_skip)
        elif item.suffix not in SKIP_SUFFIX and '.sqlite3' not in item.name:
            shutil.copy2(item, target/item.name)

source = DEST/'02_Source_Code'/'healthcare-ai'
source.mkdir(parents=True)
for folder in ['healthcare_ml', 'config', 'scripts', 'tests', 'patient-app', 'desktop', 'models', 'data']:
    copy_tree(ROOT/folder, source/folder)
for pattern in ['*.ps1', '*.bat', 'requirements*.txt', '*.md', '.gitignore']:
    for item in ROOT.glob(pattern):
        shutil.copy2(item, source/item.name)

apps = DEST/'03_Apps_and_Website'
apps.mkdir()
shutil.copy2(ROOT/'output/desktop/Carelane 0.2.0.exe', apps)
shutil.copy2(ROOT/'output/android/Carelane-0.2.0-arm64.apk', apps)
# Explicit export copy: dist is excluded only from the source tree.
shutil.copytree(ROOT/'patient-app/dist', apps/'Website_Export')
reports = DEST/'04_Reports_and_Overleaf'
copy_tree(ROOT/'output/report', reports, {'qa'})
copy_tree(ROOT/'output/weekly-journal-overleaf', reports/'Weekly_Journal_Overleaf')
evidence = DEST/'05_Test_and_Training_Evidence'
copy_tree(ROOT/'reports', evidence, {'healthcare_research_bundle.zip', 'research_assets', 'report_qa'})
for experiment in ['specialty-20261117-025202', 'distilbert-20261117-12epochs']:
    copy_tree(ROOT/'experiments'/experiment, evidence/'Experiments'/experiment, {'models', 'data'})
logs = evidence/'Release_Logs'
logs.mkdir(parents=True)
for name in ['full-tests.log', 'consumer-final-check.log', 'workspace-final-check.log', 'shared-visit-check.log', 'web-final-build.log', 'desktop-build.log', 'android-release-build.log', 'android-signature-check.log']:
    if (ROOT/'logs'/name).exists():
        shutil.copy2(ROOT/'logs'/name, logs/name)
if (ROOT/'output/release-manifest.json').exists():
    shutil.copy2(ROOT/'output/release-manifest.json', evidence)
journals = DEST/'06_Journals_and_History'
journals.mkdir()
for name in ['PROJECT_JOURNAL.md', 'ERRORS_AND_CORRECTIONS_JOURNAL.md', 'TRAINING_JOURNAL.txt', 'MODELS_AND_TOOLS.txt', 'TWO_PERSON_WORK_SPLIT.txt']:
    shutil.copy2(ROOT/name, journals/name)
copy_tree(ROOT/'docs', journals/'Development_Notes')
(journals/'READ_FIRST.txt').write_text('Historical records: dates and plans describe the state at that time. Older tools lists and two-person task allocations are not the current architecture or evidence of individual contributions. Use 01_Lab_Guide for the current implementation. Team: Pranshu Sharma, Shashwat, Mayank.\n', encoding='utf-8')

baseline = json.loads((ROOT/'reports/specialty_baseline_metrics.json').read_text())
transformer = json.loads((ROOT/'experiments/distilbert-20261117-12epochs/reports/specialty_distilbert_metrics.json').read_text())
queue = json.loads((ROOT/'reports/queue_catboost_metrics.json').read_text())
guide = f'''# Carelane: complete lab explanation and demonstration
Team: Pranshu Sharma, Shashwat, Mayank
Prepared from the implemented local release, 17 November 2026.

## 1. Your opening explanation (about 45 seconds)
Our project is Carelane, a healthcare navigation and appointment-management prototype. It has three interfaces: a consumer interface, a hospital reception interface and an administrator interface. A consumer can describe symptoms, get experimental department suggestions, browse providers and create a demonstration appointment. Reception manages the visit lifecycle, and administrators manage staff accounts and view activity. We reuse the same interface code for the website, Windows client and Android app, with a shared Python backend.

The important boundary is that this is an educational prototype. Its real-provider directory links to official sources, while its booking workflow uses fictional doctors. It does not diagnose patients or book appointments with real hospitals.

## 2. The problem and the objective
The problem we model is fragmented care navigation: people may not know which department to approach, and reception and patients need a consistent view of appointments and queues. Our objective is to connect department suggestions, appointment state and reception actions in one demonstrable workflow. We have demonstrated software behaviour, not measured a reduction in actual hospital waiting time.

## 3. What each interface does
- Consumer: symptom guide, suggested departments, fictional doctor search, available slots, booking, saved visits, check-in and simulated live queue.
- Reception: password-protected access to its assigned hospital's appointments; search by token, doctor or status; check in, call and complete a visit; close or reopen permitted doctor slots.
- Administrator: overview of activity, creation and enable/disable controls for staff accounts, reception hospital assignment and access to schedules. Dedicated hospital onboarding, directory editing and model management screens are not implemented.
- Public directory: 14 sourced hospital/doctor entries across Delhi, Noida/NCR, Mumbai, Bengaluru and Patiala. Each entry has source information and a check date. Some evidence is an official search excerpt rather than a full-page review. It is not a medical-registration audit.

## 4. Architecture: explain this from left to right
Consumer / Reception / Admin
        -> Shared Expo + React Native + TypeScript interface
        -> HTTP requests to FastAPI
        -> Session checks, permissions and request validation
        -> SQLite for accounts, appointments and audit data
        -> Saved Python models for department and queue predictions
        -> JSON response -> screen updates

The browser runs the web version of the shared interface. Electron opens that website in a desktop window. Expo generates the Android application, built using Gradle, Java and the Android SDK. The Android app connects to the same backend over the local network. The trained model executes in the Python backend, not inside the APK.

An API is the contract between the screen and the server. For example, POST /api/guidance requests specialty suggestions, POST /api/appointments creates a booking, and POST /api/staff/appointments/{{id}}/action changes a visit. The server, not just the buttons, enforces permission checks.

## 5. Activity diagram: how to explain the decisions
Start -> choose workspace.
Consumer branch -> browse or enter symptoms -> validate input -> return suggestions or ask for clearer information -> choose a fictional provider -> select slot -> check slot availability -> save appointment or report conflict -> view visit status.
Staff branch -> enter credentials -> authenticate -> reject invalid credentials or open authorised workspace -> verify hospital access -> check in -> call patient -> complete visit.
Administrator branch -> authenticate -> inspect activity or manage accounts and permitted schedules.
The consumer periodically fetches the new state, so reception changes appear without manually reloading. Staff sign-out clears local state; a successful online sign-out also revokes the token.

Explain the diamond-shaped decisions in a diagram as yes/no branches: valid input? valid session? correct hospital? slot still available? valid next status? Explain arrows as control flow and rounded start/end nodes as entry/termination. An activity diagram describes behaviour over time; an architecture diagram describes the components that cooperate.

The implemented visit state sequence is booked -> checked_in -> ready -> completed. The API rejects unsupported transitions. A booked visit can also be cancelled. A database transaction and a unique constraint protect against two active appointments using the same provider and slot.

## 6. The models: do not mix up experiments with the live app
- Live department suggestions: word and character TF-IDF with balanced Logistic Regression, implemented using scikit-learn. It ranks up to three specialty labels.
- Condition baseline: a separately trained TF-IDF + Logistic Regression research classifier for 22 dataset conditions. The consumer app does not present this as a diagnosis.
- Specialty DistilBERT: a fine-tuned pretrained language model for the same specialty task. It is a research comparison; the current consumer guidance route explicitly chooses the baseline.
- Queue model: CatBoost regression trained on simulated arrivals. The app uses it for General Medicine, Dermatology and Orthopedics. Other departments use an arithmetic fallback. All queue estimates are simulated.

TF-IDF turns text into numbers based on term frequency and rarity. Word features represent words and short phrases; character features capture parts of words and can help with some spelling variation. Logistic Regression learns a weight for each feature and class. Its class scores are uncalibrated model outputs, not medical probabilities.

DistilBERT starts with pretrained language representations, tokenises descriptions, and adjusts weights for specialty classification. AdamW updates its weights using class-weighted cross-entropy loss. CatBoost learns an ensemble of decision trees to estimate a continuous waiting-time value.

## 7. Where the data came from and how training worked
Text source: the gretelai/symptom_to_diagnosis dataset on Hugging Face. The downloaded provenance and licence records are included in the project. The publisher describes LLM rewriting of source descriptions. This is a small educational benchmark, not our own hospital patient dataset.

Preparation removed five exact duplicates and seven training rows too similar to the test set, as recorded in reports/data_audit.json. The prepared split has 673 training, 168 validation and 212 test examples. There are 22 condition labels, mapped to nine specialty labels using an author-defined, medically unreviewed mapping in config/specialty_mapping.json.

Training split: used to fit parameters. Validation split: used to select settings and checkpoints. Test split: used to report held-out performance. We did not select the model based on its test score. The test set has been reported across successive experiments, so a new untouched external test set is needed before making stronger generalisation claims.

Baseline training fits TF-IDF on the training text, trains candidate Logistic Regression pipelines, compares validation macro-F1 and saves the selected pipeline with joblib. The later experiment tried C values 0.25, 0.5, 1, 2, 4, 8, 16 and 32. C controls regularisation strength: smaller C means stronger regularisation. C=8 was retained; some larger values tied it.

DistilBERT was downloaded from distilbert/distilbert-base-uncased and fine-tuned locally using PyTorch and Transformers. The recorded hardware included an RTX 4050 Laptop GPU. Its settings include batch size 8, gradient accumulation 2, maximum 128 tokens, learning rate 0.00002, AdamW, and mixed precision on CUDA. The latest run allowed 12 epochs and selected epoch {transformer['best_epoch']} using validation macro-F1. An epoch is one pass over the training data; more epochs can overfit instead of improving generalisation.

PowerShell only launched the jobs. Python and the training libraries performed the learning. We did not use Colab or a hosted training website for these runs. Saved reports, model metadata and journals provide the evidence.

## 8. Results you can quote accurately
- Saved specialty baseline: test accuracy {baseline['test']['accuracy']*100:.2f}%; test macro-F1 {baseline['test']['macro_f1']*100:.2f}%; validation macro-F1 {baseline['validation']['macro_f1']*100:.2f}%.
- Latest 12-epoch DistilBERT experiment: test accuracy {transformer['test']['accuracy']*100:.2f}%; test macro-F1 {transformer['test']['macro_f1']*100:.2f}%; selected epoch {transformer['best_epoch']}; recorded training time {transformer['training_seconds']:.2f} seconds.
- Saved CatBoost queue experiment: test mean absolute error {queue['test_mae_minutes']:.2f} minutes, compared with {queue['test_baseline_mae_minutes']:.2f} minutes for its arithmetic baseline, on simulated data only.
- The additional baseline search and transformer epochs did not improve the previous selected metrics. They did not create new symptom knowledge.
- Software evidence: 24 backend tests passed; TypeScript and web export passed; consumer and staff browser checks passed; the shared visit lifecycle passed; the packaged Windows client launched; Android compiled and its APK signature verified. No physical Android test was performed.

Accuracy is the fraction of correct labels. Precision asks how often predictions of a class are correct. Recall asks how many actual cases of that class were found. F1 balances precision and recall; macro-F1 averages class F1 values equally. MAE is the average absolute numerical error. Never describe classification accuracy as a hospital success rate or diagnosis guarantee.

## 9. What we used, why, and the alternatives
- React Native + Expo: shared interface across web and Android. Separate Kotlin and web implementations give deeper platform control but duplicate development work.
- TypeScript: catches many interface/data-shape mistakes before running. Plain JavaScript has fewer compile-time checks.
- FastAPI + Python: typed API validation and direct access to Python models. A Node backend would need model conversion or a separate Python service.
- SQLite: simple local database with transactions and no separate database server. PostgreSQL is the stronger option for a remotely hosted service with multiple server instances; that migration is not implemented.
- TF-IDF + Logistic Regression: fast, comparatively small and appropriate as a reproducible baseline for limited text data. A transformer is more resource-intensive and is not automatically better on this benchmark.
- DistilBERT: a smaller pretrained transformer for experimentation. Full BERT or a generative model needs more resources and still needs carefully reviewed data and evaluation.
- CatBoost: handles structured numeric and category features for queue regression. Arithmetic is simpler to inspect; neither model is validated on real hospital traffic here.
- Electron: reuses the website in a Windows desktop window. Native Windows UI frameworks would require additional interface development. The executable relies on the local backend and website.
- Scrypt: salted password hashing rather than storing staff passwords in plaintext. Staff session tokens are stored hashed on the server and expire after eight hours. This does not mean all medical data is encrypted.
- Five-second polling: fetches updated visit state with a simple HTTP flow. WebSockets can reduce latency for larger live systems but add connection-management complexity.

## 10. Data storage and security explanation
data/app_demo.sqlite3 holds consumer sessions, appointments, slot blocks and staff appointment audit records. data/staff.sqlite3 holds staff accounts and session records. The API scopes reception access to its assigned hospital and protects administrator routes. Disabling an account revokes its sessions. The symptom route does not persist raw symptom descriptions.

The lab copy excludes live databases, account passwords, dependency caches and generated signing keys. It includes source, trained models, public research data and evidence. The working installation still holds local demo accounts. Do not show passwords on the projector. Local HTTP is a demonstration setting, not a production security claim.

## 11. Code walkthrough: open these files in this order
1. patient-app/Workspace.tsx: workspace selection, staff login, dashboards and backend connection settings.
2. patient-app/App.tsx: consumer screens, booking and refreshed visit state.
3. patient-app/src/api.ts: requests and shared types; StaffManagement.tsx, ScheduleManagement.tsx and HospitalDirectoryScreen.tsx: the dedicated screens.
4. healthcare_ml/patient_api.py: API routes, input checks, transactions and visit transitions.
5. healthcare_ml/staff.py: password hashing, session validation and staff access.
6. healthcare_ml/predict.py: loading saved models and inference.
7. healthcare_ml/train_baseline.py, train_transformer.py and train_queue.py: model training.
8. healthcare_ml/prepare.py and config/specialty_mapping.json: dataset preparation and proxy labels.
9. tests/: repeatable backend checks; patient-app/scripts/check-shared-visit.cjs: browser lifecycle test.
10. models/: saved weights and metadata; 05_Test_and_Training_Evidence/: metrics and screenshots.

The code copy is under 02_Source_Code/healthcare-ai. Website_Export is compiled website output, not the original readable component source. Native Android files are generated from the shared app. Inspect the TypeScript files to explain the interface.

## 12. Demonstration order (about 8-10 minutes)
Before the lab: use this laptop, start Carelane, check Wi-Fi if using Android, keep staff credentials private, and open the report and evidence folders. Do not retrain during the demonstration; use the saved models and recorded runs.
1. Double-click OPEN_WEBSITE_ON_THIS_LAPTOP.bat. Explain the three workspaces.
2. Open For you, select the itchy-skin example and show department suggestions. Explain that the saved classifier runs on the backend.
3. Browse a fictional provider, select a free slot and save a demo appointment. Note its token.
4. Open a second browser window for reception. Sign in, search that token, check in, call and complete the visit. Keep the consumer visit/queue screen visible to show updates.
5. Open administration and show staff accounts, account controls and the overview. Avoid disabling the current account.
6. Open the real hospital directory, filter Patiala and show the official source link. Explain why these listings are separate from fictional bookings.
7. Open the Windows launcher to show the same role chooser. Show the Android APK; only claim an on-device demonstration if you have actually installed and run it.
8. Show the source files, metrics, test evidence, technical report and journals. End with current limits and next steps.

If the service fails, run the website launcher again and read the original project's logs. On a phone, localhost points to the phone, not the laptop: use the laptop Wi-Fi address and port 8002 after starting the phone service. If a live demo is unavailable, show screenshots explicitly as recorded test evidence, not as a live interaction.

## 13. Likely viva questions and direct answers
Q: Is it AI or ordinary software?
A: Both. Department classification and the simulated queue regressor are machine learning. Login, scheduling, permissions, directory search and visit transitions are conventional software.
Q: Does it diagnose diseases?
A: No. The consumer interface suggests experimental departments. The condition classifier is a separate research artifact.
Q: Does it use ChatGPT to answer every question?
A: No. The live route uses a saved scikit-learn classifier and authored guidance. It is not a general medical chatbot.
Q: Why did you train again if accuracy did not improve?
A: To compare candidate settings and more epochs under recorded evaluation. A negative result is useful evidence; we preserved the existing selection.
Q: Can it handle every symptom, including abdominal pain?
A: No. There are authored abdominal questions and a heuristic input check, but coverage remains limited. New reviewed data and external clinical evaluation are needed.
Q: Are your doctors and bookings real?
A: Public directory entries are sourced real listings. Appointment providers and bookings are fictional, with no real hospital connection.
Q: How do two users see the same booking?
A: Their interfaces call the same backend and database. Reception changes the stored status, and the consumer polls for the updated state.
Q: What prevents double booking?
A: A transaction plus a unique database constraint for an active provider/slot pair; the server returns a conflict if the slot was taken.
Q: Can reception access another hospital by modifying the screen?
A: The API enforces hospital scope independently of the UI, and tests cover that boundary.
Q: Is it deployed online?
A: It is running locally. A public cloud deployment is not established.
Q: What is the desktop executable?
A: An Electron client for the shared website. It requires the local services; it does not contain a standalone Python backend.
Q: What did each team member implement?
A: Describe only work each person can substantiate. The coding assistant performed substantial implementation and testing. This folder does not invent individual contributions; review, understanding, execution and presentation work should be recorded honestly.
Q: What is the next step?
A: Physical Android validation, hosted HTTPS infrastructure, production authentication, hospital integration agreements, medically reviewed data and independent evaluation. These are future work, not completed capabilities.

## 14. How to describe the SDLC and UML
Describe requirements (three roles and shared platforms), design (client/API/model/database), implementation (screens and routes), testing (unit/API/browser/build checks), delivery (local website and app packages) and maintenance (journals and corrections). The work used iterative changes and verification; do not claim a formal methodology or controlled clinical study that was not conducted.

In a use-case diagram, consumer, reception and admin are actors and their permitted actions are use cases. A class diagram groups entities such as StaffUser, Provider, Appointment and Session with their properties and relationships. The actual database schema is the evidence for stored entities; a conceptual UML class does not necessarily correspond to a Python class. In a sequence diagram, show the consumer screen sending a request to the API, the API validating access and querying the database/model, then returning a response. Explain the activity flow using section 5.

## 15. Submission and portability
This folder is a copied presentation snapshot. Original project: {ROOT}
The two root launchers deliberately use that working installation on this laptop. Copying this folder to another computer does not copy Python environments, Node packages, SDKs or demo accounts. Follow the source setup/readme instructions, install dependencies and create new staff accounts before demonstrating on another machine. Website_Export still needs a reachable backend; opening index.html alone is not the full application.
Older report PDFs and Overleaf sources are included as historical documents. Use this guide and the latest technical guide for current status. iOS was removed from scope. We have not established clinical validity, public hosting or real hospital integration.
'''
guide_dir = DEST/'01_Lab_Guide'
guide_dir.mkdir()
(guide_dir/'LAB_EXPLANATION_AND_VIVA.txt').write_text(guide, encoding='utf-8')
(guide_dir/'LAB_EXPLANATION_AND_VIVA.md').write_text(guide, encoding='utf-8')
parts = []
for line in guide.splitlines():
    if line.startswith('# '):
        parts.append('<h1>'+html.escape(line[2:])+'</h1>')
    elif line.startswith('## '):
        parts.append('<h2>'+html.escape(line[3:])+'</h2>')
    elif line.strip():
        parts.append('<p>'+html.escape(line)+'</p>')
(guide_dir/'OPEN_LAB_GUIDE.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Carelane Lab Guide</title><style>body{max-width:950px;margin:40px auto;padding:0 25px;font:17px/1.65 system-ui;color:#173d3b;background:#fbfcfa}h1{font-size:36px}h2{margin-top:42px;border-bottom:2px solid #cbded8;padding-bottom:8px}p{white-space:pre-wrap;color:#263b3a}@media print{body{font-size:11pt;margin:0;max-width:none}h2{break-after:avoid}p{orphans:3;widows:3}}</style><body>'+''.join(parts)+'</body></html>', encoding='utf-8')
(DEST/'START_HERE.txt').write_text('CARELANE LAB PRESENTATION\n\n1. Read 01_Lab_Guide/OPEN_LAB_GUIDE.html (also available as TXT and Markdown).\n2. Use OPEN_WEBSITE_ON_THIS_LAPTOP.bat for the live demo.\n3. Use OPEN_WINDOWS_APP_ON_THIS_LAPTOP.bat for the copied Windows app.\n4. Show 02_Source_Code for implementation, 03_Apps_and_Website for builds, 04_Reports_and_Overleaf for reports, 05_Test_and_Training_Evidence for measured results, and 06_Journals_and_History for journals.\n\nThis is a COPY. The working installation has not been moved. Launchers use it on this laptop. Dependencies and live account/database files are intentionally excluded from this presentation snapshot. It is not a standalone installer. Old reports and plans may describe earlier versions; the lab guide describes the current state.\n\nAndroid: use the existing project START_PHONE_SERVICE.bat and configure the laptop Wi-Fi IP:8002 in the app. No physical Android validation is claimed.\n', encoding='utf-8')
(DEST/'OPEN_WEBSITE_ON_THIS_LAPTOP.bat').write_text(f'@echo off\r\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "{ROOT / "scripts/start_patient_app.ps1"}"\r\nif errorlevel 1 pause\r\n', encoding='utf-8')
(DEST/'OPEN_WINDOWS_APP_ON_THIS_LAPTOP.bat').write_text(f'@echo off\r\nset "CARELANE_PROJECT_ROOT={ROOT}"\r\nstart "" "%~dp003_Apps_and_Website\\Carelane 0.2.0.exe"\r\n', encoding='utf-8')
# Hash the copied source and artifacts so the snapshot can be checked later.
files = []
for path in sorted(DEST.rglob('*')):
    if path.is_file():
        digest = hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()
        files.append({'path':path.relative_to(DEST).as_posix(),'bytes':path.stat().st_size,'sha256':digest})
(DEST/'CONTENTS_MANIFEST.json').write_text(json.dumps({'created':datetime.now().isoformat(),'original':str(ROOT),'files':files}, indent=2), encoding='utf-8')
print(json.dumps({'folder':str(DEST),'files':len(files),'megabytes':round(sum(f['bytes'] for f in files)/1024**2,1)}, indent=2))
