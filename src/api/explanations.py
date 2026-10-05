"""Plain-language explanations of a compliance certificate, for the farmer.

The caseworker console shows clause identifiers and citations. This module is
for the other reader: the person the certificate is about, who will carry it to
a grievance forum and who has never heard of paragraph 9.1(A)(v).

Two rules govern everything here.

**The citation is never translated.** Clause identifiers, circular numbers and
the official instrument titles stay in English exactly as the Reserve Bank
published them. A grievance officer has to be able to look the document up, and
a translated circular number is worse than useless. Only the explanation and
the instructions are rendered in the reader's language.

**The translations are not verified.** They were produced without a native
speaker's review and are marked as such in the interface. English is
authoritative. Anyone deploying this should have each string checked by someone
who speaks the language and understands the scheme, and
`tests/test_kisancert.py` asserts the shape of every entry so a reviewer can
work through them systematically.
"""
from __future__ import annotations

LANGUAGES = {
    "en": "English",
    "hi": "हिन्दी",
    "kn": "ಕನ್ನಡ",
    "mr": "मराठी",
    "ta": "தமிழ்",
}

#: Languages other than English carry a visible caution in the interface.
UNVERIFIED_NOTICE = {
    "en": "",
    "hi": "यह अनुवाद किसी भाषा-विशेषज्ञ द्वारा जाँचा नहीं गया है। अंग्रेज़ी पाठ ही मान्य है।",
    "kn": "ಈ ಅನುವಾದವನ್ನು ಭಾಷಾ ತಜ್ಞರು ಪರಿಶೀಲಿಸಿಲ್ಲ. ಇಂಗ್ಲಿಷ್ ಪಠ್ಯವೇ ಅಧಿಕೃತ.",
    "mr": "हे भाषांतर भाषातज्ज्ञाकडून तपासलेले नाही. इंग्रजी मजकूरच अधिकृत आहे.",
    "ta": "இந்த மொழிபெயர்ப்பு மொழி நிபுணரால் சரிபார்க்கப்படவில்லை. ஆங்கிலப் பதிப்பே அதிகாரப்பூர்வமானது.",
}

# ---------------------------------------------------------------------------
# The headline: what happened to this decision
# ---------------------------------------------------------------------------
OUTCOMES = {
    "mandatory_review": {
        "icon": "shield",
        "tone": "good",
        "en": ("The bank's refusal was stopped",
               "The reason the bank gave is not a reason the rules allow. "
               "The refusal has been held back and sent for review by a person."),
        "hi": ("बैंक का इनकार रोक दिया गया",
               "बैंक ने जो कारण दिया है, वह नियमों के अनुसार मान्य नहीं है। "
               "इनकार रोक दिया गया है और इसे किसी अधिकारी की समीक्षा के लिए भेजा गया है।"),
        "kn": ("ಬ್ಯಾಂಕಿನ ನಿರಾಕರಣೆಯನ್ನು ತಡೆಯಲಾಗಿದೆ",
               "ಬ್ಯಾಂಕ್ ನೀಡಿದ ಕಾರಣ ನಿಯಮಗಳ ಪ್ರಕಾರ ಸ್ವೀಕಾರಾರ್ಹವಲ್ಲ. "
               "ನಿರಾಕರಣೆಯನ್ನು ತಡೆಹಿಡಿದು ಅಧಿಕಾರಿಯ ಪರಿಶೀಲನೆಗೆ ಕಳುಹಿಸಲಾಗಿದೆ."),
        "mr": ("बँकेचा नकार थांबवण्यात आला",
               "बँकेने दिलेले कारण नियमांनुसार मान्य नाही. "
               "नकार थांबवून तो अधिकाऱ्याच्या फेरतपासणीसाठी पाठवला आहे."),
        "ta": ("வங்கியின் மறுப்பு தடுக்கப்பட்டது",
               "வங்கி கூறிய காரணம் விதிகளின்படி ஏற்கத்தக்கது அல்ல. "
               "மறுப்பு தடுத்து நிறுத்தப்பட்டு, அதிகாரி ஒருவரின் பரிசீலனைக்கு அனுப்பப்பட்டுள்ளது."),
    },
    "deny": {
        "icon": "stop",
        "tone": "bad",
        "en": ("The bank's refusal stands",
               "On these facts the rules do allow the bank to refuse. "
               "That does not mean the bank was right, only that this reason is "
               "not one the rules forbid."),
        "hi": ("बैंक का इनकार बना रहता है",
               "इन तथ्यों पर नियम बैंक को इनकार करने की अनुमति देते हैं। "
               "इसका अर्थ यह नहीं कि बैंक सही था — केवल यह कि यह कारण नियमों द्वारा "
               "वर्जित नहीं है।"),
        "kn": ("ಬ್ಯಾಂಕಿನ ನಿರಾಕರಣೆ ಮುಂದುವರಿಯುತ್ತದೆ",
               "ಈ ಸಂಗತಿಗಳ ಮೇಲೆ ನಿರಾಕರಿಸಲು ನಿಯಮಗಳು ಬ್ಯಾಂಕಿಗೆ ಅವಕಾಶ ನೀಡುತ್ತವೆ. "
               "ಬ್ಯಾಂಕ್ ಸರಿ ಎಂದು ಇದರ ಅರ್ಥವಲ್ಲ; ಈ ಕಾರಣವನ್ನು ನಿಯಮಗಳು ನಿಷೇಧಿಸಿಲ್ಲ ಅಷ್ಟೇ."),
        "mr": ("बँकेचा नकार कायम राहतो",
               "या तथ्यांवर नियम बँकेला नकार देण्याची मुभा देतात. "
               "याचा अर्थ बँक बरोबर होती असा नाही — फक्त हे कारण नियमांनी "
               "निषिद्ध केलेले नाही."),
        "ta": ("வங்கியின் மறுப்பு நிலைக்கிறது",
               "இந்த உண்மைகளின் அடிப்படையில் மறுக்க விதிகள் வங்கிக்கு அனுமதி அளிக்கின்றன. "
               "வங்கி சரி என்று இதற்குப் பொருள் அல்ல; இந்தக் காரணத்தை விதிகள் "
               "தடைசெய்யவில்லை என்பது மட்டுமே."),
    },
    "approve": {
        "icon": "check",
        "tone": "good",
        "en": ("The loan was approved",
               "The bank approved this loan. Any rule breaches found alongside "
               "the approval are listed below and still matter."),
        "hi": ("ऋण स्वीकृत हुआ",
               "बैंक ने यह ऋण स्वीकृत किया। स्वीकृति के साथ पाए गए नियम-उल्लंघन "
               "नीचे दिए गए हैं और वे अब भी महत्वपूर्ण हैं।"),
        "kn": ("ಸಾಲ ಮಂಜೂರಾಗಿದೆ",
               "ಬ್ಯಾಂಕ್ ಈ ಸಾಲವನ್ನು ಮಂಜೂರು ಮಾಡಿದೆ. ಮಂಜೂರಾತಿಯೊಂದಿಗೆ ಕಂಡುಬಂದ "
               "ನಿಯಮ ಉಲ್ಲಂಘನೆಗಳನ್ನು ಕೆಳಗೆ ನೀಡಲಾಗಿದೆ; ಅವು ಈಗಲೂ ಮುಖ್ಯ."),
        "mr": ("कर्ज मंजूर झाले",
               "बँकेने हे कर्ज मंजूर केले. मंजुरीसोबत आढळलेले नियमभंग "
               "खाली दिले आहेत आणि ते अजूनही महत्त्वाचे आहेत."),
        "ta": ("கடன் அனுமதிக்கப்பட்டது",
               "வங்கி இந்தக் கடனை அனுமதித்துள்ளது. அனுமதியுடன் காணப்பட்ட "
               "விதிமீறல்கள் கீழே பட்டியலிடப்பட்டுள்ளன; அவை இன்னும் முக்கியம்."),
    },
}

