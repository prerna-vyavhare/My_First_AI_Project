from google import genai
from dotenv import load_dotenv
import os
import time
import re
from datetime import datetime
import ast
import operator
import pyttsx3


# ==================================
# LOAD GEMINI API KEY
# ==================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Error: Gemini API key not found. Check your .env file.")
    raise SystemExit

client = genai.Client(api_key=api_key)


# ==================================
# VOICE ASSISTANT
# ==================================

def speak(text):
    speaker = None

    try:
        speaker = pyttsx3.init('sapi5')
        speaker.setProperty('rate', 150)
        speaker.setProperty('volume', 1.0)

        speaker.say(str(text))
        speaker.runAndWait()

    except Exception as e:
        print("Voice error:", e)

    finally:
        if speaker is not None:
            try:
                speaker.stop()
            except Exception:
                pass


# Display and speak responses
def respond(message):
    print("\nBot:", message)
    speak(message)


# ==================================
# CALCULATOR FUNCTION
# ==================================

def calculate(expression):

    try:
        expression = expression.replace("x", "*")
        expression = expression.replace("×", "*")
        expression = expression.replace("÷", "/")

        if not re.fullmatch(r"[0-9+\-*/(). ]+", expression):
            return "Invalid calculation!"

        operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
        }

        def evaluate(node):

            if isinstance(node, ast.Expression):
                return evaluate(node.body)

            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return node.value

            if isinstance(node, ast.BinOp) and type(node.op) in operators:
                left = evaluate(node.left)
                right = evaluate(node.right)

                return operators[type(node.op)](left, right)

            if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                value = evaluate(node.operand)

                return value if isinstance(node.op, ast.UAdd) else -value

            raise ValueError("Invalid expression")

        tree = ast.parse(expression, mode="eval")

        result = evaluate(tree)

        return f"The answer is {result}"

    except ZeroDivisionError:
        return "Error: Cannot divide by zero!"

    except Exception:
        return "Invalid calculation!"


# ==================================
# GREETING FUNCTION
# ==================================

def get_greeting():

    hour = datetime.now().hour

    if hour < 12:
        return "Good morning!"

    elif hour < 17:
        return "Good afternoon!"

    else:
        return "Good evening!"


# ==================================
# SAVE CONVERSATION
# ==================================

def save_message(role, message):

    with open("chat_history.txt", "a", encoding="utf-8") as file:
        file.write(f"{role}: {message}\n")


# ==================================
# LOAD CONVERSATION HISTORY
# ==================================

def load_history():

    if os.path.exists("chat_history.txt"):

        with open("chat_history.txt", "r", encoding="utf-8") as file:
            history = file.readlines()

        return "".join(history[-10:])

    return ""


# ==================================
# SAVE IMPORTANT INFORMATION
# ==================================

def save_memory(memory):

    with open("user_memory.txt", "a", encoding="utf-8") as file:
        file.write(memory + "\n")


# ==================================
# FORGET INFORMATION
# ==================================

def forget_memory(memory):

    if os.path.exists("user_memory.txt"):

        with open("user_memory.txt", "r", encoding="utf-8") as file:
            memories = file.readlines()

        with open("user_memory.txt", "w", encoding="utf-8") as file:

            for item in memories:

                if memory.lower() not in item.lower():
                    file.write(item)


# ==================================
# LOAD SAVED INFORMATION
# ==================================

def load_memory():

    if os.path.exists("user_memory.txt"):

        with open("user_memory.txt", "r", encoding="utf-8") as file:
            return file.read()

    return ""


# ==================================
# LOAD USER NAME
# ==================================

if os.path.exists("user_name.txt"):

    with open("user_name.txt", "r", encoding="utf-8") as file:
        user_name = file.read().strip()

else:
    user_name = None


# ==================================
# CREATE GEMINI CHAT
# ==================================

chat = client.chats.create(

    model="gemini-3.5-flash-lite",

    config={

        "system_instruction": """

        You are a friendly and intelligent AI assistant.

        Your personality:

        1. Be friendly, polite and supportive.
        2. Talk naturally.
        3. Use simple English.
        4. Explain difficult topics step by step.
        5. Motivate the user when learning something new.
        6. Keep answers short unless more details are requested.
        7. Use the user's name naturally.
        8. Avoid unnecessary repetition.

        """

    }
)


# ==================================
# WELCOME MESSAGE
# ==================================

print("==============================")
print("       MY AI CHATBOT")
print("==============================")

welcome = get_greeting() + " I am your AI assistant!"

respond(welcome)

print("I can remember your name and previous conversations!")
print("I can also speak my answers!")
print("Type 'help' to see commands.")
print("Type 'bye' to exit.")


