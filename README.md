# Crop Disease Advisor

> Project #56 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

Pick a crop, tick the symptoms you can see, and get a ranked shortlist of likely
problems with practical actions. Built for smallholder fields where a lab test is
not the first option.

## Features

- 12 problems across tomato, maize, potato, bean and cabbage
- Symptom checklist with a transparent match percentage
- Ranked results with what else to look for
- Immediate, organic and prevention actions for every problem
- Unknown or missing input handled with clear errors
- Optional vision review with an OpenAI-compatible model when a key is set
- Web UI plus JSON API

This is a decision aid, not a lab diagnosis. For severe or spreading outbreaks,
contact your local agricultural extension officer.

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## API

`POST /api/diagnose`

```json
{
  "crop": "tomato",
  "symptoms": ["leaf_spots", "yellow_leaves", "brown_spots"]
}
```

Response contains `matches` (ranked, each with `score`, `also_look_for` and
`actions`), `symptoms_checked`, and `advice`.

`GET /api/options` lists crops and symptom keys for building a client.

`POST /api/vision` accepts `{crop, image_base64}` and returns a model description
only when `OPENAI_API_KEY` is set; otherwise it returns `503` with a clear message.

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `advisor.py` | Problem dataset and scoring |
| `app.py` | Flask routes |
| `templates/index.html` | Checklist UI |
| `test_advisor.py` | Tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 3: AI-Powered.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/crop-disease-advisor)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t crop-disease-advisor .
docker run -p 8000:8000 -e PORT=8000 crop-disease-advisor
```
