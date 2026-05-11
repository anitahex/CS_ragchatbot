def detect_lead(query):

    keywords = [
        "price",
        "buy",
        "purchase",
        "demo",
        "contact",
        "service",
        "support",
        "sales",
        "quote",
        "plan",
        "subscription",
        "trial",
        "upgrade",
        "downgrade",
        "cancel",
        "refund",
        "invoice",
        "billing",
        "payment",
        "cost",
        "fee",
        "charge",
        "offer",
        "discount",
        "deal",
        "proposal",
        "negotiation",
        "partnership",
        "collaboration",
        "opportunity",
        "lead",
        "customer",
        "client",
        "prospect",
        "ai bot",
        "artificial intelligence bot",
        "chatbot",
        "virtual assistant",
        "automated assistant",
        "conversational ai",
        "conversational agent",
        "customer support bot",
        "customer service bot",
        "sales bot",
        "marketing bot",
        "hr bot",
        "software",
        "platform",
        "solution"
    ]

    for word in keywords:

        if word in query.lower():

            print("Lead detected")

            return True

    return False