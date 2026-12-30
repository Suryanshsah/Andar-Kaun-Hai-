"""Fixed safety steps. The app always shows this exact text and never generates it.

Based on New York City Emergency Management advice for building collapses:
https://home4.nyc.gov/site/em/ready/building-collapses-explosions.page
112 is India's emergency number.
TODO before real use: ask a trained rescuer to check this text, including the Hindi.
"""

STEPS = {
    "en": [
        "Move away from the building now.",
        "Call 112.",
        "Do not go inside or climb on the rubble.",
        "Do what the rescue team tells you.",
    ],
    "hi": [
        "इमारत से तुरंत दूर हट जाएँ।",
        "112 पर कॉल करें।",
        "अंदर न जाएँ और मलबे पर न चढ़ें।",
        "बचाव दल जो कहे, वही करें।",
    ],
}
