"""
ThreatScanAI: what a message asks the reader to do.

A single word such as "OTP", "invoice" or "today" says nothing about fraud: real banks send OTPs too. What gives a
scam away is the request (send me the code, pay a fee, install this app) and the pressure around it. Each signal
below looks for one such thing in English, Hinglish, Hindi and Gujarati, and combinations count for more.
"""

import re
from typing import Dict, List, NamedTuple, Tuple

_SECRET = (r"(?:\botps?\b|one[- ]?time[- ]?(?:password|passcode|code|pin)|(?:verification|security|auth|login) code"
           r"|\d[- ]?digit (?:code|pin|number)|\bupi pin\b|\bpin\b|\bpasswords?\b|\bcvv\b|\bcard number\b|\bcredentials\b"
           r"|ओटीपी|पिन|पासवर्ड|ઓટીપી|પિન|પાસવર્ડ)")
_PASS_ON = (r"(?:(?<!will )(?<!we )\b(?:share|send|tell|give|forward|read out|reply with|provide|bhejo|bhej do|bhejiye|batao"
            r"|bataiye|bata do|share karo|share karein)\b|भेजें|भेजो|भेज दें|बताएं|बताओ|शेयर करें|साझा करें"
            r"|મોકલો|આપો|જણાવો|શેર કરો)")
_ENTER = r"(?:\b(?:enter|submit|type|daalo|dalo|daaliye)\b|डालें|दर्ज करें|દાખલ કરો|નાખો)"
_MONEY = (r"(?:₹|£|\brs\b\.?|\binr\b|\$|\brupees?\b|\bfees?\b|\bmoney\b|\bpaisa\b|\bpaise\b|\bpayment\b|\bamount\b|\bcharges?\b"
          r"|\bdeposit\b|\bbeneficiary\b|\binvoice\b|\bbill\b|\b\d{3,7}\b|रुपय|पैसे|फीस|शुल्क|भुगतान|રૂપિયા|પૈસા|ફી|ચુકવણી)")

