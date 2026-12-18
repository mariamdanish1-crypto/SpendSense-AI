
from utils.translations import CATEGORY_TRANSLATIONS


def display_category(category, language, category_ar=None):
    """
    Display a canonical English category in the selected language.
    Database values remain in English.
    """
    translations = CATEGORY_TRANSLATIONS.get(
        language,
        CATEGORY_TRANSLATIONS["English"]
    )

    return translations.get(category, category)


def category_from_display(category, categories, category_ar=None):
    """
    Convert a translated category label back to its
    canonical English database value.
    """
    if category in categories:
        return category

    for language_translations in CATEGORY_TRANSLATIONS.values():
        for english, translated in language_translations.items():
            if category == translated:
                return english

    return "Other"


def get_display_categories(categories, language, category_ar=None):
    """
    Return category labels in the selected language.
    """
    return [
        display_category(category, language)
        for category in categories
    ]
