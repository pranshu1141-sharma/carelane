"""Evidence-based retrospective problem/solution journal; no private credentials."""
from pathlib import Path
import json, shutil, hashlib
from html import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'output/pdf'
OUT.mkdir(parents=True, exist_ok=True)
LAB = Path('C:/Users/HP/OneDrive/Desktop/Carelane_Lab_Presentation')
# Date, title, category, observation/cause, response, evidence/result, status, lesson.
rows = [
('6 Sep 2026', 'CUDA dependency download stalled', 'Setup failure',
 'The normal pip download of the PyTorch CUDA wheel stalled before writing wheel bytes. An earlier package-resolution attempt was cancelled to install the CUDA build first; this was not a failed training run.',
 'Used a range-based downloader for the same official PyTorch 2.7.1 CUDA 12.6 wheel. Checked the published SHA-256 before installation; other dependencies were installed independently.',
 'TRAINING_JOURNAL.txt; scripts/download_cuda_wheel.py; logs/gpu_job.log; reports/environment.json. Later GPU training completed.',
 'Resolved locally', 'Separate download/setup failures from model-training failures and verify downloaded binaries.'),
('6-7 Sep 2026', 'Duplicate data could weaken evaluation', 'Data-quality issue',
 'The audit found five exact duplicates and seven publisher-training rows similar to held-out test records. Shared or near-identical examples can overstate generalisation.',
 'Removed exact duplicates, grouped text using character TF-IDF similarity at 0.90, and excluded training rows linked to test groups. Retained 673 training, 168 validation and 212 test examples.',
 'reports/data_audit.json; healthcare_ml/prepare.py; tests/. The audit records exclusions and split counts.',
 'Mitigated; residual risk', 'Audit before training. Similarity filtering cannot prove the absence of all semantic leakage or source-data artifacts.'),
('6 Sep-17 Nov 2026', 'Upstream test-client deprecation warnings', 'Maintenance warning',
 'Tests report warnings for the httpx/Starlette test-client path and the anyio BlockingPortal alias. These are dependency warnings, not assertion failures.',
 'Kept the warnings visible. No compatible dependency migration is recorded, so no fix is claimed. A future update should check compatible versions and rerun tests.',
 'logs/cpu_tests.log; logs/gpu_job.log; logs/full-tests.log. Latest recorded suite: 24 passed, two warnings.',
 'Open', 'A passing suite does not mean all warnings have been corrected.'),
('7 Sep 2026', 'Dashboard missing requests and connection reset', 'Server observation',
 'The dashboard server logged two HTTP 404 responses and a ConnectionResetError. The saved log does not establish the initiating user action or exact cause.',
 'No specific corrective change is documented. Later dashboard QA passed; this is evidence of later functionality, not proof of a repair to those particular requests.',
 'logs/report_server_stderr.log; reports/report_qa/verification.json. QA records five sections and 48 checked download links.',
 'Cause unconfirmed', 'Do not invent a root cause from an isolated log entry. Reproduce it if it recurs.'),
('9 Sep 2026', 'Repeated or competing bookings', 'Preventive reliability change',
 'A retry could otherwise create a second appointment, and concurrent requests could compete for one provider/slot. The record documents a design risk, not a production incident.',
 'Added an idempotency request identifier, a unique constraint for active provider/slot pairs and transactional booking. Conflicting requests are rejected; cancellation releases an eligible slot.',
 'healthcare_ml/patient_api.py; tests/test_patient_api.py; reports/app/browser-checks.json. Tests cover retries, conflicts and booking persistence.',
 'Implemented and tested', 'Enforce consistency in the database and server, not only by disabling a button.'),
('7 Sep-17 Nov 2026', 'Some test descriptions remain misclassified', 'Model limitation',
 'Saved held-out predictions contain seven specialty-baseline errors, nine DistilBERT errors and twelve condition-baseline errors. A software test passing does not eliminate prediction errors.',
 'Retained row-level predictions for review. Later tuning did not remove the measured error rate. Clinician review and independent external data remain proposed work, not completed correction.',
 'reports/*_test_predictions.csv; reports/*_metrics.json; experiments/specialty-20261117-025202/. Specialty baseline test accuracy remains 96.70%.',
 'Open research issue', 'Report model errors separately from application crashes and avoid claims of clinical accuracy.'),
('14 Sep 2026', 'PowerPoint import check lacked a runtime setting', 'Export validation failure',
 'The initial finalisation exported a candidate deck but the first-party import check failed with RUNTIME_NODE_MODULES is required. This was a validation-environment failure.',
 'Reran finalisation with RUNTIME_NODE_MODULES pointing to the bundled Node dependencies.',
 'ERRORS_AND_CORRECTIONS_JOURNAL.md; output/presentation/.build/validation.json. Structural import, package, slide-count and font checks then passed for the 14-slide deck.',
 'Resolved for that export', 'Separate successful file creation, structural validation and visual review.'),
('14 Sep 2026', 'Diagram connector layout warnings', 'Presentation warning',
 'The layout validator reported six connector_over_text warnings on slides 5, 7 and 8. Zero hard findings did not establish good visual readability.',
 'No connector repair is evidenced. The user stopped the presentation task before planned full-size visual review. Inspect affected slides, adjust any crossing connectors and revalidate before submission.',
 'output/presentation/.build/validation.json; output/presentation/final/Carelane_Project_Presentation_2026.pptx.',
 'Open visual review', 'A structurally valid presentation can still have readability problems.'),
('14 Sep 2026', 'LaTeX underfull line warnings', 'Report formatting warning',
 'The report compilation log contains Underfull hbox notices although a PDF was produced. No confirmed content loss or exact repaired paragraph is documented.',
 'Preserved the PDF and source. Review flagged lines visually before deciding whether spacing or wording needs adjustment; no correction is claimed from compilation success alone.',
 'output/report/overleaf/main.log; output/report/Carelane_Project_Report.pdf.',
 'Review pending', 'Treat typography warnings as review prompts rather than automatically calling them fatal errors.'),
('16-17 Nov 2026', 'Missing staff roles and hospital boundaries', 'Scope gap and preventive security work',
 'The earlier patient prototype did not provide the requested reception/admin workflows. Client-side role selection alone would not prevent cross-hospital access.',
 'Added salted scrypt staff passwords, expiring hashed sessions, server-side role/hospital checks, account controls and an audit trail for staff appointment actions.',
 'healthcare_ml/staff.py; healthcare_ml/patient_api.py; tests/test_staff.py; tests/test_staff_api.py. Tests cover unauthorised and cross-hospital operations.',
 'Implemented and tested locally', 'Authentication identifies the user; authorisation decides which records and actions they may access. Production security is not established.'),
('17 Nov 2026', 'New directory component collided with module naming', 'Frontend integration defect',
 'A new Directory import resolved to the existing directory.ts module on Windows rather than the intended component. An existing Directory.tsx file also needed preservation.',
 'Renamed the new component HospitalDirectoryScreen.tsx, updated the import and restored the pre-existing Directory.tsx content.',
 'patient-app/Workspace.tsx; patient-app/src/HospitalDirectoryScreen.tsx; logs/typecheck-final.log; reports/app/workspace-checks.json. Type checking and directory checks passed.',
 'Resolved', 'Avoid filenames that differ only subtly in case or extension, and inspect existing files before replacing them.'),
('17 Nov 2026', 'Real provider directory was missing from the tested flow', 'Scope gap',
 'Earlier documentation said the real-provider file was empty and the booking directory was fictional. Those historical notes no longer describe the whole current app.',
 'Added a separate searchable directory of 14 hospital/doctor listings across Delhi, Noida/NCR, Mumbai, Bengaluru and Patiala, with official source URLs, dates and evidence levels.',
 'data/public_directory.json; patient-app/src/HospitalDirectoryScreen.tsx; reports/app/workspace-checks.json. Patiala filtering passed.',
 'Directory added; integration limited', 'Source attribution does not imply hospital partnership, medical-registration verification or live appointment availability.'),
('17 Nov 2026', 'More training did not improve accuracy', 'Experimental result',
 'Repeated training was requested to improve efficiency and coverage. Reusing the same small dataset cannot automatically add medical knowledge.',
 'Compared eight Logistic Regression C settings and ran DistilBERT for 12 epochs in isolated experiment folders. Validation retained C=8 and transformer epoch 8; deployed artifacts were preserved.',
 'experiments/specialty-20261117-025202/; experiments/distilbert-20261117-12epochs/reports/; TRAINING_JOURNAL.txt. Baseline validation macro-F1 0.96738; transformer test accuracy 0.95755. Neither improved the earlier result.',
 'Experiment completed; improvement not achieved', 'Report negative results honestly. Broader performance needs reviewed new data and independent evaluation, not just more epochs.'),
('17 Nov 2026', 'Android native build failed in a deeply nested path', 'Build failure',
 'CMake/Prefab could not launch prefab_command.bat from the long OneDrive/pnpm path. The log records CreateProcess error=2. The recorded working diagnosis was path/tooling depth; the log alone does not isolate the exact Windows limitation.',
 'Copied build inputs into C:/Users/HP/cl-build-20261117 and installed a flatter npm dependency tree. Kept the original project intact and rebuilt with Gradle.',
 'logs/android-build.log records failure; logs/android-short-build.log and logs/android-release-build.log record successful builds. Latest ARM64 APK signature verifies.',
 'Resolved by environment workaround', 'Keep native build paths short and preserve the original failing log. A successful workaround is stronger evidence than a guessed error explanation.'),
('17 Nov 2026', 'Offline sign-out trapped staff in the workspace', 'Application defect',
 'Staff sign-out originally cleared local state only after the server revocation request succeeded. Losing the connection could leave the workspace displayed.',
 'Moved local token/profile/visit cleanup into finally. Online sign-out still requests server token revocation; offline cleanup cannot guarantee immediate remote revocation.',
 'patient-app/Workspace.tsx; patient-app/scripts/check-workspaces.cjs; logs/workspace-final-check.log. The browser aborts the logout request and verifies return to the chooser.',
 'Resolved and regression-tested', 'Local recovery should not depend entirely on a network response.'),
('17 Nov 2026', 'Windows launch checked only the website', 'Startup reliability defect',
 'An available web server did not prove that the API and model service were running. The desktop client could open without a functioning backend.',
 'Changed desktop startup to check both the website and the Carelane API health response, and run the local launcher when services are unavailable.',
 'desktop/main.cjs; scripts/start_patient_app.ps1; reports/app/desktop-check.json. Packaged launch passed; the health-check change was also source-reviewed.',
 'Implemented; launch verified', 'Check dependencies, not just the visible page. A dedicated forced-backend-outage browser test is not recorded.'),
('17 Nov 2026', 'Consumer appointment status could remain stale', 'Cross-interface state defect',
 'Reception could change a visit while the consumer continued to see old appointment state.',
 'Added immediate fetching and five-second appointment polling on visits/queue screens, with cleanup when leaving the screen.',
 'patient-app/App.tsx; patient-app/scripts/check-shared-visit.cjs; reports/app/shared-visit-check.json. Separate browser sessions verified check-in, calling and completion appearing to the consumer without reload.',
 'Resolved and verified end to end', 'Test the same record across multiple users, not only one screen in isolation.'),
('17 Nov 2026', 'Unrelated text still received department rankings', 'Model-input handling defect',
 'A classifier with fixed labels can assign a department to text outside its intended domain, including non-symptom inputs.',
 'Added a conservative symptom-keyword gate and an explanatory unsupported-input response with no specialty rankings. Added informational abdominal context and a source link separately from model predictions.',
 'healthcare_ml/guidance_context.py; healthcare_ml/patient_api.py; tests/test_guidance_context.py. Focused guidance tests passed.',
 'Mitigated, not comprehensively solved', 'A keyword gate can miss valid descriptions and accept misleading ones. It is not validated out-of-distribution or emergency detection.'),
('17 Nov 2026', 'Whitespace input passed the new gate', 'Regression introduced by a correction',
 'After the unsupported-input gate was added, a request containing ten spaces returned HTTP 200 instead of the expected validation error. The existing API regression test exposed it.',
 'Added stripped-length validation before the keyword gate, returning HTTP 422 when the meaningful input is too short.',
 'healthcare_ml/patient_api.py; tests/test_patient_api.py::test_real_model_guidance_and_invalid_input; logs/full-tests.log. Latest result: 24 passed, two warnings.',
 'Resolved and regression-tested', 'Test malformed inputs through the entire request path when adding an early return.'),
('17 Nov 2026', 'Phone cannot reach the laptop through localhost', 'Deployment configuration constraint',
 'On Android, localhost refers to the phone itself. Reusing a laptop-local backend URL would not reach the computer. This is a configuration constraint; no physical-phone failure was observed.',
 'Added persistent backend connection settings and START_PHONE_SERVICE.bat for trusted-LAN port 8002. Documented the laptop Wi-Fi address, firewall considerations and the need for a running backend.',
 'patient-app/Workspace.tsx; patient-app/src/api.ts; START_PHONE_SERVICE.bat; DELIVERY_README.md. APK builds; physical connectivity remains untested.',
 'Configuration provided; device test pending', 'Distinguish compiled native output from tested device networking.'),
('17 Nov 2026', 'Build labels and native version differed', 'Release metadata inconsistency',
 'The packaged release was labelled 0.2.0 while the Android native configuration still reported 0.1.0 during final packaging.',
 'Aligned Expo/native version to 0.2.0 and Android versionCode to 2, rebuilt the APK, then checked its manifest and signature.',
 'patient-app/app.json; generated android/app/build.gradle; logs/android-release-build.log; logs/android-signature-check.log. Final manifest reported org.carelane.patient, version 0.2.0, code 2, ARM64.',
 'Resolved', 'Verify metadata inside the artifact rather than relying on the output filename.'),
('17 Nov 2026', 'Dependency warnings remain in Android build', 'Maintenance warning',
 'The Android build reports deprecated Kotlin/Expo APIs and Gradle compatibility warnings even though the build completes.',
 'Retained the warnings in build logs. No dependency upgrade removing them is documented; investigate supported upgrades separately and recheck native builds.',
 'logs/android-short-build.log; logs/android-release-build.log. Gradle reports BUILD SUCCESSFUL alongside warnings.',
 'Open maintenance work', 'Do not rewrite upstream package code merely to hide warnings or claim a warning-free build.'),
('17 Nov 2026', 'Older reports described superseded status', 'Documentation consistency issue',
 'Historical records said no APK or sourced directory existed, and early tools lists described a planned stack that differs from the implemented FastAPI/Expo system.',
 'Preserved historical records with dated updates, wrote a current technical guide and lab explanation, and labelled historical documents in the Desktop handoff. This consolidated journal states current status without rewriting old events.',
 'DELIVERY_README.md; docs/TECHNICAL_PRESENTATION_GUIDE.md; PROJECT_JOURNAL.md; Desktop 01_Lab_Guide and 06_Journals_and_History/READ_FIRST.txt.',
 'Current guidance added', 'Use dated status and explicit supersession. Do not treat an old plan as evidence of implementation.'),
('17 Nov 2026', 'Moving the project could break the lab demo', 'Preventive delivery change',
 'The Windows client depends on the existing Python environment, model files and website. Moving only the executable or source would not create a standalone installation.',
 'Copied a 259-file presentation snapshot to the Desktop instead of moving the live project. Added launchers pointing to the working installation and a content/hash manifest; excluded live credentials, databases and signing keys.',
 'scripts/prepare_lab_folder.py; Desktop START_HERE.txt and CONTENTS_MANIFEST.json. Copied executable/APK hashes matched; the original website startup was checked.',
 'Resolved for this laptop', 'A presentation copy is not a portable runtime. Another computer needs dependency setup and new demo accounts.'),
('17 Nov 2026', 'Local demo login details needed simplifying', 'User-requested configuration change',
 'The user requested simpler reception credentials and an administrator login ID change for the local demonstration. This was not an authentication bug.',
 'Updated only the requested local account records using fresh salted password hashes, synchronised the private login file, and revoked prior sessions. General account-creation password rules were not relaxed. Credential values are deliberately absent from this journal.',
 'healthcare_ml/staff.py hashing/session implementation; live /api/staff/login checks performed in this chat. Reception and administrator authentication both succeeded; verification tokens were revoked.',
 'Completed and verified locally', 'Keep private account changes out of shareable reports and sign in again after session revocation.'),
('Current as of 17 Nov 2026', 'Unfinished validation and real-world integration', 'Outstanding scope, not a corrected bug',
 'No physical Android installation test, public cloud deployment, real hospital booking integration or clinical validation is established. Queue data are simulated; specialty labels are unreviewed proxies. Windows is a client dependent on project services.',
 'Documented these boundaries rather than marking them fixed. Next work is actual device testing, hosted HTTPS infrastructure, authorised hospital integration and independent reviewed data/evaluation. iOS was removed by the user, not completed.',
 'DELIVERY_README.md; docs/TECHNICAL_PRESENTATION_GUIDE.md; reports/queue_catboost_metrics.json; config/specialty_mapping.json; release build/test evidence.',
 'Open / explicitly excluded where stated', 'Do not equate local software tests with clinical safety, hospital partnership or a production release.'),
]

