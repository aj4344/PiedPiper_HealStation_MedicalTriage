# HealStation AI

HealStation AI is a multilingual (English, Hindi, Marathi) clinical triage prototype that combines voice, text, image and PDF consultation with a separate, deterministic emergency rule engine. It is accompanied by a reproducible analysis of how that rule engine fails across languages.

**Second Place, SciTech Innovation Hackathon 2025, Science and Technology Park, Pune (December 2025).**

[Evaluation](#evaluation) · [Design decisions](#design-decisions) · [Research follow-ups](#research-follow-ups) · [Run locally](#run-locally)

<p align="center"><img src="docs/images/hero.png" width="380" alt="HealStation AI language screen with English, Hindi and Marathi options and an emergency help button"></p>

*A later interface mockup of the same project. The code in this repository is the December 2025 prototype with revised emergency rules, so the running app looks different.*

## Summary

- **System:** a FastAPI backend and React frontend that take a patient's description in three languages and return advice, an urgency level and a specialist suggestion.
- **Failure found:** the hackathon rules caught 10 of 12 test emergencies written in English, but only 1 of the same 12 in Hindi and 2 in Marathi.
- **Revision:** the current rules catch 12, 10 and 7 of those 12. Marathi remains the weakest language, and detailed English descriptions are still missed more often than they are caught.

## How It Works

```mermaid
flowchart TD
    subgraph ai["AI consultation"]
        V[Voice] --> W[Whisper large-v3]
        W --> L[Llama models on Groq]
        X[Text, images, PDF reports] --> L
        L --> O[Advice, urgency and specialist]
        O --> S[Spoken reply]
    end
    subgraph rules["Emergency check, no AI model"]
        T[Typed symptoms or quick buttons] --> K[Keyword rules]
        T --> C[Chest pain, stroke and trauma scores]
        K --> U[Five-level result]
        C --> U
        U --> H[Nearby hospitals]
        U --> M[Family SMS alert]
    end
    S ~~~ T
```

The two paths are decoupled. The AI consultation reads what the patient says or uploads and replies in text and speech. The emergency check uses fixed rules only and rates urgency from 1 (critical) to 5 (self-care). At levels 1 and 2 it advises calling 108, the Indian ambulance number, and can text a family member.

## Screenshots

<p align="center"><img src="docs/images/consultation.png" width="760" alt="Consultation screen with voice recording, a symptom text box and a panel for the doctor's analysis"></p>

*Consultation screen of the hackathon version: patient input on the left, the model's analysis on the right.*

<p align="center"><img src="docs/images/emergency-result.png" width="420" alt="Emergency check result marked Critical, call 108, with cardiac, stroke and trauma scores"></p>

*Emergency check in the hackathon version for "Severe chest pain radiating to left arm, sweating". A matched danger phrase sets the level to Critical although the cardiac score alone is Moderate (4/10). The current rules also return Critical, with a cardiac score of 7/10.*

<p align="center"><img src="docs/images/sms-alert.png" width="320" alt="SMS emergency alert showing patient status Critical, a location link with coordinates hidden, and a recommended hospital"></p>

*Family alert received on a phone during testing, with a placeholder patient name and the coordinates hidden.*

## Evaluation

Both versions of the emergency rules are scored on the same 74 inputs: 12 emergencies written in each of English, Hindi and Marathi, 25 more detailed English emergencies, and 13 ordinary non-emergencies. An emergency counts as caught at level 1 or 2; an ordinary case counts as wrongly flagged at the same levels.

| Test | Hackathon baseline (Dec 2025) | Revised rules (current) |
|---|---:|---:|
| Same 12 emergencies in English, caught | 10 | 12 |
| Same 12 emergencies in Hindi, caught | 1 | 10 |
| Same 12 emergencies in Marathi, caught | 2 | 7 |
| 25 detailed emergencies in English, caught | 0 | 11 |
| 13 ordinary cases, wrongly flagged | 6 | 0 |

<p align="center"><img src="docs/images/language-gap.png" width="600" alt="Bar chart of emergencies caught out of 12. English rose from 10 to 12, Hindi from 1 to 10, Marathi from 2 to 7"></p>

*Emergencies caught out of 12, by language, before and after the revision.*

**Why the baseline failed.** It searched for exact English-centred phrases as substrings. Hindi and Marathi word order and inflection rarely matched the few listed phrases, and longer English descriptions named signs that were not on any list. Substring matching also ignored negation, so "no chest pain" was flagged. The revision matches whole words, allows short gaps inside a phrase, handles negated and past mentions, and extends the Hindi and Marathi lists.

**How to read this:** the 74 cases are synthetic and have not been independently reviewed by clinicians. They are not a held-out benchmark for the revised rules, because the rules were iterated with these failure modes known. The table shows where the rules fail, not how they would perform on real patients.

Reproduce the table offline from a clone. It needs only `pydantic` and no API key.

```bash
pip install -r evaluation/requirements.txt
python evaluation/run_eval.py
```

The [test cases](evaluation/cases.py), [script](evaluation/run_eval.py), [baseline rules](evaluation/baseline_dec2025) and [per-case results](evaluation/results.json) are all in this repository.

## Design Decisions

- **The emergency rules run apart from the language model.** *Reason:* the check still answers when the AI service is down, and the same input always gives the same result. *Cost:* the two paths do not check each other. ([emergency_classifier.py](emergency_triage/emergency_classifier.py))
- **The more urgent of the keyword and score results wins.** *Reason:* a low score cannot cancel a known danger phrase. *Cost:* the system leans towards over-triage, and it knows only the phrases listed. ([constants.py](emergency_triage/constants.py))
- **The patient picks a language before speaking.** *Reason:* Whisper receives the language and a medical prompt written in it. *Cost:* the choice must be made up front. ([voice_of_the_patient.py](voice_of_the_patient.py))

## Research Follow-Ups

This prototype exposed two limits. Deterministic keyword rules collapse when the language or phrasing changes. Prompting a language model gives no mathematical guarantee against under-triage, and no principled way to decide when to ask a follow-up question. The repositories below take up those questions.

- [`ConformalTriage`](https://github.com/aj4344/ConformalTriage): how often is a high-acuity patient missed, and can that rate be bounded? Distribution-free, finite-sample conformal prediction, Mondrian class-conditional calibration and conformal risk control, tested on real emergency-department records (KTAS).
- [`BayesTriage-PGM`](https://github.com/aj4344/BayesTriage-PGM): which question should be asked next? Information-theoretic active questioning tested on 8,160 real emergency visits (NHAMCS), with exact variable elimination and variational inference compared on a controlled clinical network.
- [`gemma-guardians-HealstationAI`](https://github.com/aj4344/gemma-guardians-HealstationAI): can triage support run without a connection? An offline edge-deployment iteration exploring local models for low-connectivity clinics.

## Run Locally

Requirements: Python 3.11, Node.js 20.19+ or 22.12+, and a Groq API key. On Debian or Ubuntu, install `portaudio19-dev` first.

```bash
pip install -r requirements.txt
cp .env.example .env        # add GROQ_API_KEY, and LOCATIONIQ_API_KEY for doctor search
python api.py               # backend on http://127.0.0.1:8001
```

The API accepts browser requests from the local frontend only. To deploy it elsewhere, list the frontend origins in `CORS_ORIGINS`.

In a second terminal:

```bash
cd frontend
npm install
npm run dev                 # frontend on http://localhost:5173
```

Set `AI_TEXT_MODEL` and `AI_VISION_MODEL` in `.env` to model IDs that Groq currently serves. The emergency check works without them; `python test_emergency_triage.py` exercises it from the command line.

| Part | Used |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React 19, Vite 7 |
| Text and image models | Llama 3.3 70B and Llama 4 Scout 17B on Groq (defaults, since retired) |
| Speech to text | Whisper large-v3 on Groq |
| Text to speech | Edge-TTS, with gTTS as fallback and for Marathi |
| Hospital and doctor search | OpenStreetMap, LocationIQ |
| Family alert | Fast2SMS |

## Scope and Limitations

- This is a research and learning prototype. It is not a medical device and is not for clinical use.
- Groq has retired the original Llama models, so live AI replies require current model IDs in `.env`.
- Ambulance, doctor-profile and insurance modules use demonstration data.
- Text, audio and uploaded files are processed by cloud APIs. Do not enter real patient data.

## Authorship and Licence

Solo project by Abhijeet Joshi, entered in the hackathon as team Pied Piper. Released under the [MIT licence](LICENSE).
