# import necessary modules
from flask import Flask, render_template, request, redirect
from flask_scss import Scss
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# my_app
app = Flask(__name__)
Scss(app)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
# disable track modifications warning
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
# initialize the app with the extension
db = SQLAlchemy(app)


# dataclass for tasks
class MyTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(100), nullable=False)
    completed = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Task {self.id}: {self.content}>"


# create the database
with app.app_context():
    db.create_all()


# Routes to web page
# Home Page
@app.route("/", methods=["GET", "POST"])
def index():
    # Add new task
    if request.method == "POST":
        current_task = request.form["content"]
        new_task = MyTask(content=current_task)

        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect("/")
        except Exception as e:
            return f"Error adding task: {str(e)}"
    # Display tasks

    else:
        tasks = MyTask.query.order_by(MyTask.created_at).all()
        try:
            return render_template("index.html", tasks=tasks)
        except Exception as e:
            return f"Error displaying tasks: {str(e)}"


@app.route("/delete/<int:id>")
def delete(id):
    delete_task = MyTask.query.get_or_404(id)
    try:
        db.session.delete(delete_task)
        db.session.commit()
        return redirect("/")
    except Exception as e:
        return f"Error deleting task: {str(e)}"


# edit task
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    task_to_edit = MyTask.query.get_or_404(id)

    if request.method == "POST":
        task_to_edit.content = request.form["content"]
        try:
            db.session.commit()
            return redirect("/")
        except Exception as e:
            return f"Error updating task: {str(e)}"
    else:
        return render_template("edit.html", task=task_to_edit)


if __name__ == "__main__":
    app.run(debug=True)
