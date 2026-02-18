import feedparser
import sqlite3

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    # تأكد من وجود عمود category لتصنيف النتائج المباشرة
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            link TEXT UNIQUE,
            published TEXT,
            summary TEXT,
            image TEXT,
            category TEXT
        )
    ''')
    conn.commit()
    conn.close()

def fetch_and_save_news():
    # مصادر للنتائج المباشرة وأخبار كرة القدم
    rss_urls = [
        ("نتائج مباشرة", "https://www.skynewsarabia.com/rss/v1/sport.xml"),
        ("أخبار الكرة", "https://www.aljazeera.net/aljazeerarss/a7c14a0b-1634-406e-9844-4869c9b68a83/6604314c-4235-430c-8069-b5a9325997d8")
    ]
    
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    for category, url in rss_urls:
        feed = feedparser.parse(url)
        for entry in feed.entries:
            try:
                img_url = ""
                if 'media_content' in entry: img_url = entry.media_content[0]['url']
                elif 'links' in entry:
                    for link in entry.links:
                        if 'image' in link.get('type', ''): img_url = link.get('href', '')
                
                if not img_url: img_url = "https://images.unsplash.com/photo-1574629810360-7efbbe195018?q=80&w=1000"

                cursor.execute('''
                    INSERT INTO news (title, link, published, summary, image, category)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (entry.title, entry.link, entry.published, entry.summary[:150], img_url, category))
            except sqlite3.IntegrityError:
                continue
                
    conn.commit()
    conn.close()
    print("تم تحديث قاعدة البيانات بنجاح!")

if __name__ == "__main__":
    init_db()
    fetch_and_save_news()