intro = ('This is a retrospective consolidation of every distinct problem located in the available project journals, selected build/test logs, source files and this conversation through 17 November 2026. It cannot establish unlogged events. Dates identify the evidence period, not invented daily or weekly attendance. Machine logs may use UTC; narrative dates use the local project chronology. Earlier entries were originally reconstructed on 14 September. Preventive changes, observed failures, warnings, model limitations and unfinished scope are labelled separately. No individual team-member contribution is inferred; substantial implementation and verification were performed by the coding assistant. The team should record only contributions it can substantiate.')
records = []
md = ['# Carelane - Complete Problems and Solutions Journal', '', 'Team: Pranshu Sharma, Shashwat, Mayank', 'Compiled: 17 November 2026', '', intro, '', '## Register']
for i, row in enumerate(rows,1):
    date,title,kind,problem,response,evidence,status,lesson=row
    record=dict(id=f'PS-{i:02}',date=date,title=title,category=kind,problem_and_cause=problem,solution_or_next_action=response,evidence_and_verification=evidence,status=status,lesson=lesson)
    records.append(record)
    md.append(f'- {record["id"]}: {title} - {status}')
for r in records:
    md += ['',f'## {r["id"]} - {r["title"]}',f'Date: {r["date"]}',f'Type: {r["category"]}',f'Status: {r["status"]}','',f'Problem and cause: {r["problem_and_cause"]}','',f'Solution or next action: {r["solution_or_next_action"]}','',f'Verification and evidence: {r["evidence_and_verification"]}','',f'Lesson learned: {r["lesson"]}']