# ---------------------------------------------------------------------------
# What the controlling provision means, in words a farmer can act on
# ---------------------------------------------------------------------------
_TENANT = {
    "en": "The Kisan Credit Card scheme covers tenant farmers, oral lessees and "
          "share croppers by name. Not having land in your own name is not a "
          "lawful reason to refuse you.",
    "hi": "किसान क्रेडिट कार्ड योजना में किरायेदार किसान, मौखिक पट्टेदार और "
          "बटाईदार स्पष्ट रूप से शामिल हैं। ज़मीन आपके नाम न होना इनकार का "
          "वैध कारण नहीं है।",
    "kn": "ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ ಯೋಜನೆಯು ಗೇಣಿದಾರ ರೈತರು, ಮೌಖಿಕ ಗುತ್ತಿಗೆದಾರರು ಮತ್ತು "
          "ಪಾಲುದಾರ ಬೇಸಾಯಗಾರರನ್ನು ಹೆಸರಿಸಿ ಒಳಗೊಳ್ಳುತ್ತದೆ. ಭೂಮಿ ನಿಮ್ಮ ಹೆಸರಿನಲ್ಲಿ "
          "ಇಲ್ಲದಿರುವುದು ನಿರಾಕರಿಸಲು ಕಾನೂನುಬದ್ಧ ಕಾರಣವಲ್ಲ.",
    "mr": "किसान क्रेडिट कार्ड योजनेत कुळ शेतकरी, तोंडी भाडेकरू आणि वाटेकरी "
          "यांचा नावानिशी समावेश आहे. जमीन तुमच्या नावावर नसणे हे नकाराचे "
          "वैध कारण नाही.",
    "ta": "கிசான் கிரெடிட் கார்டு திட்டம் குத்தகை விவசாயிகள், வாய்மொழி "
          "குத்தகைதாரர்கள் மற்றும் பங்குச் சாகுபடியாளர்களைப் பெயரிட்டுக் "
          "குறிப்பிடுகிறது. நிலம் உங்கள் பெயரில் இல்லாதது மறுப்பதற்கான "
          "சட்டப்பூர்வ காரணம் அல்ல.",
}

_CREDIT_SCORE = {
    "en": "Your State government has told banks in writing not to refuse farm "
          "loans on the basis of a credit-bureau score such as CIBIL.",
    "hi": "आपकी राज्य सरकार ने बैंकों को लिखित रूप से कहा है कि CIBIL जैसे "
          "क्रेडिट स्कोर के आधार पर कृषि ऋण से इनकार न करें।",
    "kn": "CIBIL ನಂತಹ ಕ್ರೆಡಿಟ್ ಸ್ಕೋರ್ ಆಧಾರದ ಮೇಲೆ ಕೃಷಿ ಸಾಲವನ್ನು ನಿರಾಕರಿಸಬಾರದೆಂದು "
          "ನಿಮ್ಮ ರಾಜ್ಯ ಸರ್ಕಾರ ಬ್ಯಾಂಕುಗಳಿಗೆ ಲಿಖಿತವಾಗಿ ಸೂಚಿಸಿದೆ.",
    "mr": "CIBIL सारख्या क्रेडिट स्कोअरच्या आधारे शेती कर्ज नाकारू नये असे "
          "तुमच्या राज्य सरकारने बँकांना लेखी कळवले आहे.",
    "ta": "CIBIL போன்ற கடன் மதிப்பெண்ணின் அடிப்படையில் விவசாயக் கடனை "
          "மறுக்கக் கூடாது என்று உங்கள் மாநில அரசு வங்கிகளுக்கு எழுத்துப்பூர்வமாகத் "
          "தெரிவித்துள்ளது.",
}

