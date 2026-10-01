from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, BooleanField, SubmitField
from wtforms.fields import EmailField
from flask_wtf.file import MultipleFileField
from wtforms.validators import DataRequired


class ApplicationForm(FlaskForm):
    username = StringField('Ім\'я', validators=[DataRequired()])
    contact = EmailField('Контакти', validators=[DataRequired()])
    problem_description = TextAreaField('Description', validators=[DataRequired()])
    document = MultipleFileField('Загрузите документ')
    agreement_with_the_rules = BooleanField('Згода на обробку персональних данних', validators=[DataRequired()])
    submit = SubmitField('Надіслати')


class DeleteForm(FlaskForm):
    """Порожня форма — потрібна лише для CSRF-захисту кнопки видалення."""
    pass