md += ['', '## Evidence and maintenance notes', 'Evidence paths are relative to the original healthcare-ai folder. The Desktop snapshot contains many, but not all, historical raw logs. This document summarises recorded verification; it does not claim every check was rerun while writing the journal. Logs may be overwritten by later runs, so where the original failure output is missing the record relies on dated journals or conversation evidence. No new clinical or device testing was performed to write this document.', '', 'Future entry template: ID; observed date; category; reproduction steps; expected/actual behaviour; confirmed or suspected cause; exact correction; verification result and evidence; residual limitation; actual contributor; follow-up date.', '', 'Historical companion: ERRORS_AND_CORRECTIONS_JOURNAL.md. General timeline: PROJECT_JOURNAL.md. Training events: TRAINING_JOURNAL.txt. This journal is an updated consolidated view and preserves those originals.']
text='\n'.join(md)+'\n'
(ROOT/'COMPLETE_PROBLEMS_AND_SOLUTIONS_JOURNAL.md').write_text(text,encoding='utf-8')
(OUT/'Carelane_Problems_and_Solutions_Journal.txt').write_text(text,encoding='utf-8')
(OUT/'Carelane_Problems_and_Solutions_Journal.json').write_text(json.dumps(records,indent=2),encoding='utf-8')

styles=getSampleStyleSheet()
styles['BodyText'].fontSize=9.5
styles['BodyText'].leading=13
styles['Heading2'].textColor=colors.HexColor('#17645B')
styles['Heading2'].fontSize=14
styles['Title'].textColor=colors.HexColor('#133F3B')
story=[]
def p(text,style='BodyText'):
    return Paragraph(escape(text),styles[style])
