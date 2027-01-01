import os
import secrets
import traceback

from datetime import datetime
from functools import wraps
from flask import render_template, redirect, url_for, flash, request, session, Response
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from flask import send_file, abort
from xml.sax.saxutils import escape

from root import app, db
from root.forms import ApplicationForm, DeleteForm, ArticleForm
from root.models import CustomerOrder, UploadedFile, ArticleType, Article, UploadedImg


UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx', 'rtf', 'xls', 'xlsx', "svg"}
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def main():
    articles = db.session.scalars(db.select(Article).order_by(Article.id.desc())).unique().all()
    return render_template('main_page.html', articles=articles)

def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)
    return wrapped

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        password = request.form.get("password", "")
        if ADMIN_PASSWORD and secrets.compare_digest(password, ADMIN_PASSWORD):
            session["is_admin"] = True
            return redirect(request.args.get("next") or url_for("admin_orders"))
        error = "Невірний пароль"
    return render_template("admin_login.html", error=error)

@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("admin_login"))

@app.route("/admin/articles/new", methods=["GET", "POST"])
@admin_required
def admin_article_create():
    form = ArticleForm()

    if form.validate_on_submit():
        # 1. Створюємо статтю
        new_article = Article(
            title=form.title.data,
            description=form.description.data,
            article_type=ArticleType[form.article_type.data]
        )

        db.session.add(new_article)
        db.session.commit()

        # 2. Перевіряємо завантажений файл
        file = form.image.data

        print("=== ARTICLE IMAGE DEBUG ===")
        print("file:", file)
        print("filename:", file.filename if file else None)

        if file and file.filename:
            filename = secure_filename(file.filename)

            print("secure filename:", filename)
            print("allowed_file:", allowed_file(filename))

            if filename and allowed_file(filename):
                unique_name = (
                    f"article_{new_article.id}_"
                    f"{secrets.token_hex(6)}_{filename}"
                )

                filepath = os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    unique_name
                )

                print("UPLOAD_FOLDER:", app.config["UPLOAD_FOLDER"])
                print("filepath:", filepath)

                file.save(filepath)

                print("file exists after save:", os.path.isfile(filepath))

                uploaded_img = UploadedImg(
                    article_id=new_article.id,
                    filename=unique_name,
                    filepath=filepath,
                )

                db.session.add(uploaded_img)
                db.session.commit()

                print("UploadedImg created:", uploaded_img.id)
            else:
                print("!!! FILE REJECTED BY allowed_file !!!")
        else:
            print("!!! NO FILE RECEIVED !!!")

        flash("Статтю успішно додано!", "success")
        return redirect(url_for("admin_orders"))

    return render_template(
        "admin_article_create.html",
        form=form
    )

@app.route('/article/<int:article_id>')
def article_detail(article_id):
    article = db.session.get(Article, article_id)
    if not article:
        abort(404)
    return render_template('article_detail.html', article=article)

@app.route('/publications')
def publications():
    page = request.args.get('page', 1, type=int)
    # Fetch 6 articles per page, ordered by ID descending
    pagination = db.paginate(
        db.select(Article).order_by(Article.id.desc()),
        page=page,
        per_page=6,
        error_out=False
    )
    return render_template('publications.html', pagination=pagination)

@app.route("/admin/orders")
@admin_required
def admin_orders():
    orders = CustomerOrder.query.order_by(CustomerOrder.id.desc()).all()
    # Отримуємо всі статті для виведення на тій же сторінці
    articles = db.session.scalars(db.select(Article).order_by(Article.id.desc())).unique().all()
    delete_form = DeleteForm()
    return render_template("admin_orders.html", orders=orders, articles=articles, delete_form=delete_form)

@app.route("/article-image/<token>")
def article_image(token):
    image = UploadedImg.query.filter_by(download_token=token).first()

    if not image or not os.path.isfile(image.filepath):
        abort(404)

    return send_file(image.filepath, max_age=86400)

@app.route("/admin/orders/<int:order_id>/delete", methods=["POST"])
@admin_required
def admin_delete_order(order_id):
    form = DeleteForm()
    if not form.validate_on_submit():
        flash("Не вдалося підтвердити запит на видалення. Спробуйте ще раз.", "error")
        return redirect(url_for("admin_orders"))

    order = CustomerOrder.query.get_or_404(order_id)

    # Видаляємо самі файли з диска — інакше вони лишаться осиротілими
    for file in order.files:
        try:
            if os.path.isfile(file.filepath):
                os.remove(file.filepath)
        except OSError:
            traceback.print_exc()  # не зупиняємо видалення заявки через один проблемний файл

    db.session.delete(order)  # cascade="all, delete-orphan" сам видалить записи UploadedFile
    db.session.commit()

    flash(f"Заявку №{order_id} видалено.", "success")
    return redirect(url_for("admin_orders"))


