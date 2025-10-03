from flask import Flask, request, redirect, render_template_string
import sqlite3
import string
import random

app = Flask(__name__)

# База
conn = sqlite3.connect('urls.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS urls
             (short TEXT PRIMARY KEY, long TEXT)''')
conn.commit()

def generate_short_code(length=6):
    """Генерация случайного кода"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

HTML = '''
<form method="POST">
    Введите длинную ссылку: <input name="long_url" size="50">
    <input type="submit" value="Сократить">
</form>
{% if short_url %}
<p>Короткая ссылка: <a href="{{ short_url }}">{{ short_url }}</a></p>
{% endif %}
'''

@app.route('/', methods=['GET', 'POST'])
def home():
    short_url = None
    if request.method == 'POST':
        long_url = request.form['long_url']
        # Проверяем, есть ли уже эта ссылка
        c.execute("SELECT short FROM urls WHERE long=?", (long_url,))
        exist = c.fetchone()
        if exist:
            short_code = exist[0]
        else:
            short_code = generate_short_code()
            c.execute("INSERT INTO urls (short, long) VALUES (?, ?)", (short_code, long_url))
            conn.commit()
        short_url = request.host_url + short_code
    return render_template_string(HTML, short_url=short_url)

@app.route('/<short_code>')
def redirect_short(short_code):
    c.execute("SELECT long FROM urls WHERE short=?", (short_code,))
    result = c.fetchone()
    if result:
        return redirect(result[0])
    return "Ссылка не найдена", 404

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001)
