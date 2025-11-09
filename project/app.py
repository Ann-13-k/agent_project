from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Настройка базы данных SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Инициализация базы данных
db = SQLAlchemy(app)

# Модель досье агента
class Dossier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code_name = db.Column(db.String(50), nullable=False)
    contact_number = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(50), nullable=False)
    access_level = db.Column(db.String(50), nullable=False)

    def __repr__(self):
        return (f"Досье Агента:\n"
                f"- Кодовое имя: {self.code_name}\n"
                f"- Контактный номер: {self.contact_number}\n"
                f"- Email: {self.email}\n"
                f"- Уровень доступа: {self.access_level}")

# Создаем таблицу в базе данных
with app.app_context():
    db.create_all()

### 📌 CRUD-МАРШРУТЫ

# 📌 Панель управления агентами
@app.route("/")
@app.route("/agents")
def get_agents():
    search_query = request.args.get('search', '')
    if search_query:
        agents = Dossier.query.filter(Dossier.code_name.ilike(f"%{search_query}%")).all()
    else:
        agents = Dossier.query.all()
    return render_template("agents.html", agents=agents)


# 📌 Добавление нового агента
@app.route("/add", methods=["GET", "POST"])
def add_questionnaire():
    if request.method == "POST":
        code_name = request.form["code_name"]
        contact_number = request.form["contact_number"]
        email = request.form["email"]
        access_level = request.form["access_level"]

        # Проверяем, что строка не пустая
        fields = [code_name, contact_number, email, access_level]
        if all(field.strip() for field in fields):
            new_agent = Dossier(code_name=code_name,
                                contact_number=contact_number,
                                email=email,
                                access_level=access_level)
            db.session.add(new_agent)
            db.session.commit()
        return redirect(url_for('get_agents'))
    return render_template("add_questionnaire.html")

# 📌 Просмотр досье агента
@app.route("/agent/<int:id>")
def agent_info(id):
    agent = Dossier.query.get(id)
    return render_template("agent.html", agent=agent)

# 📌 Редактирование данных агента
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_info(id):
    dossier = Dossier.query.get_or_404(id)
    if request.method == "POST":
        new_code_name = request.form['code_name']
        new_contact_number = request.form['contact_number']
        new_email = request.form['email']
        new_access_level = request.form['access_level']

        fields = [new_code_name, new_contact_number, new_email, new_access_level]
        if all(field.strip() for field in fields):
            dossier.code_name = new_code_name
            dossier.contact_number = new_contact_number
            dossier.email = new_email
            dossier.access_level = new_access_level
            db.session.commit()
        return redirect(url_for('get_agents'))
    return render_template("edit_info.html", dossier=dossier)

# 📌 Удаление агента из базы
@app.route("/delete/<int:id>", methods=["POST"])
def delete_dossier(id):
    dossier = Dossier.query.get_or_404(id)
    db.session.delete(dossier)
    db.session.commit()
    return redirect(url_for('get_agents'))

# 📌 Удаление всех агентов
@app.route("/delete_all", methods=["POST"])
def delete_all():
    Dossier.query.delete()
    db.session.commit()
    return redirect(url_for('get_agents'))

# Запуск сервера
if __name__ == "__main__":
    app.run(debug=True)