# Маршрут для видалення статті
@app.route("/admin/articles/<int:article_id>/delete", methods=["POST"])
@admin_required
def admin_delete_article(article_id):
    form = DeleteForm()
    if form.validate_on_submit():
        article = db.session.get(Article, article_id)
        if article:
            # Видаляємо фізичні файли картинок з диска
            for img in article.images:
                try:
                    if os.path.isfile(img.filepath):
                        os.remove(img.filepath)
                except OSError:
                    traceback.print_exc()

            db.session.delete(article)
            db.session.commit()
            flash(f"Статтю '{article.title}' видалено.", "success")
    return redirect(url_for("admin_orders"))


@app.route("/admin/articles/<int:article_id>/edit", methods=["GET", "POST"])
@admin_required
def admin_edit_article(article_id):
    article = db.session.get(Article, article_id)
    if not article:
        abort(404)

    form = ArticleForm(obj=article)

    if request.method == "GET":
        form.article_type.data = article.article_type.name

    if form.validate_on_submit():
        article.title = form.title.data
        article.description = form.description.data
        article.article_type = ArticleType[form.article_type.data]

        # Безпечно отримуємо файл напряму через request.files за ім'ям поля форми
        file = request.files.get(form.image.name)

        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)

            # Видаляємо стару картинку з диска та бази
            for old_img in article.images:
                try:
                    if os.path.isfile(old_img.filepath):
                        os.remove(old_img.filepath)
                except OSError:
                    pass
                db.session.delete(old_img)

            # Зберігаємо нову
            unique_name = f"article_{article.id}_{secrets.token_hex(6)}_{filename}"
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
            file.save(filepath)

            new_img = UploadedImg(
                article_id=article.id,
                filename=unique_name,
                filepath=filepath,
            )
            db.session.add(new_img)

        db.session.commit()
        flash("Статтю успішно оновлено!", "success")
        return redirect(url_for("admin_orders"))

    return render_template("admin_article_edit.html", form=form, article=article)

@app.route('/criminal-defense')
def criminal_defense():
    return render_template('advokat_criminal_defense.html')

@app.route('/advokat-dtp')
def advokat_dtp():
    return render_template('advokat_dtp.html')

@app.route('/property-disputes')
def property_disputes():
    return render_template('advokat_property_disputes.html')

@app.route('/advokat-na-dopyt')
def advokat_dopyt():
    return render_template('advokat_dopyt.html')

@app.route('/advokat-na-obshuk')
def advokat_obshuk():
    return render_template('advokat_obshuk.html')

@app.route('/advokat-pry-zatrymanni')
def advokat_zatrymannya():
    return render_template('advokat_zatrymannya.html')

@app.route('/about')
def about_us():
    return render_template('about_us.html')

@app.route('/practise')
def practise():
    return render_template('_all_practise.html')

@app.route('/prices')
def prices():
    return render_template('prices.html')

APPLICATION_MESSAGES = {
    "uk": {
        "template": "complaint_form.html",
        "home": "main",
        "bad_file": "Помилка: файл '{name}' має недопустимий формат. Дозволені формати: {allowed}",
        "success": "Заявка успішно відправлена!",
        "error": "Виникла помилка при відправці заявки. Спробуйте ще раз або зв'яжіться з нами за телефоном.",
        "too_large": "Загальний розмір файлів перевищує допустимий ліміт (50 МБ).",
        "form_endpoint": "appl",
    },
    "ru": {
        "template": "ru/complaint_form.html",
        "home": "ru.main",
        "bad_file": "Ошибка: файл '{name}' имеет недопустимый формат. Допустимые форматы: {allowed}",
        "success": "Заявка успешно отправлена!",
        "error": "При отправке заявки произошла ошибка. Попробуйте ещё раз или свяжитесь с нами по телефону.",
        "too_large": "Общий размер файлов превышает допустимый лимит (50 МБ).",
        "form_endpoint": "ru.appl",
    },
}


