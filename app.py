from flask import Flask, render_template, request,jsonify

from groq import Groq

app = Flask(__name__)


from groq import Groq
client = Groq(api_key="")


user_location = ""
user_date = ""


@app.route("/", methods=["GET", "POST"])
def info():
    global user_location, user_date

    if request.method == "POST":
        user_date = request.form.get("date")
        user_location = request.form.get("location")

    return render_template("dashboard.html")


@app.route("/crops")
def crops():
    return render_template("crops.html")


@app.route("/vegetable")
def vegetable():
    return render_template("vegetable.html")


@app.route("/fruits")
def fruits():
    return render_template("fruits.html")


@app.route("/pulses")
def pulses():
    return render_template("pulses.html")


@app.route("/exotic")
def exotic():
    return render_template("exotic.html")

@app.route("/api/vegetables")
def api_vegetables():

    prompt = f"""
Suggest vegetables suitable for farming in {user_location}
around the date {user_date}.
NOTE: dont add s.no and ** make it clean 

Return format:
Name | Soil | Water

Example:
Mango | Loamy | Medium
Apple | Sandy Loam | Medium
"""

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    ai_text = completion.choices[0].message.content

    vegetables = []

    for line in ai_text.split("\n"):
        parts = line.split("|")

        if len(parts) == 3:
            vegetables.append({
                "name": parts[0].strip(),
                "soil": parts[1].strip(),
                "water": parts[2].strip()
            })

    return jsonify(vegetables)

@app.route("/api/fruits")
def api_fruits():

    prompt = f"""
Suggest fruits only not exotic fruits suitable for farming in {user_location}
around the date {user_date}.
NOTE: dont add s.no and ** make it clean 

Return ONLY lines in this format:
Name | Soil | Water
"""

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    ai_text = completion.choices[0].message.content

    fruits = []

    for line in ai_text.split("\n"):

        if "|" not in line:
            continue

        parts = line.split("|")

        if len(parts) >= 3:
            fruits.append({
                "name": parts[0].strip(),
                "soil": parts[1].strip(),
                "water": parts[2].strip()
            })

    return jsonify(fruits)

@app.route("/api/pulses")
def api_pulses():

    prompt = f"""
Suggest pulse crops suitable for farming in {user_location}
around the date {user_date}.
NOTE: dont add s.no and ** make it clean 

Return ONLY lines in this format:
Name | Soil | Water

Example:
Chickpea | Sandy Loam | Low
Lentil | Clay Loam | Low
Green Gram | Loamy | Medium
"""

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    ai_text = completion.choices[0].message.content

    pulses = []

    for line in ai_text.split("\n"):
        parts = line.split("|")

        if len(parts) == 3:
            pulses.append({
                "name": parts[0].strip(),
                "soil": parts[1].strip(),
                "water": parts[2].strip()
            })

    return jsonify(pulses)

@app.route("/api/exotic")
def api_exotic():

    prompt = f"""
Suggest exotic crops suitable for farming in {user_location}
around the date {user_date}.
NOTE: dont add s.no and ** make it clean 

Return ONLY lines in this format:
Name | Soil | Water

Example:
Dragon Fruit | Sandy | Low
Avocado | Loamy | Medium
Passion Fruit | Well-drained Loamy | Medium
"""

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    ai_text = completion.choices[0].message.content

    exotic = []

    for line in ai_text.split("\n"):
        parts = line.split("|")

        if len(parts) == 3:
            exotic.append({
                "name": parts[0].strip(),
                "soil": parts[1].strip(),
                "water": parts[2].strip()
            })

    return jsonify(exotic)

@app.route("/plan/<crop>", methods=["GET","POST"])
def plan(crop):

    plan_text = None

    if request.method == "POST":

        area = request.form["area"]

        prompt = f"""
        Create a farming plan for {crop} in India for {area} acres.

        Include:
        1. Amount of seeds required
        2. Fertilizer amount
        3. Pesticides needed
        4. Common diseases and prevention
        5. Estimated yield
        6. Tips to increase yield

        Make it clear and structured.
        """

        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[{"role":"user","content":prompt}]
        )

        plan_text = response.choices[0].message.content

    return render_template("plan.html", crop=crop, plan=plan_text)



if __name__ == "__main__":
    app.run(debug=True)