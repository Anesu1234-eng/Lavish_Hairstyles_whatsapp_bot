from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
from dotenv import load_dotenv
import re
import os
from datetime import datetime

# Load environment variables
load_dotenv()

# Flask app
app = Flask("Lavish_Hairstyles_Bot")

# Twilio client
client = Client(os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN"))
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER")

# FAQ dictionary
FAQ = {
    "silk press": "A Silk Press ranges between $20 to $40 depending on length and texture 💇🏽‍♀️",
    "keratin": "Keratin treatment ranges between $90 to $300 depending on length, texture, and product used 💆🏽‍♀️",
    "k tip": "To get a price for *K-Tip extensions*, you need a consultation first. Consultation is free. After consultation, if happy with the price, a $200 non-refundable deposit is required 💅🏽",
    "treatments": "Treatments range from $20 to $50 depending on the product used 🌸",
    "sew in": "A sew-in costs $60 💇🏽‍♀️",
    "location": "We are located at *26 Rhodesville Avenue, Greendale* 📍",
    "silk press duration": "A Silk Press lasts 1–2 weeks depending on your home care 🕒"
}

@app.route("/")
def home():
    return "Lavish Hairstyles WhatsApp Bot is running! 💅🏽"

@app.route("/whatsapp", methods=["POST"])
def whatsapp_reply():
    incoming_msg = request.values.get("Body", "").lower().strip()
    resp = MessagingResponse()
    from_number = request.values.get("From")

    # ----------------- GREETINGS -----------------
    greeting_patterns = r"\b(hi|hello|hey|hie|howdy|heya|yo|greetings|sup|what's up|good morning|good afternoon|good evening)\b"
    if re.search(greeting_patterns, incoming_msg, re.IGNORECASE):
        msg = resp.message()
        current_hour = datetime.now().hour
        time_greet = "Good morning" if current_hour < 12 else "Good afternoon" if current_hour < 18 else "Good evening"
        msg.body(
            f"💖 {time_greet}! Welcome to Lavish Hairstyles! Your Hair, Our Passion ✨\n\n"
            "You can ask about our services or request the catalogue."
                "You can ask about:\n"
        "- silk press\n"
        "- keratin\n"
        "- k tip\n"
        "- treatments\n"
        "- sew in\n"
        "- location\n"
        "- appointment\n"
        "- catalogue"
        )
        msg.media(f"{request.url_root}static/logo.jpeg")
        return str(resp)

    # ----------------- CATALOGUE -----------------
    if "catalogue" in incoming_msg or "catalog" in incoming_msg:
        # First message with text + first image
        msg = resp.message()
        msg.body("✨ *Lavish Hairstyles* ✨\n\nHere’s our latest hairstyle catalogue 💖")
        msg.media(f"{request.url_root}static/catalogue1.jpeg")

        # Send remaining images via Twilio REST API
        for i in range(2, 4):
            try:
                client.messages.create(
                    from_=TWILIO_WHATSAPP_NUMBER,
                    to=from_number,
                    media_url=f"{request.url_root}static/catalogue{i}.jpeg"
                )
            except Exception as e:
                print(f"Error sending catalogue image {i}: {e}")
        return str(resp)

    # ----------------- APPOINTMENT -----------------
    if "appointment" in incoming_msg or "book" in incoming_msg or "schedule" in incoming_msg:
        msg = resp.message()
        msg.body(
            " *Booking Appointment*\n\n"
            "To book an appointment, please reply with your name and preferred date/time.\n"
            "Example:\n*Name: Tadiwa*\n*Date: 26/10/2025*\n*Time: 10:00 AM*"
        )
        return str(resp)

    # ----------------- FAQ / SERVICES -----------------
    for keyword, answer in FAQ.items():
        if keyword in incoming_msg:
            msg = resp.message()
            msg.body(f"✨ *Lavish Hairstyles* ✨\n\n{answer}")
            return str(resp)

    # ----------------- DEFAULT -----------------
    msg = resp.message()
    msg.body(
        "💖 *Lavish Hairstyles WhatsApp Assistant* 💖\n\n"
        "Welcome to Lavish Hairstyles! How can we pamper your hair today? ✨\n\n"
        "You can ask about:\n"
        "- silk press\n"
        "- keratin\n"
        "- k tip\n"
        "- treatments\n"
        "- sew in\n"
        "- location\n"
        "- appointment\n"
        "- catalogue"
    )
    return str(resp)

# ----------------- RUN SERVER -----------------
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
