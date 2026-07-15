from flask import Flask, render_template, request, jsonify, session
from flask_pymongo import PyMongo
from bson import ObjectId
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)
app.secret_key = "supersecretkey123"

# MongoDB Connection
app.config["MONGO_URI"] = "mongodb+srv://thyaguthyagarajh_db_user:PQtfC0Pxt1fbJJxE@cluster0.39sdapk.mongodb.net/organDB?retryWrites=true&w=majority&tls=true"
mongo = PyMongo(app)

donors = mongo.db.donors
recipients = mongo.db.recipients
admins = mongo.db.admins

# Create default admin if not present
if admins.count_documents({}) == 0:
    admins.insert_one({
        "username": "admin",
        "password": generate_password_hash("admin123")
    })


@app.route("/")
def index():
    return render_template("index.html")


# Register Donor
@app.route("/register_donor", methods=["POST"])
def register_donor():
    data = request.get_json()
    donors.insert_one({
        "name": data.get("name"),
        "age": data.get("age"),
        "gender": data.get("gender"),
        "phone": data.get("phone"),
        "email": data.get("email"),
        "address": data.get("address"),
        "blood_group": data.get("blood_group"),
        "organ": data.get("organ"),
        "status": "pending"
    })
    return "Donor submitted for approval!"


# Register Recipient
@app.route("/register_recipient", methods=["POST"])
def register_recipient():
    data = request.get_json()
    recipients.insert_one({
        "name": data.get("name"),
        "age": data.get("age"),
        "gender": data.get("gender"),
        "phone": data.get("phone"),
        "email": data.get("email"),
        "address": data.get("address"),
        "blood_group": data.get("blood_group"),
        "organ_needed": data.get("organ_needed"),
        "status": "pending"
    })
    return "Recipient submitted for approval!"


# Admin Login
@app.route("/admin_login", methods=["POST"])
def admin_login():
    creds = request.get_json()
    user = admins.find_one({"username": creds.get("username")})

    if user and check_password_hash(user["password"], creds.get("password")):
        session["admin"] = user["username"]
        return jsonify({"success": True})

    return jsonify({"success": False, "message": "Invalid credentials"})


# Add Admin
@app.route("/add_admin", methods=["POST"])
def add_admin():
    data = request.get_json()

    if admins.find_one({"username": data.get("username")}):
        return jsonify({"success": False, "message": "Username already exists"})

    hashed_pw = generate_password_hash(data.get("password"))
    admins.insert_one({
        "username": data.get("username"),
        "password": hashed_pw
    })

    return jsonify({"success": True, "message": "Admin added successfully"})


# Pending donors/recipients
@app.route("/get_pending_donors")
def get_pending_donors():
    data = list(donors.find({"status": "pending"}))
    for i in data:
        i["_id"] = str(i["_id"])
    return jsonify(data)


@app.route("/get_pending_recipients")
def get_pending_recipients():
    data = list(recipients.find({"status": "pending"}))
    for i in data:
        i["_id"] = str(i["_id"])
    return jsonify(data)


# Approvals
@app.route("/approve_donor/<id>", methods=["POST"])
def approve_donor(id):
    donors.update_one({"_id": ObjectId(id)}, {"$set": {"status": "approved"}})
    return "Approved"


@app.route("/reject_donor/<id>", methods=["DELETE"])
def reject_donor(id):
    donors.delete_one({"_id": ObjectId(id)})
    return "Rejected"


@app.route("/approve_recipient/<id>", methods=["POST"])
def approve_recipient(id):
    recipients.update_one({"_id": ObjectId(id)}, {"$set": {"status": "approved"}})
    return "Approved"


@app.route("/reject_recipient/<id>", methods=["DELETE"])
def reject_recipient(id):
    recipients.delete_one({"_id": ObjectId(id)})
    return "Rejected"


# Auto Matching
@app.route("/get_matches")
def get_matches():
    donors_list = list(donors.find({"status": "approved"}))
    recipients_list = list(recipients.find({"status": "approved"}))

    matches = []

    for d in donors_list:
        for r in recipients_list:
            if d["organ"].lower() == r["organ_needed"].lower() and \
               d["blood_group"].lower() == r["blood_group"].lower():

                matches.append({
                    "donor": d["name"],
                    "recipient": r["name"],
                    "organ": d["organ"],
                    "blood_group": d["blood_group"]
                })

    return jsonify(matches)


@app.route("/logout")
def logout():
    session.clear()
    return jsonify({"success": True})


# ✔ FIXED ENTRY POINT
if __name__ == "__main__":
    app.run(debug=True)
