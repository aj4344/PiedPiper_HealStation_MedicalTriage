# HealStation AI

A multilingual triage prototype that turns a patient's voice, photos and reports into an urgency level and a specialist suggestion, with a study of where it fails across languages.

**Second Place, national-level SciTech Innovation Hackathon 2025, Science and Technology Park, Pune (December 2025)**

[Paper](https://doi.org/10.64388/IREV9I11-1718336) · [Evaluation](#evaluation) · [Offline version](https://github.com/aj4344/gemma-guardians-HealstationAI)

![Python 3.11](https://img.shields.io/badge/Python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688) ![React 19](https://img.shields.io/badge/React-19-61DAFB) [![MIT licence](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

<p align="center"><img src="docs/images/hero.png" width="380" alt="HealStation AI language screen with English, Hindi and Marathi options and an emergency help button"></p>

*Updated interface design of the same project, April 2026. This repository contains the December 2025 hackathon version.*

## At a glance

- **A complete system in 3 languages:** English, Hindi and Marathi, with voice, text, image and PDF input.
- **Main finding:** written in Hindi, only 1 of 12 test emergencies was caught by the hackathon rules.
- **Improvement:** a revision of the rules raised that to 10 of 12.

## The problem

When someone feels unwell, it is hard to judge how urgent it is and whom to see. It is easier to explain symptoms in your own voice and language. HealStation AI takes that description and suggests what to do next.

## How it works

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

The system has two paths. The AI consultation reads what the patient says or uploads and replies in text and speech. The emergency check is a separate set of rules that rates urgency from 1 (critical) to 5 (self-care). At levels 1 and 2 it can send an SMS to a family member.

## See it working

<p align="center"><img src="docs/images/consultation.png" width="760" alt="Consultation screen with voice recording, a symptom text box and a panel for the doctor's analysis"></p>

*The consultation screen.*

<p align="center"><img src="docs/images/emergency-result.png" width="420" alt="Emergency check result marked Critical, call 108, with cardiac, stroke and trauma scores"></p>

*Result for "Severe chest pain radiating to left arm, sweating". A matched danger phrase sets Critical, even though the cardiac score alone is Moderate.*

<p align="center"><img src="docs/images/sms-alert.png" width="320" alt="SMS emergency alert showing patient status Critical, a location link with coordinates hidden, and a recommended hospital"></p>

*Emergency alert received on a phone during testing, using a sample patient name.*

## Evaluation

I measured the emergency rules on two versions of the code: the hackathon version and a [revision on a separate branch](https://github.com/aj4344/PiedPiper_HealStation_MedicalTriage/tree/aj4344-claude/affectionate-meitner-loof28). An emergency counts as caught at level 1 or 2.

| Test | Hackathon version | Revised rules (branch) |
|---|---|---|
| Same 12 emergencies in English, caught | 10 | 12 |
| Same 12 emergencies in Hindi, caught | 1 | 10 |
| Same 12 emergencies in Marathi, caught | 2 | 7 |
| 25 detailed emergencies in English, caught | 0 | 11 |
| 13 ordinary cases, wrongly flagged | 6 | 0 |

<p align="center"><img src="docs/images/language-gap.png" width="600" alt="Bar chart of emergencies caught out of 12. English rose from 10 to 12, Hindi from 1 to 10, Marathi from 2 to 7"></p>

**Speech recognition**, as reported in my 2026 paper, on 30 spoken sentences per language:

| Language | English | Hindi | Marathi |
|---|---|---|---|
| Character error rate (lower is better) | 3.1% | 5.8% | 9.4% |

**What I learned.** Speech recognition and the emergency rules are separate parts of the system, and both do worst outside English. Fixed keyword lists do not cover how people really describe symptoms. The revision narrows the gap, and Marathi is the next target.

**How to read this.** The test set is small, written with AI help and not reviewed by doctors. It is not a held-out test, because the revised rules may have been written with similar phrases in mind.

**Reproduce the table** from a git clone. No API key is needed.

```bash
pip install -r evaluation/requirements.txt
python evaluation/run_eval.py
```

The [test cases](evaluation/cases.py), the [script](evaluation/run_eval.py) and the [per-case results](evaluation/results.json) are all in this repository.

## Design decisions

- **Emergency rules run apart from the AI.** *Why:* the check still answers when the AI service is down. *Trade-off:* the two paths do not yet check each other. ([emergency_classifier.py](emergency_triage/emergency_classifier.py))
- **The more urgent of two rule results wins.** *Why:* a low score cannot cancel a known danger phrase. *Trade-off:* it leans towards over-flagging, and it knows only the phrases listed. ([constants.py](emergency_triage/constants.py))
- **The patient picks a language before speaking.** *Why:* Whisper gets the language and a medical prompt written in it. *Trade-off:* the choice must be made up front. ([voice_of_the_patient.py](voice_of_the_patient.py))

## Early feedback from doctors

| Doctor | Score |
|---|---|
| Dr. Santosh | 10/10 |
| Dr. Nikita | 8/10 |
| Dr. Ameya | 8.5/10 |

Informal feedback on sample outputs, shared by message. It is not a clinical evaluation.

## Run it locally

You need Python 3.11, Node.js 20.19+ or 22.12+, and a Groq API key. On Debian or Ubuntu, first install `portaudio19-dev`.

```bash
pip install -r requirements.txt
cp .env.example .env        # add GROQ_API_KEY, and LOCATIONIQ_API_KEY for doctor search
python api.py
cd frontend && npm install && npm run dev        # in a second terminal
```

To use current models, set `AI_TEXT_MODEL` and `AI_VISION_MODEL` in `.env`. Open http://localhost:5173.

| Part | Used |
|---|---|
| Backend | Python, FastAPI (19 routes) |
| Frontend | React 19, Vite 7 |
| Images | Llama 4 Scout 17B on Groq |
| Text | Llama 3.3 70B on Groq |
| Speech to text | Whisper large-v3 on Groq |
| Text to speech | Edge-TTS, with gTTS as fallback and for Marathi |
| Hospital search | OpenStreetMap, LocationIQ, Haversine distance |
| Family alert | Fast2SMS |

## Scope

This is the hackathon prototype from December 2025, for learning and research, not for medical use. Groq has since retired both Llama models, so live AI replies need a model update. Ambulance, doctor-profile and insurance details are demonstration data. Text, files and audio go to cloud services, so do not enter real patient data.

## Open questions

- How can a triage system know when it is unsure, and pass the case to a person?
- How should safety be measured fairly across languages with little medical data?
- How much safety is lost when a large cloud model is replaced by a small offline one?

## Paper and citation

A. Joshi and P. D. Adkar, "HealStation AI", IRE Journals, vol. 9, issue 11, May 2026. https://doi.org/10.64388/IREV9I11-1718336

```bibtex
@article{joshi2026healstation,
  author  = {Joshi, A. and Adkar, P. D.},
  title   = {HealStation AI},
  journal = {IRE Journals},
  volume  = {9},
  number  = {11},
  year    = {2026},
  month   = may,
  doi     = {10.64388/IREV9I11-1718336}
}
```

## Related project, team and licence

- A separate [offline version](https://github.com/aj4344/gemma-guardians-HealstationAI) explores the same idea with a local Gemma model.
- Solo project, entered in the hackathon as team Pied Piper.
- Parts of this project were built with AI coding tools.
- [MIT licence](LICENSE).
