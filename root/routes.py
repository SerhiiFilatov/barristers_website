import os
import secrets
import traceback

from flask import render_template, redirect, url_for, flash
from werkzeug.utils import secure_filename
from flask import send_file, abort

from root import app, db
from root.forms import ApplicationForm
from root.models import CustomerOrder, UploadedFile


UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

@app.route('/')
def main():
    return render_template('main_page.html')


@app.route("/application_form", methods=["GET", "POST"])
def appl():
    form = ApplicationForm()
    try:
        if form.validate_on_submit():
            # Создаём новую заявку
            new_order = CustomerOrder(
                username=form.username.data,
                contact=form.contact.data,
                problem_description=form.problem_description.data,
                agreement_with_the_rules=form.agreement_with_the_rules.data,
                execution=False
            )
            db.session.add(new_order)
            db.session.commit()  # сначала сохраняем заказ, чтобы был ID

            # Сохраняем файлы (если выбраны)
            files = form.document.data or []  # безопасно, если None
            for file in files:
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    # Guard against two clients uploading a file with the
                    # same name and one silently overwriting the other.
                    unique_name = f"{new_order.id}_{secrets.token_hex(6)}_{filename}"
                    filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
                    file.save(filepath)

                    uploaded = UploadedFile(
                        order_id=new_order.id,
                        filename=filename,  # original name, shown to the lawyer
                        # store the real path the file was saved to, not a
                        # guessed one — this was mismatched before and is
                        # the likely cause of downloads failing
                        filepath=filepath,
                    )
                    db.session.add(uploaded)

            db.session.commit()  # сохраняем все загруженные файлы

            flash("Заявка успішно відправлена!", "success")
            return redirect(url_for("appl"))

        return render_template("complaint_form.html", form=form)

    except Exception:
        traceback.print_exc()
        db.session.rollback()
        flash(
            "Виникла помилка при відправці заявки. "
            "Спробуйте ще раз або зв'яжіться з нами за телефоном.",
            "error",
        )
        return render_template("complaint_form.html", form=form), 500



@app.route("/download/<token>")
def download_file(token):
    # Looked up by an unguessable token, not a sequential id — this
    # closes off the previous "/download/1, /download/2..." enumeration
    # issue, where anyone could have paged through and downloaded every
    # document every client had ever uploaded.
    #
    # NOTE: this route still has no login check. A hard-to-guess link is
    # enough to stop casual enumeration, but it is not the same as real
    # access control — anyone who has or finds the link can still open
    # it. Adding a proper admin login (e.g. Flask-Login) before this
    # route is the next real step, especially once real client
    # documents are flowing through it.
    file = UploadedFile.query.filter_by(download_token=token).first()
    if not file or not os.path.isfile(file.filepath):
        abort(404)
    return send_file(file.filepath, as_attachment=True, download_name=file.filename)