story += [p('Carelane','Title'),p('Problems and Solutions Journal','Title'),Spacer(1,16),p('Team: Pranshu Sharma, Shashwat, Mayank'),p('Compiled 17 November 2026 | 26 documented entries'),Spacer(1,15),p('Scope and evidence','Heading2'),p(intro),Spacer(1,12),p('How to read this journal','Heading2'),p('Resolved means the recorded correction has supporting evidence. Mitigated means a limitation remains. Open means no completed correction is established. Configuration requests and preventive work are not presented as observed crashes.'),Spacer(1,12),p('Coverage','Heading2'),p('Environment and downloads; dataset preparation; model errors and tuning; dashboard and reports; authentication; appointment consistency; shared interfaces; Android and Windows builds; lab delivery; outstanding validation.'),PageBreak()]
story += [p('Problem register','Title')]
for r in records:
    story += [KeepTogether([p(f'{r["id"]}  {r["title"]}'), p('Status: '+r['status']), Spacer(1,5)])]
story.append(PageBreak())
for index,r in enumerate(records):
    block=[p(f'{r["id"]} - {r["title"]}','Heading2'),p(f'{r["date"]} | {r["category"]}'),p('Status: '+r['status']),Spacer(1,7)]
    for label,key in [('Problem and cause','problem_and_cause'),('Solution / next action','solution_or_next_action'),('Verification and evidence','evidence_and_verification'),('Lesson learned','lesson')]:
        block.append(Paragraph('<b>'+label+':</b> '+escape(r[key]),styles['BodyText']))
        block.append(Spacer(1,5))
    story += [KeepTogether(block),Spacer(1,12)]
