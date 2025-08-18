import os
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
                    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                    file.save(filepath)

                    uploaded = UploadedFile(
                        order_id=new_order.id,
                        filename=filename,
                        filepath=f"/uploads/{filename}"
                    )
                    db.session.add(uploaded)

            db.session.commit()  # сохраняем все загруженные файлы

            flash("Заявка успішно відправлена!", "success")
            return redirect(url_for("appl"))

        return render_template("complaint_form.html", form=form)

    except Exception:
        traceback.print_exc()
        return "Ошибка сервера", 500



@app.route("/download/<int:file_id>")
def download_file(file_id):
    file = UploadedFile.query.get(file_id)
    if not file:
        abort(404)
    return send_file(file.filepath, as_attachment=True)