SIGNALS: Dict[str, Tuple[float, str]] = {
    "ask_secret": (0.80, _PASS_ON + r"[^.!?\n]{0,60}" + _SECRET + "|" + _SECRET + r"[^.!?\n]{0,60}" + _PASS_ON),
    "enter_secret": (0.60, _ENTER + r"[^.!?\n]{0,50}" + _SECRET + "|" + _SECRET + r"[^.!?\n]{0,30}" + _ENTER),
    "verify": (0.30, r"\b(?:verify|confirm|update|validate|complete|re-?activate|link)\b\W+(?:[\w-]+\W+){0,4}?(?:accounts?|identity|kyc"
                     r"|pan|aadhaar|aadhar|details|password|bank|billing|mailbox)\b|\bkyc\b[^.!?\n]{0,40}\b(?:update|expire[ds]?|pending)\b"
                     r"|\bverify (?:now|karo|karein)\b|सत्यापित कर|केवाईसी अपडेट|kyc अपडेट|વિગતો અપડેટ|ઓળખ ચકાસો|એકાઉન્ટ ચકાસો|ચકાસણી કરો"),
    "pay": (0.35, r"\b(?:pay|send|transfer|deposit|buy|purchase|make a payment|bhejo|bhej do)\b[^.!?\n]{0,40}?" + _MONEY +
                  r"|\bbill payment karo\b|" + _MONEY + r"[^.!?\n]{0,30}(?:भेजें|भेजो|जमा करें|મોકલો)|भुगतान कर|ચુકવણી (?:નહીં|કરો|માટે)"),
    "gift_card": (0.55, r"\b(?:buy|purchase|get|send|need|arrange)\b[^.!?\n]{0,40}\b(?:gift ?cards?|gift ?vouchers?|vouchers?)\b"),
    "threat": (0.40, r"\b(?:accounts?|a/c|sim|card|kyc|net ?banking|yono|services?|number|connection|mailbox|wallet|upi|electricity|power"
                     r"|bijli)\b[^.!?\n]{0,50}\b(?:suspend\w*|block\w*|clos(?:ed?|ure)|deactivat\w*|terminat\w*|delet\w*|disconnect\w*|restrict\w*"
                     r"|expired?|locked|cut|kat jaye\w*|band ho)\b|\blosing access\b|बंद हो|ब्लॉक|निलंबित|कट जाए|બંધ થ|બ્લોક|સ્થગિત|કાપી"),
    "police": (0.45, r"\b(?:you|u)\b[^.!?\n]{0,25}\barrest(?:ed)?\b|\bavoid (?:an )?arrest\b|\barrest warrant\b|\blegal action\b|\bcase (?:is |has been )?registered\b|\bdigital arrest\b"
                     r"|गिरफ्तार|ધરપકડ"),
    "urgent": (0.15, r"\burgent(?:ly)?\b|\bimmediate(?:ly)?\b|\bwithin (?:the next )?\d+ ?(?:hours?|hrs?|minutes?)\b|\bin 24 hours\b|\b24h\b"
                     r"|\bright away\b|\basap\b|\bact now\b|\blast (?:chance|warning)\b|\bfinal (?:notice|warning)\b|\bturant\b|\bjaldi\b"
                     r"|\baaj hi\b|\baaj raat\b|तुरंत|तात्कालिक|आज ही|24 घंटे|તાત્કાલિક|તરત|આજે જ|છેલ્લી ચેતવણી|૨૪ કલાક|24 કલાક"),
    "reward": (0.40, r"\blottery\b|\blucky draw\b|\bjackpot\b|\bspin wheel\b|\b25 lakh\b|\blakh jeet\w*\b|\bclaim (?:your |the )?(?:prize|reward|gift|refund)"
                     r"|\bcongrat\w*\b[^\n]{0,40}\bwon\b|\byou(?:'ve| have)? won\b(?!')|\b(?:cash|bonus|guaranteed) (?:prize|award|reward)\b"
                     r"|\b(?:won|win|awarded|selected)\b[^.!?\n]{0,40}(?:£|₹|\brs\b|\$|\bprize\b|\bcash\b|\bvouchers?\b)|\b(?:receive|get) your refund\b|\bclick to refund\b"
                     r"|इनाम|लॉटरी|जीते हैं|रिफंड|ઇનામ|લોટરી|રિફંડ"),
    "install": (0.30, r"\b(?:install|download)\b[^.!?\n]{0,40}\b(?:app|application|apk)\b|\.apk\b|ऐप डाउनलोड|એપ ડાઉનલોડ"),
    "remote_access": (0.55, r"\banydesk\b|\bteam ?viewer\b|\bquick ?support\b|\baccessibility permissions?\b"),
    "job": (0.35, r"\bwork from home\b|\bpart[- ]?time job\b|\bearn\b[^.!?\n]{0,25}\b(?:daily|per day|a day|every day)\b|\bdaily payout\b"
                  r"|\bghar baithe\b|घर बैठे|रोजाना कमा|પાર્ટ ટાઇમ|રોજના કમા"),
    "secrecy": (0.25, r"\bkeep\b[^.!?\n]{0,30}\b(?:confidential|secret|between us)\b|\b(?:do not|don'?t)\b[^.!?\n]{0,12}\b(?:tell|inform|call|contact"
                      r"|discuss|verify)\b|\b(?:can ?not|can'?t) talk\b|\bin a meeting\b|संपर्क न कर|किसी को न बता|કોઈને (?:ન|કહેશો)"),
    "authority": (0.15, r"\b(?:ceo|cfo|managing director|boss|cbi|customs officer|cyber ?crime|narcotics|police officer|bank executive"
                        r"|support agent)\b|सपोर्ट एजेंट"),
    "new_contact": (0.25, r"\b(?:new|changed)\b[^.!?\n]{0,15}\b(?:number|bank account|account details|beneficiary|bank details)\b"
                          r"|\b(?:lost|broke|damaged) my phone\b|\bphone (?:is |got )?(?:broke|broken|lost)\b"),
    "parcel": (0.10, r"\b(?:parcel|package|courier|shipment|customs duty|india post)\b|पार्सल|कस्टम ड्यूटी|પાર્સલ|કસ્ટમ ડ્યુટી"),
    "claim_by_phone": (0.35, r"\b(?:claim|prize|award\w*|won|winner|reward)\b[^\n]{0,90}\b(?:call|text|txt|sms|whatsapp)\b[^\n]{0,25}\d{5,}"
                               r"|\b(?:call|text|txt|sms|whatsapp)\b[^\n]{0,40}\d{5,}[^\n]{0,60}\b(?:claim|prize|award\w*|won|winner|reward)\b"),
    "call_number": (0.10, r"\bcall\b[^.!?\n]{0,30}(?<!\d)[6-9]\d{9}(?!\d)|(?<!\d)[6-9]\d{9}(?!\d)[^.!?\n]{0,20}\bcall\b"),
    "offer": (0.25, r"\b\d{1,2} ?% off\b|\b(?:special|limited|exclusive) offer\b|\bdiscounts?\b|\bshop now\b|\bfree gift\b|ऑफर|ઓફર|ડિસ્કાઉન્ટ"),
    "shared_file": (0.20, r"\bshared (?:a |this )?(?:document|file)\b|\b(?:document|file) (?:has been |was )?shared\b|\bdocusign\b"),
}
_COMPILED = {name: (weight, re.compile(pattern)) for name, (weight, pattern) in SIGNALS.items()}