def process_application(lang="uk"):
    """Спільна логіка форми заявки для української та російської версій сайту."""
    msg = APPLICATION_MESSAGES[lang]
    form = ApplicationForm()
    try:
        if form.validate_on_submit():
            files = form.document.data or []

            # 1. СПОЧАТКУ ПЕРЕВІРЯЄМО ВСІ ФАЙЛИ НА ДОПУСТИМІСТЬ
            for file in files:
                if file and file.filename:
                    if not allowed_file(file.filename):
                        flash(
                            msg["bad_file"].format(name=file.filename, allowed=", ".join(ALLOWED_EXTENSIONS)),
                            "error")
                        return render_template(msg["template"], form=form)

            # 2. ЯКЩО ВСІ ФАЙЛИ БЕЗПЕЧНІ — СТВОРЮЄМО ЗАЯВКУ
            new_order = CustomerOrder(
                username=form.username.data,
                contact=form.contact.data,
                problem_description=form.problem_description.data,
                agreement_with_the_rules=form.agreement_with_the_rules.data,
                execution=False
            )
            db.session.add(new_order)
            db.session.commit()  # Зберігаємо, щоб отримати ID

            # 3. ЗБЕРІГАЄМО ФАЙЛИ
            for file in files:
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    # Захист від перезапису файлів з однаковими іменами
                    unique_name = f"{new_order.id}_{secrets.token_hex(6)}_{filename}"
                    filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
                    file.save(filepath)

                    uploaded = UploadedFile(
                        order_id=new_order.id,
                        filename=filename,
                        filepath=filepath,
                    )
                    db.session.add(uploaded)

            db.session.commit()

            flash(msg["success"], "success")
            return redirect(url_for(msg["home"]))

        return render_template(msg["template"], form=form)

    except Exception:
        traceback.print_exc()
        db.session.rollback()
        flash(msg["error"], "error")
        return render_template(msg["template"], form=form), 500


@app.route("/application_form", methods=["GET", "POST"])
def appl():
    return process_application("uk")


@app.errorhandler(RequestEntityTooLarge)
def handle_file_size_error(e):
    lang = "ru" if request.path.startswith("/ru/") else "uk"
    flash(APPLICATION_MESSAGES[lang]["too_large"], "error")
    return redirect(url_for(APPLICATION_MESSAGES[lang]["form_endpoint"]))

@app.route("/download/<token>")
@admin_required
def download_file(token):
    file = UploadedFile.query.filter_by(download_token=token).first()
    if not file or not os.path.isfile(file.filepath):
        abort(404)
    return send_file(file.filepath, as_attachment=True, download_name=file.filename)

@app.route('/robots.txt')
def robots_txt():
    content = """User-agent: *
Allow: /
Disallow: /admin/
Disallow: /download/

Sitemap: https://advokat-filatov.help/sitemap.xml
"""
    return Response(content, mimetype='text/plain')


@app.route('/sitemap.xml')
@app.route('/sitemap-pages.xml')
def sitemap_xml():
    base = 'https://advokat-filatov.help'
    site_updated = '2026-12-05'  # дата последнего реального изменения статических страниц

    static_pages = [
        ('/', '/ru/'),
        ('/criminal-defense', '/ru/criminal-defense'),
        ('/advokat-na-dopyt', '/ru/advokat-na-dopyt'),
        ('/property-disputes', '/ru/property-disputes'),
        ('/advokat-dtp', '/ru/advokat-dtp'),
        ('/publications', '/ru/publications'),
        ('/about', '/ru/about'),
        ('/practise', '/ru/practise'),
        ('/application_form', '/ru/application_form'),
        ('/advokat-na-obshuk', '/ru/advokat-na-obshuk'),
        ('/advokat-pry-zatrymanni', '/ru/advokat-pry-zatrymanni'),
        ('/prices', '/ru/prices_ru'),
    ]

    def article_lastmod(a):
        for field in ('updated_at', 'created_at', 'published_at', 'pub_date', 'date', 'created'):
            value = getattr(a, field, None)
            if hasattr(value, 'strftime'):
                return value.strftime('%Y-%m-%d')
        return site_updated

    def url_block(uk_path, ru_path, lastmod):
        uk = escape(f'{base}{uk_path}')
        ru = escape(f'{base}{ru_path}')
        links = (
            f'<xhtml:link rel="alternate" hreflang="uk" href="{uk}"/>'
            f'<xhtml:link rel="alternate" hreflang="ru" href="{ru}"/>'
            f'<xhtml:link rel="alternate" hreflang="x-default" href="{uk}"/>'
        )
        return ''.join(
            f'<url><loc>{loc}</loc>{links}<lastmod>{lastmod}</lastmod></url>'
            for loc in (uk, ru)
        )

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]

    for uk_path, ru_path in static_pages:
        parts.append(url_block(uk_path, ru_path, site_updated))

    articles = db.session.scalars(
        db.select(Article).order_by(Article.id.desc())
    ).unique().all()
    for a in articles:
        parts.append(url_block(f'/article/{a.id}', f'/ru/article/{a.id}', article_lastmod(a)))

    parts.append('</urlset>')
    resp = Response(''.join(parts), mimetype='application/xml')
    resp.headers['Cache-Control'] = 'public, max-age=3600'
    return resp

@app.route('/googlebb72970e7828e252.html')
def google_site_verification():
    return Response(
        "google-site-verification: googlebb72970e7828e252.html",
        mimetype='text/html'
    )