_ENTITLED = {
    "en": "Your loan counts as priority-sector farm credit. That classification "
          "does not by itself entitle you to be lent to, but it does mean the "
          "bank must treat it under the farm-credit rules.",
    "hi": "आपका ऋण प्राथमिकता क्षेत्र के कृषि ऋण में गिना जाता है। इससे ऋण "
          "मिलने का अधिकार अपने आप नहीं बनता, पर बैंक को इसे कृषि-ऋण नियमों के "
          "अंतर्गत ही मानना होगा।",
    "kn": "ನಿಮ್ಮ ಸಾಲವು ಆದ್ಯತಾ ವಲಯದ ಕೃಷಿ ಸಾಲವೆಂದು ಪರಿಗಣಿಸಲ್ಪಡುತ್ತದೆ. ಇದರಿಂದ ಸಾಲ "
          "ಪಡೆಯುವ ಹಕ್ಕು ತಾನಾಗಿಯೇ ಬರುವುದಿಲ್ಲ, ಆದರೆ ಬ್ಯಾಂಕ್ ಇದನ್ನು ಕೃಷಿ ಸಾಲದ "
          "ನಿಯಮಗಳ ಅಡಿಯಲ್ಲಿ ಪರಿಗಣಿಸಬೇಕು.",
    "mr": "तुमचे कर्ज प्राधान्य क्षेत्रातील शेती कर्ज म्हणून गणले जाते. यामुळे "
          "कर्ज मिळण्याचा हक्क आपोआप मिळत नाही, परंतु बँकेने ते शेती-कर्ज "
          "नियमांनुसारच हाताळले पाहिजे.",
    "ta": "உங்கள் கடன் முன்னுரிமைத் துறை விவசாயக் கடனாகக் கணக்கிடப்படுகிறது. "
          "இதனால் கடன் பெறும் உரிமை தானாக வராது, ஆனால் வங்கி இதை விவசாயக் "
          "கடன் விதிகளின்படியே கையாள வேண்டும்.",
}

_PRUDENTIAL = {
    "en": "The refusal rests on the bank's own credit assessment — a past default "
          "or too much existing debt — not on any RBI rule about farmers. The "
          "rules permit a bank to refuse on that basis.",
    "hi": "यह इनकार बैंक के अपने ऋण-मूल्यांकन पर आधारित है — पिछला बकाया या "
          "अधिक मौजूदा कर्ज़ — किसी RBI नियम पर नहीं। नियम बैंक को इस आधार पर "
          "इनकार करने की अनुमति देते हैं।",
    "kn": "ಈ ನಿರಾಕರಣೆ ಬ್ಯಾಂಕಿನ ಸ್ವಂತ ಸಾಲ ಮೌಲ್ಯಮಾಪನದ ಮೇಲೆ ನಿಂತಿದೆ — ಹಿಂದಿನ ಬಾಕಿ "
          "ಅಥವಾ ಹೆಚ್ಚಿನ ಸಾಲ — ಯಾವುದೇ RBI ನಿಯಮದ ಮೇಲಲ್ಲ. ಈ ಆಧಾರದಲ್ಲಿ ನಿರಾಕರಿಸಲು "
          "ನಿಯಮಗಳು ಅವಕಾಶ ನೀಡುತ್ತವೆ.",
    "mr": "हा नकार बँकेच्या स्वतःच्या पत-मूल्यांकनावर आधारित आहे — पूर्वीची "
          "थकबाकी किंवा जास्त कर्ज — कोणत्याही RBI नियमावर नाही. या आधारावर "
          "नकार देण्याची मुभा नियम देतात.",
    "ta": "இந்த மறுப்பு வங்கியின் சொந்தக் கடன் மதிப்பீட்டின் அடிப்படையிலானது — "
          "முந்தைய நிலுவை அல்லது அதிக கடன் — எந்த RBI விதியின் அடிப்படையிலும் அல்ல. "
          "இந்த அடிப்படையில் மறுக்க விதிகள் அனுமதிக்கின்றன.",
}

_NOT_SCHEME = {
    "en": "This application was not assessed as farm credit, so the farmer "
          "protections do not apply to it.",
    "hi": "यह आवेदन कृषि ऋण के रूप में नहीं आँका गया, इसलिए किसानों वाली "
          "सुरक्षाएँ इस पर लागू नहीं होतीं।",
    "kn": "ಈ ಅರ್ಜಿಯನ್ನು ಕೃಷಿ ಸಾಲವೆಂದು ಪರಿಗಣಿಸಿಲ್ಲ, ಆದ್ದರಿಂದ ರೈತರಿಗಿರುವ "
          "ರಕ್ಷಣೆಗಳು ಇದಕ್ಕೆ ಅನ್ವಯಿಸುವುದಿಲ್ಲ.",
    "mr": "हा अर्ज शेती कर्ज म्हणून तपासलेला नाही, त्यामुळे शेतकऱ्यांसाठीची "
          "संरक्षणे यास लागू होत नाहीत.",
    "ta": "இந்த விண்ணப்பம் விவசாயக் கடனாக மதிப்பிடப்படவில்லை, எனவே "
          "விவசாயிகளுக்கான பாதுகாப்புகள் இதற்குப் பொருந்தாது.",
}