# ==================================
# MAIN CHATBOT LOOP
# ==================================

while True:

    question = input("\nYou: ").strip()

    command = question.lower()

    if not question:
        continue


    # CALCULATOR

    if command.startswith("calculate "):

        expression = question[len("calculate "):]

        result = calculate(expression)

        respond(result)

        continue


    # DATE

    elif command in ["what is today's date", "date"]:

        today = datetime.now().strftime("%d-%m-%Y")

        respond("Today's date is " + today)

        continue


    # TIME

    elif command in ["what time is it", "time"]:

        current_time = datetime.now().strftime("%I:%M %p")

        respond("The current time is " + current_time)

        continue


    # DAY

    elif command in ["what day is today", "day"]:

        today = datetime.now().strftime("%A")

        respond("Today is " + today)

        continue


    # EXIT

    elif command in ["bye", "exit", "quit"]:

        respond("Thank you for chatting with me! Have a wonderful day. Goodbye!")

        break


    # HELP

    elif command == "help":

        help_text = """
        Available Commands:

        1. bye - Exit the chatbot
        2. remember that ... - Save information
        3. forget that ... - Delete information
        4. what is my name - Check your name
        5. show memory - Display saved information
        6. clear memory - Delete saved memories
        7. show history - Display conversation history
        8. clear history - Delete conversation history
        9. date - Today's date
        10. time - Current time
        11. day - Today's day
        12. calculate - Perform calculations
        13. help - Show commands
        """

        respond(help_text)

        continue


    # SHOW MEMORY

    elif command == "show memory":

        saved_memory = load_memory()

        if saved_memory.strip():

            respond("Your saved memories are: " + saved_memory)

        else:

            respond("You have no saved memories.")

        continue


    # CLEAR MEMORY

    elif command == "clear memory":

        with open("user_memory.txt", "w", encoding="utf-8") as file:
            file.write("")

        respond("All saved memories have been cleared!")

        continue


    # SHOW HISTORY

    elif command == "show history":

        history = load_history()

        if history.strip():

            respond("Your recent conversation history is: " + history)

        else:

            respond("No conversation history found.")

        continue


    # CLEAR HISTORY

    elif command == "clear history":

        with open("chat_history.txt", "w", encoding="utf-8") as file:
            file.write("")

        respond("Conversation history has been cleared!")

        continue


    # CHECK NAME

    elif command == "what is my name":

        if user_name:

            reply = "Your name is " + user_name + "!"

        else:

            reply = "You haven't told me your name yet."

        respond(reply)

        save_message("You", question)
        save_message("Bot", reply)

        continue


    # FORGET INFORMATION

    forget_match = re.fullmatch(
        r"forget that (.+)",
        question,
        re.IGNORECASE
    )

    if forget_match:

        forget_memory(forget_match.group(1))

        reply = "Okay! I have forgotten that information."

        respond(reply)

        save_message("You", question)
        save_message("Bot", reply)

        continue


    # REMEMBER INFORMATION

    memory_match = re.fullmatch(
        r"remember that (.+)",
        question,
        re.IGNORECASE
    )

    if memory_match:

        save_memory(memory_match.group(1))

        reply = "I'll remember that!"

        respond(reply)

        save_message("You", question)
        save_message("Bot", reply)

        continue


    # REMEMBER USER NAME

    match = re.search(
        r"my name is ([a-zA-Z]+)",
        question,
        re.IGNORECASE
    )

    if match:

        user_name = match.group(1)

        with open("user_name.txt", "w", encoding="utf-8") as file:
            file.write(user_name)

        respond("Nice to meet you, " + user_name + "!")


    # LOAD PREVIOUS HISTORY

    previous_history = load_history()


    # SAVE CURRENT QUESTION

    save_message("You", question)


    # LOAD SAVED MEMORY

    saved_memory = load_memory()


    # PREPARE PROMPT

    prompt = f"""

    User's name: {user_name}

    Important information about the user:
    {saved_memory}

    Previous conversation history:
    {previous_history}

    Current question:
    {question}

    Reply in a friendly, natural and supportive way.

    Use simple English and explain step by step when needed.

    """


    # SEND QUESTION TO GEMINI

    for attempt in range(3):

        try:

            response = chat.send_message(prompt)

            reply = response.text

            respond(reply)

            save_message("Bot", reply)

            break


        except Exception as e:

            if attempt < 2:

                print("Gemini is busy. Trying again...")

                time.sleep(5)

            else:

                print("Sorry, Gemini is temporarily unavailable.")

                print("Error:", e)