# ThreatScan AI

Checks **emails, SMS, WhatsApp messages, links and QR codes** for scams and phishing. It gives a risk score from 0 to 100 and explains the reasons in plain language. It understands English, Hindi, Gujarati and Hinglish.

![A bank scam SMS scored 100 out of 100, with the reasons](docs/screenshots/client_evidence_breakdown.png)

## Demo logins

| Role | Email | Password |
|---|---|---|
| Admin | `admin@threatscan.test` | `Admin@123` |
| User | `user@threatscan.test` | `User@1234` |

These accounts are created on your own computer by `seed_demo.py`. The passwords are public, so never use them on a real website. The script refuses to run when `ENVIRONMENT=production`.

## Run it on Windows

You need Python 3.10 or newer. The first install downloads a lot, because `qreader` needs PyTorch.

**Easy way:** double-click `START_PROJECT.bat`. It installs everything, creates the demo logins and opens http://localhost:5200.

If you already had an older copy of the project, create the demo logins once (see step 3 below).

**By hand**, in Command Prompt:

```bat
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python seed_demo.py
python -m uvicorn app.main:app --host 127.0.0.1 --port 8500
```

Then in a second Command Prompt, from the project folder:

```bat
python frontend\serve_frontend.py
```

Open http://localhost:5200. The admin page is http://localhost:5200/admin and the API docs are http://localhost:8500/docs.

`START_PROJECT.bat` also makes a private `SECRET_KEY` for you. By hand, set your own in `backend\.env`; the backend window shows the command.

On Linux or macOS, use `source .venv/bin/activate` and `cp` instead of `copy`.

### Optional parts

- **AI Copilot:** install [Ollama](https://ollama.com), then run `ollama pull llama3.1`. Everything else works without it.
- **Email codes:** set `SMTP_USER` and `SMTP_PASSWORD` in `backend/.env`. Without them, codes are printed in the backend window.
- **Chrome extension for Gmail:** open `chrome://extensions`, turn on Developer mode, choose "Load unpacked" and pick the `extension` folder.

## How the score works

Points are added up and kept between 5 and 100.

| Part | Points |
|---|---|
| What the message asks for (a code, money, an app install) and the pressure in it | up to 90 |
| Sender problems: SPF or DMARC failed, replies go to another domain | 25 each, at most 50 |
| Fake brand name in the link | 35 |
| Website name made of bait words, such as `bank-login` | 40 |
| Website registered less than 14 days ago | 35 |
| Link text shows a different website | 30 |
| Risky ending such as `.xyz` or `.top` | 20 |
| Link shortener | 15 |
| Suspicious message together with a link to an unknown website | 15 or 25 |
| XGBoost link model | 31 to 45 if it warns, otherwise at most -5 |

| Level | Score |
|---|---|
| Low | under 35 |
| Medium | 35 to 64 |
| High | 65 to 84 |
| Critical | 85 and above |

The message part is a set of rules (`message_signals.py`), not a trained language model. The link part is a trained XGBoost model, and SHAP values pick the clues it names. The domain age comes from the public RDAP service. If there is no answer, the app shows "Unknown".

## How accurate is it?

The link model was trained on 7,658 real links and tested on 3,772 others, half of them phishing ([pirocheto/phishing-url](https://huggingface.co/datasets/pirocheto/phishing-url)).

| Test | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| **Test links** | **90.4%** | 89.6% | 91.4% | 90.5% |
| **Websites never seen in training** | **85.8%** | 86.6% | 84.7% | 85.7% |
| Logistic Regression, for comparison | 83.3% | 85.3% | 80.5% | 82.8% |

The second row is the fairer guide to real use, because scammers keep making new websites.

The whole app is more careful than the model alone. On the same 3,772 links it rates 80% of phishing links Medium or higher, and wrongly does so for 4% of safe links.

Training and the live app use the same feature code (`url_features.py`), and a test checks that the live app reaches the published score. An earlier version reported 95.5%, but its live app computed the features differently and reached only 66.5%.

![Model scores page](docs/screenshots/client_ml_benchmarks.png)

To train again (no internet needed), run `TRAIN_URL_MODEL.bat` or:

```bat
python ml_training\train_url_model.py
```

## Tests

From the `backend` folder:

```bat
python test_scoring.py
python test_security.py
python test_production_config.py
python test_input_parsing.py
```

With the backend running, `python test_scan.py` and `python test_auth.py` test the live API.

`test_scoring.py` covers the example messages in `Scam_Email_SMS_WhatsApp_Test_Dataset.txt`, QR links, email headers, domain age and the model score.

## Limits

- It can be wrong in both directions. A Low score does not prove that a message is safe.
- The model reads only the text of a link. It does not open the website.
- Scams that use a real service, such as Google Forms, are hard to detect from the link.
- The Gmail extension's small inbox badges use their own simple keyword rules. Open the email and scan it for the full check.
- The report files in `docs/output` and the images in `Documentation` were made with an older version and still show its numbers. Use the numbers on this page.

## Main files

```
backend/app/api/                     API endpoints
backend/app/services/
  url_features.py                    link features, shared by training and the app
  url_engine.py                      link checks and domain age
  url_ml_model.py                    loads and runs the XGBoost model
  message_signals.py                 what a message asks for, in four languages
  text_classifier.py                 names the type of scam
  email_parser.py                    SPF, DMARC and sender checks
  qr_decoder.py                      reads QR images
  ml_fusion.py                       adds up the score and writes the reasons
backend/seed_demo.py                 demo logins and example scans
frontend/src/                        React website (frontend/dist is the built copy)
extension/                           Chrome extension for Gmail
ml_training/train_url_model.py       trains and tests the model
dataset/                             training data
sample_qr_codes/                     QR codes to try
```

Built with FastAPI, SQLAlchemy, SQLite, XGBoost, SHAP, OpenCV, React, TypeScript and Tailwind CSS. For production settings, see [SECURITY.md](SECURITY.md).

## Author

**Yash Modi** ([@YashModi2005](https://github.com/YashModi2005)), Capstone Project II (221601907). MIT License.