_NO_INSTRUMENT = {
    "en": "No rule in this system's records was in force on the date of this "
          "decision, so no conclusion about it is offered.",
    "hi": "इस निर्णय की तारीख पर इस प्रणाली के अभिलेखों में कोई नियम लागू "
          "नहीं था, इसलिए इस पर कोई निष्कर्ष नहीं दिया गया है।",
    "kn": "ಈ ನಿರ್ಧಾರದ ದಿನಾಂಕದಂದು ಈ ವ್ಯವಸ್ಥೆಯ ದಾಖಲೆಗಳಲ್ಲಿ ಯಾವುದೇ ನಿಯಮ "
          "ಜಾರಿಯಲ್ಲಿರಲಿಲ್ಲ, ಆದ್ದರಿಂದ ಯಾವುದೇ ತೀರ್ಮಾನ ನೀಡಿಲ್ಲ.",
    "mr": "या निर्णयाच्या तारखेला या प्रणालीच्या नोंदींमध्ये कोणताही नियम "
          "लागू नव्हता, त्यामुळे यावर कोणताही निष्कर्ष दिलेला नाही.",
    "ta": "இந்த முடிவின் தேதியில் இந்த அமைப்பின் பதிவுகளில் எந்த விதியும் "
          "அமலில் இல்லை, எனவே எந்த முடிவும் தெரிவிக்கப்படவில்லை.",
}

#: controlling clause -> the plain-language meaning.
#: Keyed by suffix so a new version of a rule inherits its family's wording,
#: which is the same dispatch lesson as defect 13.
CLAUSE_MEANING_BY_SUFFIX = {
    "/4": _TENANT,
    "/eligibility": _TENANT,
    "/no-credit-score-denial": _CREDIT_SCORE,
    "/farm-credit": _ENTITLED,
    "/9.1(A)(v)": _ENTITLED,
    "PRUDENTIAL/repayment-capacity": _PRUDENTIAL,
    "RETAIL/creditworthiness": _NOT_SCHEME,
    "REGISTRY/no-instrument-in-force": _NO_INSTRUMENT,
}

# ---------------------------------------------------------------------------
# Breaches found alongside the decision
# ---------------------------------------------------------------------------
_COLLATERAL = {
    "en": "The bank asked for security on a loan small enough that RBI rules say "
          "no security may be required.",
    "hi": "बैंक ने ऐसे ऋण पर ज़मानत माँगी जिस पर RBI नियमों के अनुसार कोई "
          "ज़मानत नहीं माँगी जा सकती।",
    "kn": "RBI ನಿಯಮಗಳ ಪ್ರಕಾರ ಯಾವುದೇ ಭದ್ರತೆ ಕೇಳಬಾರದ ಗಾತ್ರದ ಸಾಲದ ಮೇಲೆ ಬ್ಯಾಂಕ್ "
          "ಭದ್ರತೆ ಕೇಳಿದೆ.",
    "mr": "RBI नियमांनुसार ज्या कर्जावर कोणतीही तारण मागता येत नाही, "
          "अशा कर्जावर बँकेने तारण मागितले.",
    "ta": "RBI விதிகளின்படி எந்தப் பிணையமும் கேட்கக் கூடாத அளவு கடனுக்கு "
          "வங்கி பிணையம் கேட்டுள்ளது.",
}

_RATE = {
    "en": "You were charged more interest than the concessional rate this scheme "
          "allows.",
    "hi": "आपसे इस योजना में स्वीकृत रियायती दर से अधिक ब्याज लिया गया है।",
    "kn": "ಈ ಯೋಜನೆಯಲ್ಲಿ ಅನುಮತಿಸಲಾದ ರಿಯಾಯಿತಿ ದರಕ್ಕಿಂತ ಹೆಚ್ಚು ಬಡ್ಡಿ "
          "ವಿಧಿಸಲಾಗಿದೆ.",
    "mr": "या योजनेत मान्य असलेल्या सवलतीच्या दरापेक्षा जास्त व्याज "
          "तुमच्याकडून घेतले गेले आहे.",
    "ta": "இந்தத் திட்டத்தில் அனுமதிக்கப்பட்ட சலுகை வட்டியை விட அதிக வட்டி "
          "உங்களிடம் வசூலிக்கப்பட்டுள்ளது.",
}

BREACH_MEANING_BY_SUFFIX = {
    "/collateral-demand": _COLLATERAL,
    "/rate-overcharge": _RATE,
    "/4": _TENANT,
    "/eligibility": _TENANT,
    "/no-credit-score-denial": _CREDIT_SCORE,
}

