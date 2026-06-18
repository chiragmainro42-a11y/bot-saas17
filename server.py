from flask import Flask, request, jsonify
import json, os, uuid

app = Flask(__name__)
DB_FILE = "db.json"

ADMIN_SECRET_KEY = "ADMIN12345"   # 🔥 CHANGE THIS


def load_db():
    if not os.path.exists(DB_FILE):
        return {"users": [], "bots": [], "keys": []}
    with open(DB_FILE, "r") as f:
        return json.load(f)


def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=4)


# REGISTER
@app.route("/register", methods=["POST"])
def register():
    db = load_db()
    email = request.json["email"]

    user = {
        "id": str(uuid.uuid4()),
        "email": email,
        "app_paid": False,
        "is_admin": False,
        "bots": []
    }

    db["users"].append(user)
    save_db(db)
    return jsonify(user)


# LOGIN
@app.route("/login", methods=["POST"])
def login():
    db = load_db()
    email = request.json["email"]

    for u in db["users"]:
        if u["email"] == email:
            return jsonify(u)

    return jsonify({"error": "User not found"})


# BUY APP (🔗 PAYMENT PLACE)
@app.route("/buy_app", methods=["POST"])
def buy_app():
    db = load_db()
    uid = request.json["user_id"]

    # 🔥 HERE YOU WILL VERIFY PAYMENT
    # Example:
    # if payment_success:

    for u in db["users"]:
        if u["id"] == uid:
            u["app_paid"] = True
            save_db(db)
            return jsonify({"msg": "App Activated"})

    return jsonify({"error": "User not found"})


# 🔐 ADMIN LOGIN VIA KEY
@app.route("/admin_login", methods=["POST"])
def admin_login():
    db = load_db()
    uid = request.json["user_id"]
    key = request.json["key"]

    if key == ADMIN_SECRET_KEY:
        for u in db["users"]:
            if u["id"] == uid:
                u["is_admin"] = True
                u["app_paid"] = True
                save_db(db)
                return jsonify({"msg": "Admin Activated"})

    return jsonify({"error": "Invalid Admin Key"})


# GET BOTS
@app.route("/bots", methods=["GET"])
def bots():
    db = load_db()
    return jsonify(db["bots"])


# ADD BOT (ADMIN ONLY)
@app.route("/add_bot", methods=["POST"])
def add_bot():
    db = load_db()
    uid = request.json["user_id"]

    user = next((u for u in db["users"] if u["id"] == uid), None)

    if not user or not user["is_admin"]:
        return jsonify({"error": "Admin only"})

    bot = {
        "id": str(uuid.uuid4())[:8],
        "name": request.json["name"],
        "price": request.json["price"]
    }

    db["bots"].append(bot)
    save_db(db)
    return jsonify(bot)


# BUY BOT
@app.route("/buy_bot", methods=["POST"])
def buy_bot():
    db = load_db()
    uid = request.json["user_id"]
    bot_id = request.json["bot_id"]

    for u in db["users"]:
        if u["id"] == uid:
            if bot_id not in u["bots"]:
                u["bots"].append(bot_id)
                save_db(db)
            return jsonify({"msg": "Bot Unlocked"})

    return jsonify({"error": "User not found"})


# FREE KEY SYSTEM
@app.route("/generate_key", methods=["POST"])
def generate_key():
    db = load_db()
    key = str(uuid.uuid4())[:10]

    db["keys"].append({"key": key, "used": False})
    save_db(db)

    return jsonify({"key": key})


@app.route("/redeem_key", methods=["POST"])
def redeem_key():
    db = load_db()
    key = request.json["key"]
    uid = request.json["user_id"]

    for k in db["keys"]:
        if k["key"] == key and not k["used"]:
            k["used"] = True

            for u in db["users"]:
                if u["id"] == uid:
                    u["app_paid"] = True

            save_db(db)
            return jsonify({"msg": "Key Activated"})

    return jsonify({"error": "Invalid or used key"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)