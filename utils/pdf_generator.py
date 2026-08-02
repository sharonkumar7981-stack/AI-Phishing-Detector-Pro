from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import os


def generate_report(prediction, confidence, risk, reasons, urls):

    if not os.path.exists("reports"):
        os.makedirs("reports")

    filename = "reports/report.pdf"

    doc = SimpleDocTemplate(filename)

    styles = getSampleStyleSheet()

    story = []

    story.append(Paragraph("<b>AI Phishing Detector Report</b>", styles["Title"]))

    story.append(Paragraph(f"<b>Prediction:</b> {prediction}", styles["BodyText"]))

    story.append(Paragraph(f"<b>Confidence:</b> {confidence}", styles["BodyText"]))

    story.append(Paragraph(f"<b>Threat Level:</b> {risk}", styles["BodyText"]))

    story.append(Paragraph("<b>Reasons:</b>", styles["Heading2"]))

    for reason in reasons:
        story.append(Paragraph(f"• {reason}", styles["BodyText"]))

    story.append(Paragraph("<b>URLs:</b>", styles["Heading2"]))

    if urls:
        for url in urls:
            story.append(Paragraph(url, styles["BodyText"]))
    else:
        story.append(Paragraph("No URLs detected", styles["BodyText"]))

    doc.build(story)

    return filename