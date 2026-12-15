
def display_category(category, language, category_ar):
    if language == "Arabic":
        return category_ar.get(category, category)
    return category


def category_from_display(category, categories, category_ar):
    if category in categories:
        return category

    for english, arabic in category_ar.items():
        if category == arabic:
            return english

    return "Other"


def get_display_categories(categories, language, category_ar):
    return [
        display_category(category, language, category_ar)
        for category in categories
    ]
