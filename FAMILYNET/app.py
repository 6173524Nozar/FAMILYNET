from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
import socket
import subprocess
import ipaddress

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///familynet.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)
class Device(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    ip_address = db.Column(db.String(50), unique=True)
class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(200), nullable=False)
    date = db.Column(db.String(50))   
class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(200), nullable=False)
    time = db.Column(db.String(50))
def scan_network():
    devices_found = []

    network = "192.168.0."

    for number in range(1, 255):
        ip = network + str(number)

        result = subprocess.run(
            ["ping", "-n", "1", "-w", "300", ip],
            capture_output=True
        )

        if result.returncode == 0:
            devices_found.append(ip)

    return devices_found 


@app.route("/")
def home():
    devices = Device.query.all()
    alerts = Alert.query.all()
    activities = Activity.query.all()
    devices_found = scan_network()

    return render_template(
        "index.html",
        devices=devices,
        alerts=alerts,
        activities=activities,
        devices_found=devices_found
    )

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        columns = db.inspect(db.engine).get_columns("device")

        if not any(column["name"] == "ip_address" for column in columns):
            with db.engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE device ADD COLUMN ip_address VARCHAR(50)"
                )

        family_devices = [
            ("آيفون نجود", "192.168.0.120"),
            ("آيباد نجود", "192.168.0.162"),
            ("آيفون الوالدة", "192.168.0.168"),
            ("آيباد لدن", "192.168.0.174"),
            ("آيفون هتون", "192.168.0.112"),
            ("آيفون عمر", "192.168.0.172"),
            ("لابتوب", "192.168.0.199"),
            ("التلفزيون", "192.168.0.179"),
            ("السوني", "192.168.0.180")
        ]

        for name, ip in family_devices:
            device = Device.query.filter_by(ip_address=ip).first()

            if device is None:
                db.session.add(
                    Device(name=name, status="مسجل", ip_address=ip)
                )
            else:
                device.name = name

        db.session.commit()

    app.run(debug=True)