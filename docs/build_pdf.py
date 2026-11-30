"""Optional report builder: pip install reportlab; python docs/build_pdf.py."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "Smart_Traffic_Management_Report.pdf"
BLUE = colors.HexColor("#244c66")
PALE = colors.HexColor("#e0e9f2")
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="ReportTitle", fontName="Helvetica", fontSize=24,
                          leading=29, textColor=BLUE, spaceAfter=18))
styles.add(ParagraphStyle(name="SectionTitle", fontName="Helvetica-Bold", fontSize=15,
                          leading=18, textColor=BLUE, spaceBefore=17, spaceAfter=8))
styles.add(ParagraphStyle(name="ReportBody", fontName="Helvetica", fontSize=10,
                          leading=15, spaceAfter=10))
styles.add(ParagraphStyle(name="FigureCaption", fontName="Helvetica", fontSize=9,
                          leading=12, alignment=TA_CENTER, spaceAfter=14))


def text(content, style="ReportBody"):
    return Paragraph(content, styles[style])


def heading(content):
    return text(content, "SectionTitle")


def figure(filename, caption, width=500):
    path = HERE / "screenshots" / filename
    img = ImageReader(str(path))
    iw, ih = img.getSize()
    picture = Image(str(path), width=width, height=width * ih / iw)
    return KeepTogether([picture, Spacer(1, 5), text(caption, "FigureCaption")])


story = [
    text("Smart Traffic Management System", "ReportTitle"),
    text("<b>Project report | Python · Streamlit · OpenCV · YOLO · NumPy</b>"),
    text('<b>Live application:</b> <link href="https://trafficmanag.streamlit.app/" color="blue">'
         "https://trafficmanag.streamlit.app/</link>"),
    text('<b>Source code:</b> <link href="https://github.com/AashitaSharma/Traffic_managment_HCL" color="blue">'
         "https://github.com/AashitaSharma/Traffic_managment_HCL</link>"),
    heading("Project definition"),
    text("<b>Smart Traffic Management System</b> is an educational four-way intersection "
         "simulation for Indian roads. Users upload separate North, South, East and West road "
         "images. A pretrained YOLO model detects common vehicles, weighted counts estimate "
         "traffic demand, and a rule-based controller allocates signal time without allowing "
         "conflicting green lights. Static photos are observations, not live traffic feeds."),
    heading("Objectives and features"),
    text("• Four independent JPG/PNG image uploads and original/annotated image previews.<br/>"
         "• Bicycle, motorcycle, car, bus and truck detection with category counts and confidence.<br/>"
         "• Configurable confidence, region of interest, traffic thresholds and signal durations.<br/>"
         "• Green → yellow → all-red transitions, waiting-time priority and idle state.<br/>"
         "• Automatic and manual controls, countdown, intersection graphic and demand chart."),
    heading("How it works"),
    text("After <b>Analyse Traffic</b>, YOLO11n detects supported vehicles in each uploaded image. "
         "Demand is the sum of vehicle counts multiplied by weights: bicycle and motorcycle 0.5, "
         "car 1, bus and truck 3. Below 10 is Low, 10 to below 25 Moderate, and 25 or above Heavy. "
         "The highest-demand observed road starts green. Green time is "
         "round(clamp(demand × 1.5, 10, 60)) seconds by default. Later choices prioritize roads "
         "at the waiting target (default 120 seconds) before demand. Each switch goes through "
         "yellow and all-red clearance. Missing roads are unavailable; zero-demand roads are "
         "skipped. Counts remain unchanged during simulation."),
    heading("Technology and deployment"),
]
rows = [
    [text("<b>Component</b>"), text("<b>Role</b>")],
    [text("Python / NumPy / Pillow"), text("State, demand and image handling")],
    [text("OpenCV / YOLO11n"), text("CPU vehicle detection and annotations")],
    [text("Streamlit"), text("Uploads, dashboard and periodic signal display")],
    [text("Streamlit Community Cloud"), text("Hosted demo; deployment requires compatible Python and Linux libraries")],
]
table = Table(rows, colWidths=[180, 320], hAlign="LEFT")
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), PALE),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
    ("LINEABOVE", (0, 0), (-1, 0), 1, BLUE),
    ("LINEBELOW", (0, -1), (-1, -1), 1, BLUE),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
]))
story.extend([table, heading("Observed application screens"),
              text("The screenshots show example results from uploaded road images, "
                   "not a benchmark of detection accuracy."), PageBreak()])
story.extend([
    figure("204030.png", "<b>Figure 1.</b> Four-road image upload dashboard and timing controls.", 490),
    figure("204036.png", "<b>Figure 2.</b> Original and YOLO-annotated images with North road demand.", 490),
    PageBreak(),
    figure("204043.png", "<b>Figure 3.</b> East and West images show uneven traffic conditions.", 480),
    figure("204049.png", "<b>Figure 4.</b> East records 20 vehicles, demand 30.5 and Heavy density; East is green.", 480),
    PageBreak(),
    figure("204055.png", "<b>Figure 5.</b> 52 total detections; East is active, West is next, and the chart compares demand.", 285),
    figure("204059.png", "<b>Figure 6.</b> Detection confidence and manual-mode controls.", 285),
    figure("204103.png", "<b>Figure 7.</b> Full sidebar thresholds, traffic summary and educational safety warning.", 285),
    heading("Usage"),
    text("Open the live application, upload one image for each available road and click "
         "<b>Analyse Traffic</b>. Check the results, then choose Automatic or Manual mode and "
         "click <b>Start Simulation</b>. Pause/Resume or step through phases with Next Signal. "
         "To run locally: install requirements.txt, then run "
         "<b>python -m streamlit run app.py</b>. First analysis downloads YOLO weights."),
    heading("Limitations and safety"),
    text("YOLO can miss occluded or irregularly positioned vehicles. Auto-rickshaws and "
         "e-rickshaws require a custom model for reliable classification. Static images "
         "cannot show traffic clearing; simulated waiting time is not measured roadside "
         "waiting. Defaults are illustrative, not approved signal timings. "
         "<b>Never connect this educational simulation directly to public traffic signals.</b>"),
])

doc = SimpleDocTemplate(str(OUT), pagesize=(595.28, 841.89), leftMargin=45,
                        rightMargin=45, topMargin=38, bottomMargin=38)
doc.build(story)
print(OUT)