# Two signals together that describe a known trick
_COMBINATIONS = [
    ({"pay", "parcel"}, 0.60),        # small "delivery fee"
    ({"pay", "reward"}, 0.60),        # pay to receive a prize
    ({"pay", "job"}, 0.50),           # pay to get a job
    ({"pay", "secrecy"}, 0.50),       # fake boss or fake police
    ({"pay", "new_contact"}, 0.55),   # changed bank details, "new number"
    ({"pay", "police"}, 0.50),
    ({"reward", "claim_by_phone"}, 0.40),
    ({"gift_card", "secrecy"}, 0.40),
    ({"gift_card", "authority"}, 0.40),
    ({"threat", "verify"}, 0.35),
    ({"threat", "urgent"}, 0.20),
    ({"threat", "call_number"}, 0.45),
    ({"install", "urgent"}, 0.40),
    ({"install", "reward"}, 0.55),
    ({"remote_access", "reward"}, 0.50),
    ({"remote_access", "install"}, 0.40),
]

# Honest safety advice. Removed first, otherwise "do not share this OTP" reads as a request for the OTP.
_SAFETY_ADVICE = re.compile(
    r"\b(?:do not|don'?t|never|please do not)\s+(?:share|disclose|forward|reveal|send|give)\b(?![^.!?\n]*\b(?:except|unless|only|but)\b)[^.!?\n]*"
    r"|\b(?:never|does not|will not|do not|won'?t)\s+asks?\b[^.!?\n]*"
    r"|[^.!?।\n]{0,80}(?:शेयर|साझा) न करें|[^.!?\n]{0,80}શેર (?:ન|ના) કરો|[^.!?\n]{0,80}\bshare (?:na|mat) kar\w*")
# "482913 is your OTP" / "Your OTP for login is 482913"
_OTP_DELIVERY = re.compile(r"(?<!\d)\d{4,8}(?!\d)[^.!?\n]{0,40}" + _SECRET + "|" + _SECRET + r"[^.!?\n]{0,50}(?<!\d)\d{4,8}(?!\d)")
_CASH_ON_DELIVERY = re.compile(r"\bcash on delivery\b|\bcod\b")


class MessageSignals(NamedTuple):
    found: List[str]
    probability: float
    delivers_otp: bool


def read_signals(text: str) -> MessageSignals:
    lower = _SAFETY_ADVICE.sub(" ", text.lower().replace("’", "'"))
    found = {name for name, (_, pattern) in _COMPILED.items() if pattern.search(lower)}
    delivers_otp = bool(_OTP_DELIVERY.search(lower)) and "ask_secret" not in found
    if delivers_otp:
        found.discard("enter_secret")  # "enter 482913 to log in" is how a real OTP works
    if "gift_card" in found:
        found.add("pay")
    if "parcel" in found and _CASH_ON_DELIVERY.search(lower):
        found.discard("pay")  # paying at the door for something you ordered
    combinations = [weight for names, weight in _COMBINATIONS if names <= found]
    safe = 0.95
    for weight in [_COMPILED[name][0] for name in found] + combinations:
        safe *= 1 - weight
    return MessageSignals(sorted(found), round(min(0.98, 1 - safe), 2), delivers_otp)
