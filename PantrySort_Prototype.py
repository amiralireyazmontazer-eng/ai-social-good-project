"""PantrySort classroom prototype.

This script mirrors the Colab notebook. DEMO_MODE keeps the project reproducible
without an API key; set it to False in Colab after adding GEMINI_API_KEY.
"""
import json
import os
from datetime import datetime

DEMO_MODE = True

SCHEMA = {
    "type": "object",
    "required": ["items", "overall_review_status"],
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["item_category", "package_condition", "expiration_visible", "confidence", "review_status"],
                "properties": {
                    "item_category": {"type": "string"},
                    "package_condition": {"type": "string", "enum": ["intact", "unclear", "damaged"]},
                    "expiration_visible": {"type": "string", "enum": ["yes", "no", "unclear"]},
                    "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
                    "review_status": {"type": "string", "enum": ["ACCEPT_DRAFT", "HUMAN_REVIEW"]},
                },
            },
        },
        "overall_review_status": {"type": "string", "enum": ["ACCEPT_DRAFT", "HUMAN_REVIEW"]},
    },
}

SYSTEM_INSTRUCTION = """You are an intake assistant for a campus food pantry. Use only visible evidence.
Return the requested JSON object. Do not infer an expiration date or food safety from appearance.
Set HUMAN_REVIEW when expiration_visible is no or unclear, package_condition is unclear or damaged,
or confidence is low. The volunteer makes the final acceptance decision."""

DEMO_OUTPUT = {
    "items": [
        {"item_category": "cereal", "package_condition": "intact", "expiration_visible": "unclear", "confidence": "high", "review_status": "HUMAN_REVIEW"},
        {"item_category": "canned beans", "package_condition": "intact", "expiration_visible": "unclear", "confidence": "high", "review_status": "HUMAN_REVIEW"},
        {"item_category": "pasta", "package_condition": "intact", "expiration_visible": "unclear", "confidence": "high", "review_status": "HUMAN_REVIEW"},
    ],
    "overall_review_status": "HUMAN_REVIEW",
}

EDGE_OUTPUT = {
    "items": [{"item_category": "canned food", "package_condition": "unclear", "expiration_visible": "unclear", "confidence": "low", "review_status": "HUMAN_REVIEW"}],
    "overall_review_status": "HUMAN_REVIEW",
}

def call_model(image_path, user_prompt):
    if DEMO_MODE:
        return DEMO_OUTPUT
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    with open(image_path, "rb") as f:
        image_bytes = f.read()
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[types.Part.from_bytes(data=image_bytes, mime_type="image/png"), user_prompt],
        config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION, response_mime_type="application/json", response_schema=SCHEMA),
    )
    return json.loads(response.text)

def validate_and_route(record):
    try:
        from jsonschema import validate
        validate(record, SCHEMA)
    except ImportError:
        assert set(record) >= {"items", "overall_review_status"}
    for item in record["items"]:
        if item["expiration_visible"] != "yes" or item["package_condition"] != "intact" or item["confidence"] == "low":
            item["review_status"] = "HUMAN_REVIEW"
    record["overall_review_status"] = "HUMAN_REVIEW" if any(i["review_status"] == "HUMAN_REVIEW" for i in record["items"]) else "ACCEPT_DRAFT"
    return record

if __name__ == "__main__":
    result = validate_and_route(call_model("synthetic_donation_photo.png", "Extract visible donation items."))
    print(json.dumps(result, indent=2))
    print({"queue_id": "PS-2026-001", "created_at": datetime.utcnow().isoformat() + "Z", "status": result["overall_review_status"]})
