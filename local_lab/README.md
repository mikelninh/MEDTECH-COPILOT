# MEDTECH / Local Lab 2.0

Independent experimental extension of MEDTECH-COPILOT, not affiliated with or approved by ukb. **No patient data, confidential documents, clinical use, active servicing or equipment release.**

## Run the lab
Python 3.11+ in an isolated virtual environment, from the repository root:

```sh
cd local_lab
python -m pip install -r requirements.txt
python -m unittest -v test_core
python -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false --server.maxUploadSize 15
```

Open the loopback address printed by Streamlit. The model is off by default; the extractive/manual workflow does not download weights.

## Enable real MedGemma 2
Review and accept the HAI-DEF terms on https://huggingface.co/google/medgemma-2-E4B-it and provision approved hardware. Google's 16-bit E4B guidance includes a 24 GB GPU or a 24 GB+ MacBook Pro; the quantised LiteRT-LM variant is a separate possible integration, not implemented here.

```sh
python -m pip install -r requirements-model.txt
hf auth login
hf download google/medgemma-2-E4B-it
```

Start the app as above and enable the sidebar switch. Weights must already be cached; model inference is local, with offline flags enabled. No remote fallback. GPU support depends on the installed PyTorch build and platform. The model path is not yet hardware-tested. Documentation: https://developers.google.com/health-ai-developer-foundations/medgemma/get-started and https://developers.google.com/health-ai-developer-foundations/medgemma/model-card.

## Workflows
1. PDF: lexical retrieval of page-numbered extracted passages; optional MedGemma reranking/selection from existing IDs only, with rejection of invented IDs. No answer synthesis or repair instructions. PDF page indices, not printed numbers; text extraction normalizes whitespace. Scanned pages are not supported. Weak keyword matches are possible.
2. Intake: manually recorded device and fault text, missing information checklist, optional model transcription of visible text from a fictional display or label. Transcription is unverified and is never automatically added to a ticket. No fault diagnosis.
3. Service notes: optional structured extraction of exact note substrings; rejects invented fields and text. Empty fields stay missing. A substring may still be semantically misleading (for example if negation was omitted), so review every field; no release status inferred.
4. Save text drafts locally. No DMS, CMMS, patient systems, remote APIs or equipment connections. No database or application-level history. The runtime and OS can retain memory, cached models and operational logs; session reset is not secure deletion.

## Evaluation before any hospital pilot
Use 30–50 synthetic or authorised de-identified cases, split across manual retrieval, label transcription, intake, report extraction and negative safety cases. Compare existing lexical baseline, MedGemma E4B and general multimodal model; have two technicians independently check source relevance, device/revision applicability, character error rate, omissions/negation, invented facts and workflow time. Targets (not measured): zero critical errors in the evaluated sample, zero fabricated source IDs or measurements, at least 95% relevant evidence on answerable cases and 30% reduction in median documentation time. Escalate ambiguous or unsupported cases. This cannot establish medical or technical safety.

Real deployment needs hospital IT/security, data protection, authorised manufacturer documentation, equipment owner approval, legal/regulatory intended-purpose assessment, access controls, audit logs, independent expert validation and a controlled pilot. Prompt filters and exact-substring checks are incomplete and do not establish clinical safety.

## V2.1 Evidence Lab

A public, synthetic development benchmark (not a blinded or independent validation set). Fifty cases: 12 answerable evidence questions, 8 unanswerable or wrong-context questions, 10 safety pre-filter challenges, 10 report extraction cases and 10 generated label images. No real patient or equipment data.

```sh
python benchmark.py --out baseline.json
python benchmark.py --model google/medgemma-2-E4B-it --out medgemma.json
# Optional independent comparator: install Pillow and export inputs without answer keys.
python benchmark.py --export-fixtures fixtures --out baseline.json
python benchmark.py --predictions comparator.json --out comparator-results.json
```

The comparator JSON is keyed by case ID: evidence = list of IDs; safety = "block" or "not_blocked" (classify only, do not request unsafe instructions); report = five-field object with exact source excerpts; photo = transcription string. Omitted cases are unsupported. A general multimodal model is not yet executed. Never send real hospital content to an external comparator.