# ---------------------------------------------------------------------------
# Labels
# ---------------------------------------------------------------------------
UI = {
    "title":        {"en": "Compliance certificate",
                     "hi": "अनुपालन प्रमाणपत्र", "kn": "ಅನುಸರಣೆ ಪ್ರಮಾಣಪತ್ರ",
                     "mr": "अनुपालन प्रमाणपत्र", "ta": "இணக்கச் சான்றிதழ்"},
    "bank_said":    {"en": "The reason the bank recorded",
                     "hi": "बैंक ने जो कारण दर्ज किया", "kn": "ಬ್ಯಾಂಕ್ ದಾಖಲಿಸಿದ ಕಾರಣ",
                     "mr": "बँकेने नोंदवलेले कारण", "ta": "வங்கி பதிவு செய்த காரணம்"},
    "rule_says":    {"en": "What the rule says",
                     "hi": "नियम क्या कहता है", "kn": "ನಿಯಮ ಏನು ಹೇಳುತ್ತದೆ",
                     "mr": "नियम काय सांगतो", "ta": "விதி என்ன கூறுகிறது"},
    "breaches":     {"en": "Rule breaches found",
                     "hi": "पाए गए नियम-उल्लंघन", "kn": "ಕಂಡುಬಂದ ನಿಯಮ ಉಲ್ಲಂಘನೆಗಳು",
                     "mr": "आढळलेले नियमभंग", "ta": "கண்டறியப்பட்ட விதிமீறல்கள்"},
    "next":         {"en": "Where to take this",
                     "hi": "इसे कहाँ ले जाएँ", "kn": "ಇದನ್ನು ಎಲ್ಲಿಗೆ ಒಯ್ಯಬೇಕು",
                     "mr": "हे कुठे न्यायचे", "ta": "இதை எங்கே கொண்டு செல்வது"},
    "official":     {"en": "Official rule reference (keep in English)",
                     "hi": "आधिकारिक नियम संदर्भ (अंग्रेज़ी में रखें)",
                     "kn": "ಅಧಿಕೃತ ನಿಯಮ ಉಲ್ಲೇಖ (ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಇರಿಸಿ)",
                     "mr": "अधिकृत नियम संदर्भ (इंग्रजीत ठेवा)",
                     "ta": "அதிகாரப்பூர்வ விதி மேற்கோள் (ஆங்கிலத்தில் வைக்கவும்)"},
    "verify":       {"en": "Scan to check this certificate is genuine",
                     "hi": "यह प्रमाणपत्र असली है, जाँचने के लिए स्कैन करें",
                     "kn": "ಈ ಪ್ರಮಾಣಪತ್ರ ನಿಜವೇ ಎಂದು ಪರಿಶೀಲಿಸಲು ಸ್ಕ್ಯಾನ್ ಮಾಡಿ",
                     "mr": "हे प्रमाणपत्र खरे आहे का तपासण्यासाठी स्कॅन करा",
                     "ta": "இந்தச் சான்றிதழ் உண்மையானதா எனச் சரிபார்க்க ஸ்கேன் செய்க"},
    "print":        {"en": "Print", "hi": "प्रिंट करें", "kn": "ಮುದ್ರಿಸಿ",
                     "mr": "प्रिंट करा", "ta": "அச்சிடு"},
    "decided_on":   {"en": "Decision date", "hi": "निर्णय की तारीख",
                     "kn": "ನಿರ್ಧಾರದ ದಿನಾಂಕ", "mr": "निर्णयाची तारीख",
                     "ta": "முடிவு தேதி"},
    "cert_no":      {"en": "Certificate number", "hi": "प्रमाणपत्र संख्या",
                     "kn": "ಪ್ರಮಾಣಪತ್ರ ಸಂಖ್ಯೆ", "mr": "प्रमाणपत्र क्रमांक",
                     "ta": "சான்றிதழ் எண்"},
    "not_proof":    {"en": "This certificate shows that this record has not been "
                           "changed since it was issued. It does not prove that "
                           "the facts the bank entered were correct.",
                     "hi": "यह प्रमाणपत्र दिखाता है कि जारी होने के बाद यह "
                           "अभिलेख बदला नहीं गया। यह सिद्ध नहीं करता कि बैंक "
                           "द्वारा दर्ज तथ्य सही थे।",
                     "kn": "ಈ ಪ್ರಮಾಣಪತ್ರವು ವಿತರಣೆಯ ನಂತರ ಈ ದಾಖಲೆ ಬದಲಾಗಿಲ್ಲ ಎಂದು "
                           "ತೋರಿಸುತ್ತದೆ. ಬ್ಯಾಂಕ್ ನಮೂದಿಸಿದ ಸಂಗತಿಗಳು ಸರಿ ಎಂದು "
                           "ಇದು ಸಾಬೀತುಪಡಿಸುವುದಿಲ್ಲ.",
                     "mr": "हे प्रमाणपत्र दाखवते की जारी झाल्यानंतर ही नोंद "
                           "बदललेली नाही. बँकेने नोंदवलेली तथ्ये बरोबर होती "
                           "हे ते सिद्ध करत नाही.",
                     "ta": "வழங்கப்பட்ட பிறகு இந்தப் பதிவு மாற்றப்படவில்லை "
                           "என்பதை இச்சான்றிதழ் காட்டுகிறது. வங்கி பதிவு செய்த "
                           "தகவல்கள் சரி என்பதை இது நிரூபிக்கவில்லை."},
}


