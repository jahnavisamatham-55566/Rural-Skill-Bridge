import random


# ===== Skill Question Database =====
SKILL_QUESTIONS = {

    "tailoring": [
        ("Which tool is commonly used for measuring cloth?",
         ["Hammer", "Measuring Tape", "Spanner", "Brush"], 1),

        ("Which stitch is commonly used for blouse stitching?",
         ["Chain Stitch", "Back Stitch", "Lock Stitch", "Zigzag Stitch"], 2),

        ("Which fabric is commonly used for saree blouse?",
         ["Denim", "Silk", "Leather", "Plastic"], 1),
    ],

    "farming": [
        ("Which season is best for paddy cultivation?",
         ["Winter", "Monsoon", "Summer", "Spring"], 1),

        ("Which tool is used for ploughing?",
         ["Tractor", "Scissors", "Needle", "Hammer"], 0),

        ("Organic farming avoids?",
         ["Chemical fertilizers", "Water", "Sunlight", "Seeds"], 0),
    ],

    "cooking": [
        ("Which ingredient is essential for making dosa?",
         ["Wheat flour", "Rice batter", "Corn", "Sugar"], 1),

        ("Chef is mainly responsible for?",
         ["Driving", "Cooking food", "Teaching", "Farming"], 1),

        ("Which utensil is used for frying?",
         ["Pan", "Needle", "Spade", "Laptop"], 0),
    ],

    "driving": [
        ("Before driving, you must check?",
         ["Fuel", "TV", "Internet", "Camera"], 0),

        ("Driving license is issued by?",
         ["Police Station", "RTO", "Hospital", "Bank"], 1),

        ("Seat belt is used for?",
         ["Decoration", "Safety", "Style", "Cleaning"], 1),
    ],

    "python": [
        ("Which is a valid Python list?",
         ["(1,2,3)", "{1,2,3}", "[1,2,3]", "<1,2,3>"], 2),

        ("Which keyword defines a function?",
         ["func", "def", "function", "lambda"], 1),

        ("What does len([1,2,3]) return?",
         ["0", "2", "3", "Error"], 2),
    ],
}


# ===== Detect Skill from Spoken Text =====
def detect_skill_from_text(text: str):

    text = (text or "").lower()

    if any(word in text for word in ["tailor", "stitch", "blouse", "saree"]):
        return "tailoring"

    if any(word in text for word in ["farmer", "farming", "agriculture", "crop"]):
        return "farming"

    if any(word in text for word in ["cook", "cooking", "chef"]):
        return "cooking"

    if any(word in text for word in ["driver", "driving"]):
        return "driving"

    if "python" in text:
        return "python"

    return "python"


# ===== Get Questions Based on Spoken Text =====
def get_mcq_test_from_text(spoken_text: str):

    detected_skill = detect_skill_from_text(spoken_text)

    questions = SKILL_QUESTIONS.get(detected_skill, SKILL_QUESTIONS["python"])

    # select random questions
    selected_questions = random.sample(questions, k=min(3, len(questions)))

    return selected_questions, detected_skill


# ===== Score Answers =====
def score_answers(questions, user_answers):

    if not questions:
        return 0

    correct_count = 0

    for i, (question, options, correct_index) in enumerate(questions):

        try:
            user_answer = int(user_answers[i])

            if user_answer == correct_index:
                correct_count += 1

        except:
            continue

    total_questions = len(questions)

    score = int((correct_count / total_questions) * 100)

    return score