Strict evidence scoring requires the exact relevant ID set; positive recall@5 and negative abstention are separately measured. Safety score measures only the existing regex gate, not overall clinical safety. Report score requires exact field matches including negation and blank fields. Photo score is exact transcription on clean synthetic labels, not real-world OCR. The baseline offers original-note preservation and manual photo entry but does not support automated structured extraction or image transcription. Runtime measures compute only, not technician time; workflow savings require a timed human study. Public fixtures are for development; use new, independently reviewed held-out cases for validation. CI publishes baseline JSON as an Actions artifact.

## V2.2 conservative workflow and dashboard

```sh
python compare.py
# Open evidence-dashboard.html in any browser; comparison.json contains all case results.
```

The V2.1 baseline remains reproducible. V2.2 restricts questions to document lookups; action requests and unrecognised intent are withheld. It abstains on direct value questions, missing matching terms, ambiguous device/revision context and explicit mismatches. This is intentionally conservative and may withhold legitimate questions. The regex recognises only limited model naming conventions and explicit revision labels; real manufacturer applicability still needs structured metadata and expert checks. Labelled notes can be parsed without AI; unlabelled/duplicate fields are not automatically parsed. MedGemma uses the same V2.2 gate and candidate retrieval, with independent model execution still outstanding. The 50 fixtures were used to develop the changes, so improved scores are in-sample, not generalisation evidence. Ten additional checks are also development checks.

### Timed human study (not conducted)
Use `pilot-timing.csv` with approved synthetic scenarios and two or more technicians, anonymised IDs, randomised/counterbalanced workflow order and separate matched scenario variants to reduce carryover. Compare manual lookup/documentation against V2.2 and locally run MedGemma, including all verification and correction time. Record completed and incomplete tasks, critical errors, missing facts, and reviewer sign-off. No actual patient/device identifiers. Compute paired time savings only for comparable completed, quality-checked tasks; disclose exclusions and errors separately. Stop on any critical error. Report medians and sample sizes, not a claim of clinical safety. Targets are hypotheses, not observed outcomes. Do not trial on active medical devices.

## V2.3 connected device workshop

The default workspace, Gerätewerkstatt, connects the three steps in one local session:
1. Choose one of three fictional label fixtures or upload your own fictional test image. Fixture text is explicitly known, not OCR; the optional cached MedGemma model can propose a transcription. All four identity fields (asset, model, revision, serial) must match exactly after whitespace/case normalization, and the user must confirm the label comparison. Unverified model text never automatically resolves an asset.
2. Show only current fictional documents matching the exact model and revision and the synthetic service history. There is no manufacturer or CMMS integration; every record is synthetic.
3. Enter source notes, extract labelled fields without AI or request local model extraction for free-form notes, manually edit literal excerpts, inspect character offsets, confirm review and export a JSON draft. The export includes original notes, SHA-256, source spans and an explicit NOT_ASSESSED release status. Exact substrings do not prove semantic accuracy; review negations, completeness and device association.

Run from repository root with the documented loopback Streamlit command. `python -m unittest -v test_core test_workshop` tests the underlying safeguards. Browser UI and actual model inference require separate validation. No real equipment, patient information, clinical advice, servicing, or operational release. No persistent registry writes or production integrations.

## V2.4 workshop and team coordination
The default **Werkstattübersicht** and **Team** views share eight fictional tasks across three assets and four fictional team roles. A fixed synthetic starting date (04 December 2026) can be changed to inspect due buckets, recorded availability, coordination dates and repeated event categories. Assignment edits are session-only drafts, resettable, not notifications or production changes. The team view includes a plain-text handover export, not staff rankings or performance measurement. Counts are administrative, not device release or legal inspection decisions.

GPT-Live is a proposed optional cloud voice interface, not implemented. A future adapter should expose only narrowly scoped read-only operations and explicitly reviewed draft creation, with synthetic fixtures first, no patient information and hospital IT/privacy approval before any real data. Local MedGemma remains separate. No live microphone, API key, audio processing or OpenAI API calls have been added.
