"""
Local knowledge base for WarRoom AI.

Contains curated topic-specific notes, search aliases
and general strategic evaluation guidelines.

No external cloud service is required.
"""


KNOWLEDGE_BASE = {

    "ev": [
        "Electric Vehicle Infrastructure",
        "Government subsidies",
        "Energy transition"
    ],

    "japan": [
        "Ageing population",
        "Strong sustainability policies",
        "Advanced infrastructure"
    ],

    "india": [
        "Large population",
        "Rapid urbanization",
        "Government incentives"
    ],

    "startup": [
        "Funding risk",
        "Scalability opportunity",
        "Market competition"
    ],

    "healthcare": [
        "Patient safety",
        "Privacy compliance",
        "Accessibility"
    ],

    "education": [
        "Digital inclusion",
        "Accessibility",
        "Scalability"
    ],

    "ai": [
        "Responsible AI",
        "Ethics",
        "Data privacy"
    ]

}


TOPIC_ALIASES = {

    "ev": "electric vehicle electric vehicles",

    "india": "indian india",

    "japan": "japanese japan",

    "startup": "startups entrepreneurship business",

    "healthcare": "health medical hospital",

    "education": "school college university",

    "ai": "artificial intelligence machine learning"

}


GENERAL_CONTEXT = [

    "Evaluate market opportunities",

    "Evaluate financial feasibility",

    "Evaluate scalability",

    "Evaluate compliance risks",

    "Evaluate operational risks",

    "Evaluate long-term sustainability"

]
