from flask import render_template, redirect, url_for, flash
from root import app, db
from root.forms import ApplicationForm
from root.models import CustomerOrder
import traceback


@app.route('/')
def main():
    return render_template('main_page.html')


@app.route('/application_form', methods=['GET', 'POST'])
def appl():
    form = ApplicationForm()
    try:
        if form.validate_on_submit():
            new_order = CustomerOrder(
                username=form.username.data,
                contact=form.contact.data,
                problem_description=form.problem_description.data,
                agreement_with_the_rules=form.agreement_with_the_rules.data,
                execution=False  # ← обязательно!
            )
            db.session.add(new_order)
            db.session.commit()
            flash('Заявка успішно відправлена!', 'success')
            return redirect(url_for('appl'))

        return render_template('complaint_form.html', form=form)

    except Exception as e:
        print("⚠️ ПРОИЗОШЛА ОШИБКА:")
        traceback.print_exc()  # Выводит подробный трейсбек в терминал
        return "Ошибка сервера", 500