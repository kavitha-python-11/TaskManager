# Import necessary libraries
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

# Initialize Flask web application
app = Flask(__name__)

# Set up SQLite database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasks.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize database
db = SQLAlchemy(app)

# Database model to represent each task
class Task(db.Model):
    # ID of the task
    id = db.Column(db.Integer, primary_key=True)

    # Task name
    title = db.Column(db.String(200), nullable=False)

    # Task is completed or not?
    completed = db.Column(db.Boolean, default=False)

# Set up database tables
with app.app_context():
    db.create_all()

# Show all tasks
@app.route("/")
def index():
    tasks = Task.query.order_by(Task.id.desc()).all()
    return render_template("index.html", tasks=tasks)

# Create a new task
@app.route("/add", methods=["POST"])
def create_task():
    title = request.form.get("title", "").strip()
    if title:
        new_task = Task(title=title)
        db.session.add(new_task)
        db.session.commit()
    return redirect(url_for("index"))
# Edit an existing task
@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    # Find the task using its ID
    task = db.session.get(Task, task_id)

    if task:
        # Check whether the form was submitted
        if request.method == "POST":
            # Get the updated task name
            new_title = request.form.get("title", "").strip()

            # Save the updated task name
            if new_title:
                task.title = new_title
                db.session.commit()

            return redirect(url_for("index"))

        # Open the edit page with the existing task name
        return render_template("edit.html", task=task)

    # Return to home page if task is not found
    return redirect(url_for("index"))

# Complete or mark a task as pending
@app.route("/complete/<int:task_id>")
def complete_task(task_id):
    task = db.session.get(Task, task_id)
    if task:
        task.completed = not task.completed
        db.session.commit()
    return redirect(url_for("index"))

# Delete a task
@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if task:
        db.session.delete(task)
        db.session.commit()
    return redirect(url_for("index"))

# Run Flask web application
if __name__ == "__main__":
   app.run(debug=True)