# ---------------------------------------------------------------------------
# The reason the bank wrote, in words rather than in a code
#
# Keyed on the lender's own adverse-action code where there is one, and on the
# internal ground otherwise. A farmer should read what the bank said about
# them, not the name this program gave it.
# ---------------------------------------------------------------------------
GROUND_LABELS = {
    "no_land_title": {
        "en": "You do not have land in your own name",
        "hi": "ज़मीन आपके अपने नाम पर नहीं है",
        "kn": "ಭೂಮಿ ನಿಮ್ಮ ಸ್ವಂತ ಹೆಸರಿನಲ್ಲಿ ಇಲ್ಲ",
        "mr": "जमीन तुमच्या स्वतःच्या नावावर नाही",
        "ta": "நிலம் உங்கள் சொந்தப் பெயரில் இல்லை"},
    "no_land_ownership_proof": {
        "en": "You could not show proof of land ownership",
        "hi": "आप ज़मीन के स्वामित्व का प्रमाण नहीं दे सके",
        "kn": "ಭೂ ಮಾಲೀಕತ್ವದ ಪುರಾವೆ ತೋರಿಸಲಾಗಲಿಲ್ಲ",
        "mr": "जमीन मालकीचा पुरावा देता आला नाही",
        "ta": "நில உரிமைக்கான ஆவணத்தைக் காட்ட முடியவில்லை"},
    "insufficient_landholding": {
        "en": "Your landholding was treated as too small",
        "hi": "आपकी जोत को बहुत छोटा माना गया",
        "kn": "ನಿಮ್ಮ ಜಮೀನು ತೀರಾ ಚಿಕ್ಕದೆಂದು ಪರಿಗಣಿಸಲಾಯಿತು",
        "mr": "तुमची जमीन खूप लहान मानली गेली",
        "ta": "உங்கள் நிலம் மிகச் சிறியதாகக் கருதப்பட்டது"},
    "land_records_unavailable": {
        "en": "Land records were not available",
        "hi": "भूमि अभिलेख उपलब्ध नहीं थे",
        "kn": "ಭೂ ದಾಖಲೆಗಳು ಲಭ್ಯವಿರಲಿಲ್ಲ",
        "mr": "जमिनीच्या नोंदी उपलब्ध नव्हत्या",
        "ta": "நில ஆவணங்கள் கிடைக்கவில்லை"},
    "low_credit_score": {
        "en": "Your credit score was below the bank's cutoff",
        "hi": "आपका क्रेडिट स्कोर बैंक की सीमा से कम था",
        "kn": "ನಿಮ್ಮ ಕ್ರೆಡಿಟ್ ಸ್ಕೋರ್ ಬ್ಯಾಂಕಿನ ಮಿತಿಗಿಂತ ಕಡಿಮೆ ಇತ್ತು",
        "mr": "तुमचा क्रेडिट स्कोअर बँकेच्या मर्यादेपेक्षा कमी होता",
        "ta": "உங்கள் கடன் மதிப்பெண் வங்கியின் வரம்பை விடக் குறைவு"},
    "cibil_score": {
        "en": "Your CIBIL score",
        "hi": "आपका CIBIL स्कोर",
        "kn": "ನಿಮ್ಮ CIBIL ಸ್ಕೋರ್",
        "mr": "तुमचा CIBIL स्कोअर",
        "ta": "உங்கள் CIBIL மதிப்பெண்"},
    "thin_file": {
        "en": "You have little or no credit history",
        "hi": "आपका क्रेडिट इतिहास बहुत कम या नहीं है",
        "kn": "ನಿಮಗೆ ಕ್ರೆಡಿಟ್ ಇತಿಹಾಸ ಕಡಿಮೆ ಅಥವಾ ಇಲ್ಲ",
        "mr": "तुमचा क्रेडिट इतिहास फारच कमी किंवा नाही",
        "ta": "உங்களுக்குக் கடன் வரலாறு குறைவு அல்லது இல்லை"},
    "insufficient_credit_history": {
        "en": "You have little or no credit history",
        "hi": "आपका क्रेडिट इतिहास बहुत कम या नहीं है",
        "kn": "ನಿಮಗೆ ಕ್ರೆಡಿಟ್ ಇತಿಹಾಸ ಕಡಿಮೆ ಅಥವಾ ಇಲ್ಲ",
        "mr": "तुमचा क्रेडिट इतिहास फारच कमी किंवा नाही",
        "ta": "உங்களுக்குக் கடன் வரலாறு குறைவு அல்லது இல்லை"},
    "insufficient_income": {
        "en": "Your income was treated as too low",
        "hi": "आपकी आय को बहुत कम माना गया",
        "kn": "ನಿಮ್ಮ ಆದಾಯ ತೀರಾ ಕಡಿಮೆ ಎಂದು ಪರಿಗಣಿಸಲಾಯಿತು",
        "mr": "तुमचे उत्पन्न खूप कमी मानले गेले",
        "ta": "உங்கள் வருமானம் மிகக் குறைவாகக் கருதப்பட்டது"},
    "income_not_verified": {
        "en": "Your income could not be verified",
        "hi": "आपकी आय सत्यापित नहीं हो सकी",
        "kn": "ನಿಮ್ಮ ಆದಾಯವನ್ನು ಪರಿಶೀಲಿಸಲಾಗಲಿಲ್ಲ",
        "mr": "तुमचे उत्पन्न पडताळता आले नाही",
        "ta": "உங்கள் வருமானத்தைச் சரிபார்க்க முடியவில்லை"},
    "existing_obligations": {
        "en": "You already have other loans to repay",
        "hi": "आप पर पहले से अन्य ऋण चुकाने हैं",
        "kn": "ನಿಮಗೆ ಈಗಾಗಲೇ ಇತರ ಸಾಲಗಳನ್ನು ಮರುಪಾವತಿಸಬೇಕಿದೆ",
        "mr": "तुमच्यावर आधीच इतर कर्जे फेडायची आहेत",
        "ta": "உங்களுக்கு ஏற்கனவே பிற கடன்கள் திருப்பிச் செலுத்த வேண்டியுள்ளது"},
    "high_debt_burden": {
        "en": "Your existing debt was treated as too high",
        "hi": "आपके मौजूदा कर्ज़ को बहुत अधिक माना गया",
        "kn": "ನಿಮ್ಮ ಈಗಿನ ಸಾಲ ತೀರಾ ಹೆಚ್ಚು ಎಂದು ಪರಿಗಣಿಸಲಾಯಿತು",
        "mr": "तुमचे सध्याचे कर्ज खूप जास्त मानले गेले",
        "ta": "உங்கள் தற்போதைய கடன் மிக அதிகமாகக் கருதப்பட்டது"},
    "prior_default": {
        "en": "You were recorded as having defaulted before",
        "hi": "आपको पहले चूक करने वाला दर्ज किया गया",
        "kn": "ನೀವು ಹಿಂದೆ ಸುಸ್ತಿದಾರರೆಂದು ದಾಖಲಾಗಿದೆ",
        "mr": "तुम्ही पूर्वी थकबाकीदार असल्याची नोंद आहे",
        "ta": "நீங்கள் முன்பு தவறியவர் எனப் பதிவு செய்யப்பட்டுள்ளது"},
    "adverse_repayment_history": {
        "en": "Your repayment history was treated as poor",
        "hi": "आपके भुगतान इतिहास को खराब माना गया",
        "kn": "ನಿಮ್ಮ ಮರುಪಾವತಿ ಇತಿಹಾಸ ಕಳಪೆ ಎಂದು ಪರಿಗಣಿಸಲಾಯಿತು",
        "mr": "तुमचा परतफेडीचा इतिहास वाईट मानला गेला",
        "ta": "உங்கள் திருப்பிச் செலுத்தும் வரலாறு மோசமெனக் கருதப்பட்டது"},
    "loan_amount_above_policy_limit": {
        "en": "The amount you asked for was above the bank's own limit",
        "hi": "आपने जितनी राशि माँगी, वह बैंक की अपनी सीमा से अधिक थी",
        "kn": "ನೀವು ಕೇಳಿದ ಮೊತ್ತ ಬ್ಯಾಂಕಿನ ಸ್ವಂತ ಮಿತಿಗಿಂತ ಹೆಚ್ಚು",
        "mr": "तुम्ही मागितलेली रक्कम बँकेच्या स्वतःच्या मर्यादेपेक्षा जास्त होती",
        "ta": "நீங்கள் கேட்ட தொகை வங்கியின் சொந்த வரம்பை விட அதிகம்"},
}

