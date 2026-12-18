"""Register EMBEDDED TrueType fonts under the standard names.

KDP requires all fonts embedded in the interior/cover PDF. reportlab does NOT
embed the built-in 'Helvetica' family. Importing this module registers Arial
TTFs (metrically compatible) under 'Helvetica' / 'Helvetica-Bold' so every
drawString/setFont call in the existing code produces embedded fonts with no
other changes. Falls back silently to built-ins if the TTFs are unavailable.
"""
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"
_BLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

EMBEDDED = False
try:
    pdfmetrics.registerFont(TTFont("Helvetica", _REG))
    pdfmetrics.registerFont(TTFont("Helvetica-Bold", _BLD))
    pdfmetrics.registerFontFamily("Helvetica", normal="Helvetica", bold="Helvetica-Bold")
    EMBEDDED = True
except Exception as e:  # pragma: no cover
    print("WARN: font embedding unavailable:", e)
