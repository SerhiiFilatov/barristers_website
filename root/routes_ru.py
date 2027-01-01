"""Російськомовна версія сайту: всі сторінки доступні за префіксом /ru."""
from flask import Blueprint, render_template, request, url_for, abort

from root import app, db
from root.models import Article
from root.routes import process_application

ru_bp = Blueprint("ru", __name__, url_prefix="/ru")

SITE_BASE = "https://advokat-filatov.help"


@ru_bp.route("/")
def main():
    articles = db.session.scalars(db.select(Article).order_by(Article.id.desc())).unique().all()
    return render_template("ru/main_page.html", articles=articles)


@ru_bp.route("/about")
def about_us():
    return render_template("ru/about_us.html")


@ru_bp.route("/practise")
def practise():
    return render_template("ru/_all_practise.html")


@ru_bp.route("/criminal-defense")
def criminal_defense():
    return render_template("ru/advokat_criminal_defense_ru.html")


@ru_bp.route("/advokat-dtp")
def advokat_dtp():
    return render_template("ru/advokat_dtp_ru.html")

@ru_bp.route("/property-disputes")
def property_disputes():
    return render_template("ru/advokat_property_disputes.html")

@ru_bp.route("/advokat-na-dopyt")
def advokat_dopyt():
    return render_template("ru/advokat_dopyt_ru.html")

@ru_bp.route("/advokat-na-obshuk")
def advokat_obshuk():
    return render_template("ru/advokat_obshuk_ru.html")

@ru_bp.route("/advokat-pry-zatrymanni")
def advokat_zatrymannya():
    return render_template("ru/advokat_zatrymannya_ru.html")

@ru_bp.route("/publications")
def publications():
    page = request.args.get("page", 1, type=int)
    pagination = db.paginate(
        db.select(Article).order_by(Article.id.desc()),
        page=page,
        per_page=6,
        error_out=False,
    )
    return render_template("ru/publications.html", pagination=pagination)


@ru_bp.route("/article/<int:article_id>")
def article_detail(article_id):
    article = db.session.get(Article, article_id)
    if not article:
        abort(404)
    return render_template("ru/article_detail.html", article=article)


@ru_bp.route("/application_form", methods=["GET", "POST"])
def appl():
    return process_application("ru")

@ru_bp.route("/prices")
def prices():
    return render_template("ru/prices_ru.html")

@ru_bp.app_context_processor
def language_links():
    """Адреси «парної» сторінки в іншій мові, canonical і посилання для перемикача мови.

    alt_urls / canonical_url — «чисті» адреси (без utm та інших параметрів,
    лише page для пагінації). lang_switch_url зберігає всі параметри.
    Для сторінок без перекладу (адмінка, файли, 404) повертає порожній словник.
    """
    endpoint = request.endpoint
    if not endpoint or endpoint == "static":
        return {}

    if endpoint.startswith("ru."):
        uk_endpoint, ru_endpoint = endpoint[3:], endpoint
    else:
        uk_endpoint, ru_endpoint = endpoint, "ru." + endpoint

    if uk_endpoint not in app.view_functions or ru_endpoint not in app.view_functions:
        return {}

    view_args = dict(request.view_args or {})

    # Для hreflang і canonical: тільки значущий параметр пагінації
    seo_values = dict(view_args)
    page = request.args.get("page", type=int)
    if page and page > 1:
        seo_values["page"] = page

    uk_seo = SITE_BASE + url_for(uk_endpoint, **seo_values)
    ru_seo = SITE_BASE + url_for(ru_endpoint, **seo_values)

    # Для кнопки зміни мови зберігаємо всі параметри, як і раніше
    full_values = dict(view_args)
    full_values.update(request.args.to_dict())
    uk_path = url_for(uk_endpoint, **full_values)
    ru_path = url_for(ru_endpoint, **full_values)

    is_ru = endpoint.startswith("ru.")
    return {
        "alt_urls": {"uk": uk_seo, "ru": ru_seo},
        "canonical_url": ru_seo if is_ru else uk_seo,
        "lang_switch_url": uk_path if is_ru else ru_path,
    }


app.register_blueprint(ru_bp)