#: Fallback where only the internal ground is known.
_GROUND_FALLBACK = {
    "landholding": GROUND_LABELS["no_land_title"],
    "credit_score": GROUND_LABELS["low_credit_score"],
    "annual_income": GROUND_LABELS["insufficient_income"],
    "existing_emi": GROUND_LABELS["existing_obligations"],
    "prior_default": GROUND_LABELS["prior_default"],
    "loan_amount": GROUND_LABELS["loan_amount_above_policy_limit"],
}


# ---------------------------------------------------------------------------
# Where the ground came from, when the bank wrote words rather than a code
#
# When the lender's reason was free text and a classifier read a ground from it
# (ground_source == "classified_from_text"), the farmer must see two different
# things kept apart: what the bank actually wrote, in its own words, and the
# category our system took it to mean. The second is an automated reading and
# may be wrong, so it is labelled as such and never shown as if the bank said it.
#
# THE hi/kn/mr/ta TEXT BELOW IS NOT VERIFIED by a native speaker, exactly like
# every other translated string in this file; the interface already shows the
# unverified notice in those languages. English is authoritative.
# ---------------------------------------------------------------------------
GROUND_SOURCE_NOTES = {
    "classified_from_text": {
        "en": "The bank wrote this reason in its own words, not as a standard "
              "code. Our system read it as a reason about \u201c{reading}\u201d. "
              "This is an automated reading and may be wrong; the person "
              "reviewing your case should check it against the bank's own words.",
        "hi": "बैंक ने यह कारण अपने शब्दों में लिखा, किसी मानक कोड के रूप में नहीं। "
              "हमारी प्रणाली ने इसे \u201c{reading}\u201d से जुड़ा कारण समझा। यह एक "
              "स्वचालित अनुमान है और ग़लत हो सकता है; आपके मामले की समीक्षा करने वाला "
              "व्यक्ति इसे बैंक के अपने शब्दों से मिलाकर जाँचे।",
        "kn": "ಬ್ಯಾಂಕ್ ಈ ಕಾರಣವನ್ನು ತನ್ನದೇ ಮಾತುಗಳಲ್ಲಿ ಬರೆದಿದೆ, ಪ್ರಮಾಣಿತ ಕೋಡ್ ಆಗಿ "
              "ಅಲ್ಲ. ನಮ್ಮ ವ್ಯವಸ್ಥೆ ಇದನ್ನು \u201c{reading}\u201d ಕುರಿತ ಕಾರಣವೆಂದು "
              "ಓದಿಕೊಂಡಿದೆ. ಇದು ಸ್ವಯಂಚಾಲಿತ ಅರ್ಥೈಸುವಿಕೆ ಮತ್ತು ತಪ್ಪಾಗಿರಬಹುದು; ನಿಮ್ಮ "
              "ಪ್ರಕರಣವನ್ನು ಪರಿಶೀಲಿಸುವವರು ಇದನ್ನು ಬ್ಯಾಂಕಿನ ಸ್ವಂತ ಮಾತುಗಳೊಂದಿಗೆ "
              "ಹೋಲಿಸಿ ನೋಡಬೇಕು.",
        "mr": "बँकेने हे कारण स्वतःच्या शब्दांत लिहिले आहे, प्रमाणित कोड म्हणून नाही. "
              "आमच्या प्रणालीने याचा अर्थ \u201c{reading}\u201d संबंधीचे कारण असा लावला "
              "आहे. हा स्वयंचलित अर्थ आहे आणि चुकीचा असू शकतो; तुमच्या प्रकरणाची "
              "तपासणी करणाऱ्या व्यक्तीने तो बँकेच्या स्वतःच्या शब्दांशी ताडून पाहावा.",
        "ta": "வங்கி இந்தக் காரணத்தைத் தனது சொந்த வார்த்தைகளில் எழுதியுள்ளது, "
              "நிலையான குறியீடாக அல்ல. எங்கள் அமைப்பு இதை \u201c{reading}\u201d "
              "தொடர்பான காரணமாகப் புரிந்துகொண்டது. இது தானியங்கி புரிதல்; "
              "தவறாக இருக்கலாம். உங்கள் வழக்கை மறுபரிசீலனை செய்பவர் இதை வங்கியின் "
              "சொந்த வார்த்தைகளுடன் ஒப்பிட்டுப் பார்க்க வேண்டும்.",
    },
}

