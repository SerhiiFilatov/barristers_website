from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, BooleanField, SelectField, SubmitField
from wtforms.fields import EmailField
from flask_wtf.file import MultipleFileField, FileField
from wtforms.validators import DataRequired, Length
from root.models import ArticleType

class ApplicationForm(FlaskForm):
    username = StringField('Ім\'я', validators=[DataRequired()])
    contact = EmailField('Контакти', validators=[DataRequired()])
    problem_description = TextAreaField('Description', validators=[DataRequired()])
    document = MultipleFileField('Загрузите документ')
    agreement_with_the_rules = BooleanField('Згода на обробку персональних данних', validators=[DataRequired()])
    submit = SubmitField('Надіслати')

class ArticleForm(FlaskForm):
    title = StringField("Заголовок", validators=[DataRequired(), Length(max=255)])
    description = TextAreaField("Короткий опис", validators=[DataRequired(), Length(max=512)])
    article_type = SelectField(
        "Тип публікації",
        choices=[(ArticleType.NEWS.name, "Новина"), (ArticleType.ANALYTICS.name, "Аналітика")],
        validators=[DataRequired()]
    )
    image = FileField("Зображення (Обкладинка)")
    submit = SubmitField("Зберегти статтю")

class DeleteForm(FlaskForm):
    """Порожня форма — потрібна лише для CSRF-захисту кнопки видалення."""
    pass