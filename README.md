# PantrySort: Safer Food-Donation Intake for an SJSU Campus Pantry

**Course project:** AI for Social Good, Fall 2026  
**SDG alignment:** UN Sustainable Development Goal 2, Zero Hunger  
**Scope:** A classroom prototype using synthetic reports and a nonidentifying synthetic image

## Problem

A fictional SJSU student volunteer, Mina, receives a mixed donation at the campus pantry during a busy intake shift. Today, the volunteer must inspect each item, decide whether it is shelf-stable, and type a consistent inventory record. The bottleneck is not the existence of information. The information is visible in the image, but it is slow and inconsistent to turn that image into a structured record.

The proposed system helps a volunteer create a draft inventory record from a donation photo. A simpler alternative would be a paper checklist or a fixed lookup table. That alternative is cheaper and more predictable, but it still requires the volunteer to identify every item and type every field. PantrySort is useful only if it reduces repetitive entry while keeping the volunteer responsible for safety and acceptance.

## AI Capability

PantrySort connects two capabilities practiced in the labs:

1. **Image recognition from Lab 3** identifies visible item categories from a synthetic photo.
2. **Structured extraction from Lab 2** converts the model's interpretation into a fixed JSON record with item category, package condition, visible expiration information, confidence, and review status.

These capabilities fit together because image recognition supplies candidate facts, while the schema makes those facts usable by a simulated inventory queue. The model does not determine whether food is safe to distribute. Safety is a human decision supported by a review flag.

## Workflow

```text
Synthetic donation photo
        |
        v
Gemini API: image + instruction + JSON schema
        |
        v
Schema validation and local safety rules
        |
        +--> ACCEPT_DRAFT: volunteer verifies and adds to queue
        |
        +--> HUMAN_REVIEW: volunteer inspects item before any distribution
```

The prototype keeps the image path, schema, validation logic, and queue simulation in Colab. The image and prompt cross the API boundary. Gemini returns structured JSON. Local Python checks required fields, allowed categories, confidence, missing expiration information, and uncertainty words. The downstream actor is a pantry volunteer, who confirms the package and makes the final acceptance decision.

The notebook preserves a normal test and an edge-case test. The normal synthetic image contains unopened cereal, pasta, and canned beans. The model output creates three draft item records. The local process sends them to a human verification queue because image evidence cannot establish food safety.

## Edge Case Test

The team used an elicitation prompt asking the AI to break the design with ambiguous, incomplete, and out-of-scope inputs. The selected failure was an item whose expiration date is hidden and whose package condition is unclear. A confident-looking category alone must not cause automatic acceptance.

The instruction was revised to require:

- `review_status = "HUMAN_REVIEW"` when the expiration date is missing or unreadable;
- `review_status = "HUMAN_REVIEW"` when package condition is not clearly intact;
- `confidence = "low"` when the image does not support a reliable conclusion; and
- no safety or expiration claim based only on appearance.

After the revision, the same edge-case record was routed to `HUMAN_REVIEW` instead of `ACCEPT_DRAFT`. The mitigation adds volunteer time, but that cost is appropriate because the harm from distributing spoiled or damaged food is more serious than the benefit of fully automatic intake.

## Oversight and Tradeoff

Human review occurs after schema validation and before an item enters the accepted inventory queue. Volunteers verify the real package, read the expiration information, inspect damage, and can reject or correct every AI field. The AI supports data entry and triage. It does not replace the pantry's food-safety judgment.

The main tradeoff is speed versus control. AI may reduce repetitive typing, but it can misread labels, overstate confidence, or create a false sense of certainty. Requiring review for low-confidence, missing-date, or unclear-condition cases preserves safety at the cost of additional staff time. A simple form remains the fallback when the API is unavailable.

## Prototype Evidence

- `PantrySort_Prototype.ipynb` contains the prompts, schema, API boundary, preserved demo outputs, validation, queue simulation, edge-case elicitation, and retest.
- `synthetic_donation_photo.png` is a nonidentifying synthetic image used only for classroom demonstration.
- `PantrySort_Presentation.pptx` contains the 5-slide presentation for a four-minute talk.

## Reproduction

1. Open the notebook in Google Colab.
2. Add `GEMINI_API_KEY` through Colab Secrets only if running the live API path. Never paste the key into the notebook or commit it.
3. Run the cells from top to bottom. The default `DEMO_MODE = True` reproduces the preserved classroom outputs without requiring a key. Set it to `False` to call Gemini.
4. Review the generated JSON and the final queue before sharing screenshots or committing results.

The live path uses the Gemini API only for synthetic, nonidentifying content. The notebook does not send personal information, confidential data, or real food-bank records.

## Generative AI Assistance

Generative AI helped draft the initial project idea, schema, prompt wording, edge-case elicitation prompt, README, and presentation copy. The design was changed by adding explicit human-review triggers, a local validation step, a fallback queue, and a test that treats missing dates and unclear package condition as unsafe for automatic acceptance. The team checked the design against the assignment rubric and preserved the model-facing prompts and outputs in the notebook.

