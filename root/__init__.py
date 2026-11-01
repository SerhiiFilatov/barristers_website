import os
from flask import Flask, request, url_for
from flask_compress import Compress
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from dotenv import load_dotenv


load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')

app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

db_url = os.environ.get('DATABASE_URL', '')
if db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql://', 1)
app.config['SQLALCHEMY_DATABASE_URI'] = db_url


app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
    'pool_recycle': 280,
}

app.config['COMPRESS_MIMETYPES'] = [
    'text/html', 'text/css', 'text/xml', 'application/xml',
    'application/javascript', 'text/javascript', 'application/json',
    'image/svg+xml',
]
Compress(app)

# CSS/JS теперь версионируются (?v=<mtime>), поэтому их можно кэшировать на год:
# при изменении файла меняется URL, и браузер сам загрузит новую версию.
# Картинки/шрифты, подключённые из CSS через url(...), версии не получают, поэтому 30 дней.
STATIC_CACHE = {
    ('.css', '.js'): 'public, max-age=31536000, immutable',
    ('.webp', '.png', '.jpg', '.jpeg', '.svg', '.woff', '.woff2', '.ttf'): 'public, max-age=2592000',
}


@app.after_request
def add_static_cache_headers(response):
    if request.path.startswith('/static/') and response.status_code == 200:
        for extensions, value in STATIC_CACHE.items():
            if request.path.lower().endswith(extensions):
                response.headers['Cache-Control'] = value
                break
    return response


# Добавляет ?v=<время изменения файла> ко всем url_for('static', ...) в шаблонах
def dated_url_for(endpoint, **values):
    if endpoint == 'static':
        filename = values.get('filename')
        if filename:
            path = os.path.join(app.static_folder, filename)
            if os.path.isfile(path):
                values['v'] = int(os.path.getmtime(path))
    return url_for(endpoint, **values)


@app.context_processor
def override_url_for():
    return {'url_for': dated_url_for}


db = SQLAlchemy(app)
migrate = Migrate(app, db)

from root import routes, routes_ru, models