"""
Daily content themes.

Each theme is one "angle" for a post. The generator rotates through this
list so consecutive days don't feel repetitive.
"""

THEMES = [
    {
        "id": "happy_pet_using_pad",
        "label": "Happy pet enjoying the product",
        "brief": (
            "Describe a joyful, relatable moment of a dog or cat being "
            "cleaned with the pad and clearly loving (or at least happily "
            "tolerating) it -- wagging tail, relaxed body language, "
            "post-walk or post-play cleanup. Warm and funny tone."
        ),
    },
    {
        "id": "owner_testimonial_skin",
        "label": "Owner testimonial: irritated/infected skin",
        "brief": (
            "Write as if quoting or paraphrasing a real pet owner "
            "describing how the pad became part of their routine for "
            "keeping a dog or cat's irritated or infected skin spot clean "
            "between vet visits. Empathetic, relatable, no medical claims "
            "-- frame it as 'keeping it clean' and 'part of the routine', "
            "never 'cures' or 'treats'. Encourage still seeing a vet for "
            "real skin issues."
        ),
    },
    {
        "id": "before_after_cleaning",
        "label": "Before/after cleaning moment",
        "brief": (
            "Paint a vivid before-and-after picture in words: a muddy, "
            "smelly, or grimy pet transformed after a quick wipe-down with "
            "the pad. Satisfying, visual, shareable tone."
        ),
    },
    {
        "id": "convenience_on_the_go",
        "label": "Convenience / on-the-go use",
        "brief": (
            "Highlight how easy the pad is to keep in the car, bag, or by "
            "the door for quick cleanups after walks, the dog park, or "
            "travel. Practical, time-saving, busy-pet-parent tone."
        ),
    },
    {
        "id": "vet_style_tip",
        "label": "Gentle pet skin-care tip",
        "brief": (
            "Share a short, credible-sounding (but not medical-advice) "
            "everyday tip about keeping a pet's skin and coat clean and "
            "healthy, naturally leading into how the pad fits into that "
            "routine. Helpful, informative tone -- not preachy."
        ),
    },
    {
        "id": "multi_pet_household",
        "label": "Multi-pet household",
        "brief": (
            "Speak to owners with more than one dog or cat -- the pad as a "
            "simple shared tool that keeps every pet in the house clean "
            "without extra hassle. Relatable chaos-of-multiple-pets humor "
            "welcome."
        ),
    },
    {
        "id": "sensitive_skin_reassurance",
        "label": "Gentle on sensitive skin",
        "brief": (
            "Reassure owners of pets with sensitive or reactive skin that "
            "the pad is gentle enough for regular use. Calm, trustworthy "
            "tone, acknowledging the worry owners feel about their pet's "
            "comfort."
        ),
    },
]


def theme_by_id(theme_id):
    for theme in THEMES:
        if theme["id"] == theme_id:
            return theme
    raise KeyError(f"Unknown theme id: {theme_id!r}")
