import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from dotenv import load_dotenv


load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')

# Railway (и Heroku) иногда выдают DATABASE_URL со схемой "postgres://",
# а современный SQLAlchemy (1.4+) требует именно "postgresql://" и
# выбрасывает ошибку при старте, если схема старая. Подстраховка на
# случай, если формат когда-нибудь изменится.
db_url = os.environ.get('DATABASE_URL', '')
if db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql://', 1)
app.config['SQLALCHEMY_DATABASE_URI'] = db_url

# Без этого SQLAlchemy периодически пытается использовать соединение,
# которое Postgres/Railway уже закрыли по таймауту простоя, и падает с
# "server closed the connection unexpectedly". pool_pre_ping проверяет
# соединение перед каждым запросом и незаметно переподключается, если
# оно уже мертво; pool_recycle принудительно обновляет соединения раньше,
# чем истечёт таймаут простоя на стороне сервера.
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
    'pool_recycle': 280,
}

db = SQLAlchemy(app)
migrate = Migrate(app, db)

from root import routes, models

