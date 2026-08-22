"""
Product & brand configuration.

Edit this file with your real product details and voice. Nothing here is
secret -- API keys and tokens go in `.env`, not here.
"""

PRODUCT = {
    "name": "PawFresh Cleaning Pad",
    "category": "reusable pet cleaning pad",
    "description": (
        "A soft, textured cleaning pad for dogs and cats that lifts dirt, "
        "odor, and buildup from fur and skin. Owners also use it as part of "
        "a routine for soothing and cleaning irritated or infected skin "
        "spots between vet visits."
    ),
    "key_benefits": [
        "Gently cleans paws, coat, and skin folds after walks or accidents",
        "Helps keep irritated or infected skin spots clean between vet visits",
        "Reusable and washable -- no disposable wipes needed",
        "Gentle enough for daily use, even on sensitive-skin pets",
        "Fast: most pets tolerate it calmly, some even seem to enjoy it",
    ],
    "call_to_action": "Shop now -- link in bio.",
    "hashtags": [
        "#PetCare", "#DogCare", "#CatCare", "#PetCleaning",
        "#HealthyPetSkin", "#PawFreshPad", "#PetParents",
    ],
    "brand_voice": (
        "Warm, upbeat, a little playful. Speaks like a fellow pet owner, "
        "not a corporate brand. Never makes medical claims (no 'cures', "
        "'treats', or 'heals' -- use 'helps keep clean', 'supports', "
        "'part of a skin-care routine' instead)."
    ),
}

# Facebook Graph API version used for posting.
FB_GRAPH_API_VERSION = "v21.0"

# OpenRouter model used for caption generation. See https://openrouter.ai/models
# for available model ids.
OPENROUTER_MODEL = "openai/gpt-4o-mini"

# How many of the most recent captions to show Claude so it avoids repeating
# itself.
RECENT_CAPTIONS_CONTEXT = 6
