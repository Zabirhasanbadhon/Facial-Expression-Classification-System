"""CSV and PDF report generation."""
import os
import csv
import tempfile
from datetime import datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image as RLImage, PageBreak)


def export_csv(analysis: dict, predictions: list, out_path: str):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Facial Expression Classification Report"])
        w.writerow(["Video", analysis.get("video_name")])
        w.writerow(["Path", analysis.get("video_path")])
        w.writerow(["Date", analysis.get("analysis_date")])
        w.writerow(["Duration (s)", analysis.get("duration")])
        w.writerow(["Frames analyzed", analysis.get("frames_analyzed")])
        w.writerow(["Total faces", analysis.get("total_faces")])
        w.writerow(["Unique faces", analysis.get("unique_faces")])
        w.writerow(["Most common", analysis.get("most_common")])
        w.writerow(["Avg confidence", analysis.get("avg_confidence")])
        w.writerow([])
        w.writerow(["Frame", "Timestamp (s)", "Face ID", "Expression", "Confidence"])
        for p in predictions:
            w.writerow([p["frame_number"], f"{p['timestamp']:.2f}",
                        p["face_id"], p["expression"], f"{p['confidence']:.4f}"])


def _chart_distribution(distribution: dict, path: str):
    if not distribution:
        return None
    labels = list(distribution.keys())
    values = list(distribution.values())
    fig, ax = plt.subplots(figsize=(5, 4), facecolor="#1E222B")
    ax.set_facecolor("#1E222B")
    colors_list = ["#6366F1", "#8B5CF6", "#22C55E", "#F59E0B",
                   "#EF4444", "#06B6D4", "#F472B6"]
    ax.pie(values, labels=labels, autopct="%1.1f%%",
           colors=colors_list[:len(labels)],
           textprops={"color": "#F5F5F5"})
    ax.set_title("Expression Distribution", color="#F5F5F5")
    plt.tight_layout()
    fig.savefig(path, facecolor="#1E222B")
    plt.close(fig)
    return path


def export_pdf(analysis: dict, predictions: list, out_path: str):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc = SimpleDocTemplate(out_path, pagesize=A4,
                            leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("t", parent=styles["Title"],
                                 textColor=colors.HexColor("#6366F1"))
    h2 = ParagraphStyle("h2", parent=styles["Heading2"],
                        textColor=colors.HexColor("#8B5CF6"))
    normal = styles["Normal"]

    story = []
    story.append(Paragraph("Facial Expression Classification Report", title_style))
    story.append(Paragraph(f"Generated: {datetime.now().isoformat(timespec='seconds')}",
                           normal))
    story.append(Spacer(1, 8 * mm))

    story.append(Paragraph("Video Information", h2))
    info_rows = [
        ["Video", analysis.get("video_name", "-")],
        ["Path", analysis.get("video_path", "-")],
        ["Analysis date", analysis.get("analysis_date", "-")],
        ["Duration", f"{analysis.get('duration', 0):.2f} s"],
        ["Frames analyzed", str(analysis.get("frames_analyzed", 0))],
    ]
    story.append(_two_col_table(info_rows))
    story.append(Spacer(1, 6 * mm))

    story.append(Paragraph("Analysis Summary", h2))
    sum_rows = [
        ["Total faces detected", str(analysis.get("total_faces", 0))],
        ["Unique tracked faces", str(analysis.get("unique_faces", 0))],
        ["Most common expression", analysis.get("most_common", "-")],
        ["Average confidence", f"{analysis.get('avg_confidence', 0):.2%}"],
    ]
    story.append(_two_col_table(sum_rows))
    story.append(Spacer(1, 6 * mm))

    dist = analysis.get("distribution") or {}
    if dist:
        story.append(Paragraph("Expression Distribution", h2))
        dist_rows = [["Expression", "Count"]] + [
            [k, str(v)] for k, v in dist.items()
        ]
        t = Table(dist_rows, colWidths=[60 * mm, 30 * mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#6366F1")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        story.append(t)
        story.append(Spacer(1, 4 * mm))
        tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name
        if _chart_distribution(dist, tmp):
            story.append(RLImage(tmp, width=120 * mm, height=90 * mm))
        story.append(PageBreak())

    story.append(Paragraph("Frame-Level Predictions", h2))
    table_data = [["Frame", "Time (s)", "Face ID", "Expression", "Confidence"]]
    for p in predictions[:600]:
        table_data.append([
            str(p["frame_number"]),
            f"{p['timestamp']:.2f}",
            str(p["face_id"]),
            p["expression"],
            f"{p['confidence']:.2%}",
        ])
    if len(predictions) > 600:
        table_data.append(["...", "...", "...",
                           f"{len(predictions) - 600} more rows omitted", "..."])
    t = Table(table_data, repeatRows=1,
              colWidths=[20 * mm, 25 * mm, 20 * mm, 50 * mm, 30 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#6366F1")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ]))
    story.append(t)

    doc.build(story)


def _two_col_table(rows):
    t = Table([[k, str(v)] for k, v in rows],
              colWidths=[50 * mm, 110 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E5E7EB")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    return t