story += [PageBreak(),p('Evidence and future updates','Title'),p(md[-5]),Spacer(1,12),p(md[-3]),Spacer(1,12),p(md[-1])]
def footer(c,doc):
    c.setFont('Helvetica',8)
    c.setFillColor(colors.HexColor('#536C68'))
    c.drawString(44,25,'Carelane | Problems and Solutions | 17 November 2026')
    c.drawRightString(A4[0]-44,25,str(doc.page))
pdf=OUT/'Carelane_Problems_and_Solutions_Journal.pdf'
SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=42,bottomMargin=44,title='Carelane Problems and Solutions Journal',author='Carelane project documentation').build(story,onFirstPage=footer,onLaterPages=footer)
dest=LAB/'06_Journals_and_History'
dest.mkdir(parents=True,exist_ok=True)
for path in [pdf,OUT/'Carelane_Problems_and_Solutions_Journal.txt',OUT/'Carelane_Problems_and_Solutions_Journal.json',ROOT/'COMPLETE_PROBLEMS_AND_SOLUTIONS_JOURNAL.md']:
    shutil.copy2(path,dest/path.name)
manifest=LAB/'CONTENTS_MANIFEST.json'
data=json.loads(manifest.read_text())
for path in [dest/pdf.name,dest/'Carelane_Problems_and_Solutions_Journal.txt',dest/'Carelane_Problems_and_Solutions_Journal.json',dest/'COMPLETE_PROBLEMS_AND_SOLUTIONS_JOURNAL.md']:
    rel=path.relative_to(LAB).as_posix()
    data['files']=[item for item in data['files'] if item['path']!=rel]
    data['files'].append(dict(path=rel,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
manifest.write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({'entries':len(records),'pdf':str(pdf),'desktop_pdf':str(dest/pdf.name)}))