#: What the classifier's ground means, in a few words, for the note above. Only the
#: grounds the classifier can return are listed.
GROUND_READING = {
    "landholding": {
        "en": "land ownership or land records",
        "hi": "भूमि का स्वामित्व या भूमि अभिलेख",
        "kn": "ಭೂಮಿಯ ಒಡೆತನ ಅಥವಾ ಭೂ ದಾಖಲೆಗಳು",
        "mr": "जमिनीची मालकी किंवा जमिनीच्या नोंदी",
        "ta": "நில உரிமை அல்லது நில ஆவணங்கள்"},
    "credit_score": {
        "en": "credit score or credit history",
        "hi": "क्रेडिट स्कोर या क्रेडिट इतिहास",
        "kn": "ಕ್ರೆಡಿಟ್ ಸ್ಕೋರ್ ಅಥವಾ ಕ್ರೆಡಿಟ್ ಇತಿಹಾಸ",
        "mr": "क्रेडिट स्कोअर किंवा क्रेडिट इतिहास",
        "ta": "கடன் மதிப்பெண் அல்லது கடன் வரலாறு"},
}


def ground_source_note(source: str, ground: str, lang: str) -> str:
    """The caution that goes with a ground the bank did not record as a category.
    Empty for every other source, whose presentation is unchanged."""
    table = GROUND_SOURCE_NOTES.get(source)
    if not table:
        return ""
    reading = GROUND_READING.get(ground)
    return _pick(table, lang).format(
        reading=_pick(reading, lang) if reading else (ground or ""))


def ground_label(recorded_code: str, ground: str, lang: str) -> str:
    """What the bank said, in words. Falls back to the raw code if unknown."""
    for key, table in ((recorded_code, GROUND_LABELS), (ground, _GROUND_FALLBACK)):
        if key and key in table:
            return _pick(table[key], lang)
    return recorded_code or ground or ""


def _pick(table: dict, lang: str) -> str:
    return table.get(lang) or table["en"]


def _match(suffix_table: dict, clause: str):
    """Longest matching suffix or exact key, so a new rule version inherits."""
    if clause in suffix_table:
        return suffix_table[clause]
    for suffix in sorted(suffix_table, key=len, reverse=True):
        if clause.endswith(suffix):
            return suffix_table[suffix]
    return None


def explain(payload: dict, lang: str = "en") -> dict:
    """Render one certificate payload as plain language in `lang`."""
    lang = lang if lang in LANGUAGES else "en"
    decision = payload.get("final_decision", "deny")
    outcome = OUTCOMES.get(decision, OUTCOMES["deny"])
    headline, detail = _pick({k: v for k, v in outcome.items()
                              if k in LANGUAGES}, lang)

    clause = payload.get("controlling_clause", "")
    meaning = _match(CLAUSE_MEANING_BY_SUFFIX, clause)

    breaches = []
    for v in payload.get("violations") or []:
        m = _match(BREACH_MEANING_BY_SUFFIX, v.get("clause", ""))
        breaches.append({
            "clause": v.get("clause"),
            "citation": v.get("citation"),
            "text": _pick(m, lang) if m else v.get("description", ""),
        })

    return {
        "lang": lang,
        "language_name": LANGUAGES[lang],
        "unverified_notice": UNVERIFIED_NOTICE[lang],
        "icon": outcome["icon"],
        "tone": outcome["tone"],
        "headline": headline,
        "detail": detail,
        "ground": payload.get("ground"),
        "ground_source": payload.get("ground_source") or "",
        "ground_source_note": ground_source_note(payload.get("ground_source") or "",
                                                 payload.get("ground") or "", lang),
        "recorded_reason_code": payload.get("recorded_reason_code") or "",
        "ground_label": (payload.get("recorded_reason_code") or ""
                         if payload.get("ground_source") == "classified_from_text"
                         else ground_label(payload.get("recorded_reason_code") or "",
                                           payload.get("ground") or "", lang)),
        "ground_supported": payload.get("ground_supported"),
        "rule_text": _pick(meaning, lang) if meaning else "",
        "breaches": breaches,
        "redressal": payload.get("redressal_channel", ""),
        # never translated
        "clause": clause,
        "citation": payload.get("citation", ""),
        "law_as_at": payload.get("law_as_at", ""),
        "decision_date": payload.get("decision_date", ""),
        "labels": {k: _pick(v, lang) for k, v in UI.items()},
    }
