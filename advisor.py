"""Crop problem dataset and symptom matching.

Project #56 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import base64
import json
import os
import urllib.request

CROPS = ["tomato", "maize", "potato", "bean", "cabbage"]

SYMPTOMS = {
    "leaf_spots": "Spots on leaves",
    "brown_spots": "Brown or dark spots",
    "yellow_leaves": "Yellowing leaves",
    "wilting": "Wilting or drooping",
    "white_powder": "White powder or fuzzy growth",
    "holes_in_leaves": "Holes chewed in leaves",
    "curling_leaves": "Curling or distorted leaves",
    "stunted_growth": "Stunted growth",
    "fruit_rot": "Rotting fruit or pods",
    "insects_visible": "Visible insects",
    "dark_stems": "Dark or black stems",
    "mosaic_pattern": "Mosaic or mottled pattern",
}

PROBLEMS = [
    {
        "id": "tomato-early-blight",
        "crop": "tomato",
        "name": "Early blight",
        "cause": "Fungus (Alternaria solani)",
        "symptoms": ["leaf_spots", "brown_spots", "yellow_leaves"],
        "signs": "Brown spots with concentric rings, usually on lower leaves first.",
        "actions": [
            "Remove and destroy affected lower leaves; do not compost them.",
            "Water at the soil line and keep foliage dry.",
            "Apply a copper-based fungicide if the weather stays humid.",
        ],
        "prevention": "Rotate away from tomato and potato for two seasons and mulch to stop soil splash.",
    },
    {
        "id": "tomato-late-blight",
        "crop": "tomato",
        "name": "Late blight",
        "cause": "Water mould (Phytophthora infestans)",
        "symptoms": ["leaf_spots", "dark_stems", "white_powder", "fruit_rot"],
        "signs": "Large greasy grey-green patches with white fuzzy growth in cool wet weather.",
        "actions": [
            "Remove infected plants immediately; this spreads fast.",
            "Avoid overhead irrigation and improve airflow.",
            "Use a protectant fungicide on nearby healthy plants.",
        ],
        "prevention": "Plant certified seed, space plants well, and watch forecasts during cool wet spells.",
    },
    {
        "id": "tomato-blossom-end-rot",
        "crop": "tomato",
        "name": "Blossom end rot",
        "cause": "Calcium uptake problem linked to uneven watering",
        "symptoms": ["fruit_rot", "brown_spots"],
        "signs": "Dark sunken patch at the bottom of the fruit while leaves look healthy.",
        "actions": [
            "Water deeply and evenly; mulch to hold moisture.",
            "Remove badly affected fruit so the plant stops investing in it.",
            "Avoid excess nitrogen fertiliser.",
        ],
        "prevention": "Keep soil moisture stable and test soil calcium before adding lime.",
    },
    {
        "id": "maize-fall-armyworm",
        "crop": "maize",
        "name": "Fall armyworm",
        "cause": "Insect larvae (Spodoptera frugiperda)",
        "symptoms": ["holes_in_leaves", "insects_visible", "yellow_leaves"],
        "signs": "Ragged holes and moist sawdust-like frass in the whorl.",
        "actions": [
            "Check whorls early morning and handpick larvae on small plots.",
            "Apply a recommended biopesticide or insecticide to the whorl.",
            "Encourage natural enemies and avoid broad-spectrum sprays.",
        ],
        "prevention": "Plant early, scout weekly, and rotate with legumes where possible.",
    },
    {
        "id": "maize-leaf-blight",
        "crop": "maize",
        "name": "Maize leaf blight",
        "cause": "Fungus (Exserohilum turcicum)",
        "symptoms": ["leaf_spots", "brown_spots", "yellow_leaves"],
        "signs": "Long grey-green lesions that turn brown and dry from the leaf tip.",
        "actions": [
            "Remove crop residue after harvest.",
            "Use a resistant hybrid for the next planting.",
            "Apply fungicide only if lesions appear before tasselling.",
        ],
        "prevention": "Rotate crops and avoid dense planting that keeps leaves wet.",
    },
    {
        "id": "potato-late-blight",
        "crop": "potato",
        "name": "Potato late blight",
        "cause": "Water mould (Phytophthora infestans)",
        "symptoms": ["leaf_spots", "dark_stems", "white_powder"],
        "signs": "Dark water-soaked leaf edges with white growth on the underside.",
        "actions": [
            "Destroy infected haulms and do not store affected tubers.",
            "Spray a protectant fungicide before the next wet period.",
            "Harvest in dry weather and cure tubers before storage.",
        ],
        "prevention": "Use certified seed and keep volunteers and cull piles away from the field.",
    },
    {
        "id": "potato-blackleg",
        "crop": "potato",
        "name": "Blackleg",
        "cause": "Bacteria (Pectobacterium species)",
        "symptoms": ["wilting", "dark_stems", "yellow_leaves"],
        "signs": "Slimy black stem base and yellowing that starts on one side.",
        "actions": [
            "Lift and remove affected plants with the tuber.",
            "Do not cut seed from infected tubers.",
            "Improve drainage and let soil dry between irrigations.",
        ],
        "prevention": "Rotate at least three years and store seed in cool, dry conditions.",
    },
    {
        "id": "bean-rust",
        "crop": "bean",
        "name": "Bean rust",
        "cause": "Fungus (Uromyces appendiculatus)",
        "symptoms": ["leaf_spots", "brown_spots", "yellow_leaves"],
        "signs": "Small reddish-brown pustules that rub off as rust-coloured powder.",
        "actions": [
            "Remove heavily infected leaves.",
            "Avoid working in wet plants; spores spread on hands and tools.",
            "Apply sulphur or copper spray if humidity stays high.",
        ],
        "prevention": "Rotate with cereals and plant resistant varieties.",
    },
    {
        "id": "bean-mosaic",
        "crop": "bean",
        "name": "Bean mosaic virus",
        "cause": "Virus spread by aphids and seed",
        "symptoms": ["mosaic_pattern", "curling_leaves", "stunted_growth"],
        "signs": "Light and dark green patches with puckered, downward-curling leaves.",
        "actions": [
            "Remove infected plants; there is no cure once a plant is infected.",
            "Control aphids with soap spray or recommended insecticide.",
            "Do not save seed from affected plants.",
        ],
        "prevention": "Use certified seed and keep weeds that host aphids under control.",
    },
    {
        "id": "cabbage-aphids",
        "crop": "cabbage",
        "name": "Aphid infestation",
        "cause": "Insects (Brevicoryne brassicae)",
        "symptoms": ["insects_visible", "curling_leaves", "stunted_growth"],
        "signs": "Clusters of grey-green insects under leaves with sticky honeydew.",
        "actions": [
            "Spray a strong jet of water under the leaves.",
            "Apply insecticidal soap, repeating after rain.",
            "Remove the most infested outer leaves.",
        ],
        "prevention": "Encourage ladybirds and avoid excess nitrogen that makes soft growth.",
    },
    {
        "id": "cabbage-black-rot",
        "crop": "cabbage",
        "name": "Black rot",
        "cause": "Bacteria (Xanthomonas campestris)",
        "symptoms": ["yellow_leaves", "wilting", "dark_stems"],
        "signs": "V-shaped yellow patches at leaf edges with black veins.",
        "actions": [
            "Remove and destroy affected plants.",
            "Do not save seed from this crop.",
            "Rotate away from brassicas for at least three years.",
        ],
        "prevention": "Use clean seed and avoid overhead watering.",
    },
    {
        "id": "cabbage-whitefly",
        "crop": "cabbage",
        "name": "Whitefly",
        "cause": "Insects (Aleyrodidae)",
        "symptoms": ["insects_visible", "yellow_leaves", "stunted_growth"],
        "signs": "Tiny white insects that fly up when the plant is disturbed.",
        "actions": [
            "Hang yellow sticky traps between plants.",
            "Spray soap solution on the underside of leaves.",
            "Remove weeds that shelter whitefly.",
        ],
        "prevention": "Use row covers on young plants and rotate brassicas.",
    },
]


def diagnose(crop, symptoms, limit=3):
    """Rank problems for a crop by how many of their symptoms are present."""
    crop = (crop or "").strip().lower()
    if crop not in CROPS:
        raise ValueError("Choose a crop: " + ", ".join(CROPS) + ".")
    checked = []
    for item in symptoms or []:
        key = str(item).strip().lower()
        if key and key not in checked:
            checked.append(key)
    if not checked:
        raise ValueError("Tick at least one symptom.")
    unknown = [key for key in checked if key not in SYMPTOMS]
    if unknown:
        raise ValueError("Unknown symptom(s): " + ", ".join(unknown) + ".")

    present = set(checked)
    matches = []
    for problem in PROBLEMS:
        if problem["crop"] != crop:
            continue
        hit = [key for key in problem["symptoms"] if key in present]
        if not hit:
            continue
        score = round(len(hit) / len(problem["symptoms"]) * 100)
        matches.append(
            {
                "id": problem["id"],
                "name": problem["name"],
                "cause": problem["cause"],
                "score": score,
                "matched_symptoms": hit,
                "also_look_for": [key for key in problem["symptoms"] if key not in present],
                "signs": problem["signs"],
                "actions": problem["actions"],
                "prevention": problem["prevention"],
            }
        )

    matches.sort(key=lambda item: (-item["score"], item["name"]))
    advice = "Start with the top match and re-check the field in 3 days."
    if not matches:
        advice = "No dataset match. Photograph the plant and ask your local extension officer."
    return {
        "crop": crop,
        "symptoms_checked": checked,
        "count": len(matches[:limit]),
        "matches": matches[: max(1, int(limit))],
        "advice": advice,
    }


def vision_review(crop, image_base64):
    """Optional vision call. Returns None without a key."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("OPENAI_VISION_MODEL", "gpt-4o-mini")
    prompt = (
        "You are a crop scout. The crop is " + str(crop) + ". Describe visible symptoms, "
        "list two likely problems and two immediate actions. Be concise and say when a "
        "lab or extension officer is needed."
    )
    body = json.dumps(
        {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": "data:image/jpeg;base64," + image_base64},
                        },
                    ],
                }
            ],
            "temperature": 0.2,
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        base + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + api_key},
    )
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return payload["choices"][0]["message"]["content"].strip()
    except Exception:
        return None