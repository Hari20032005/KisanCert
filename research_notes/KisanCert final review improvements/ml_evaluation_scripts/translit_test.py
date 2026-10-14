"""Run from the repo root:  python3 research_notes/.../ml_evaluation_scripts/translit_test.py
Smoke test: rule-based Indic->Latin transliteration in front of the existing classifier. Needs: pip install indic-transliteration"""
import os, sys, unicodedata, warnings
warnings.filterwarnings("ignore")
ROOT=os.environ.get("KISANCERT_ROOT", os.getcwd())
sys.path.insert(0, ROOT); os.chdir(ROOT)
from indic_transliteration import sanscript
from src.model.reason_classifier import ReasonClassifier
clf = ReasonClassifier.load()
print("floor", clf.floor)
def fold(s):  # ISO-15919/IAST -> plain ASCII
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return s.replace("ḷ","l").replace("ṟ","r")
cases = [
 ("hi","DEVANAGARI","पट्टा उपलब्ध नहीं है","landholding"),
 ("hi","DEVANAGARI","खतौनी नहीं है","landholding"),
 ("hi","DEVANAGARI","सिबिल स्कोर कम है","credit_score"),
 ("hi","DEVANAGARI","जमाबंदी की नकल उपलब्ध नहीं","landholding"),
 ("ta","TAMIL_SUB","பட்டா இல்லை","landholding"),
 ("ta","TAMIL_SUB","சிட்டா அடங்கல் இல்லை","landholding"),
 ("ta","TAMIL_SUB","சிபில் மதிப்பெண் குறைவு","credit_score"),
 ("kn","KANNADA","ಪಹಣಿ ಇಲ್ಲ","landholding"),
 ("kn","KANNADA","ಸಿಬಿಲ್ ಸ್ಕೋರ್ ಕಡಿಮೆ","credit_score"),
 ("kn","KANNADA","ಆರ್‌ಟಿಸಿ ಲಭ್ಯವಿಲ್ಲ","landholding"),
]
for lang, scr, text, truth in cases:
    d = clf.classify(text)  # native script as-is
    for scheme_name in ("ISO",):
        rom = sanscript.transliterate(text, getattr(sanscript, scr), sanscript.ISO)
        ascii_ = fold(rom)
        c2 = clf.classify(ascii_)
        probs, why = clf.score(ascii_)
        print(f"{lang} true={truth:12s} native: {d.abstain_reason or d.ground!s:18s} | romanised '{ascii_}' -> top={c2.top_label} p={c2.confidence:.2f} act={c2.ground} {why}")
