from flask import Flask, render_template, request
from flask_apscheduler import APScheduler
import sqlite3
import scraper 

class Config:
    SCHEDULER_API_ENABLED = True

app = Flask(__name__)
app.config.from_object(Config())
scheduler = APScheduler()

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# تحديث النتائج والأخبار كل 5 دقائق
@scheduler.task('interval', id='live_sync', minutes=5)
def scheduled_task():
    with app.app_context():
        scraper.fetch_and_save_news()

@app.route('/')
def index():
    conn = get_db_connection()
    # جلب النتائج المباشرة للقائمة الجانبية
    live_scores = conn.execute("SELECT * FROM news WHERE category = 'نتائج مباشرة' ORDER BY id DESC LIMIT 5").fetchall()
    # جلب الأخبار الرئيسية (24 خبر)
    posts = conn.execute("SELECT * FROM news ORDER BY id DESC LIMIT 24").fetchall()
    conn.close()
    return render_template('index.html', posts=posts, live_scores=live_scores)

if __name__ == '__main__':
    scraper.init_db()
    scraper.fetch_and_save_news()
    scheduler.init_app(app)
    scheduler.start()
    print("سيرفر مصطفى الثامر يعمل الآن على http://127.0.0.1:5000")
    app.run(debug=False, port=5000)