def is_follow_up_question(message: str) -> bool:
    if not message:
        return False

    msg = message.lower().strip()

    follow_up_phrases = [
        "should i",
        "can i",
        "is it okay",
        "is this okay",
        "should i avoid",
        "can i eat",
        "is it safe",
        "what about",
        "then what",
        "so can",
        "is that fine"
    ]


    if len(msg.split()) <= 6:
        return True

    return any(phrase in msg for phrase in follow_up_phrases)
