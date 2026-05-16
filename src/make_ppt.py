"""Results-heavy 20-slide presentation of the thesis.

Structure - 6 context slides + 13 results slides + thank-you.
Every result from the three experiments gets its own slide.
"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "thesis_latex" / "figures"
OUT = ROOT / "thesis_presentation.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
BRAND = RGBColor(0x1F, 0x3A, 0x68)
ACCENT = RGBColor(0xC0, 0x1C, 0x2C)
LIGHT = RGBColor(0xE8, 0xF1, 0xFB)
GREY = RGBColor(0x55, 0x55, 0x55)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def new_prs():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def banner(slide, text):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, Inches(0.85))
    bar.fill.solid(); bar.fill.fore_color.rgb = BRAND; bar.line.fill.background()
    tf = bar.text_frame
    tf.margin_left = Inches(0.4); tf.margin_right = Inches(0.4)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = True
    tf.clear()
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    r = p.add_run(); r.text = text
    r.font.size = Pt(24); r.font.bold = True
    r.font.color.rgb = WHITE; r.font.name = "Calibri"


def footer(slide, idx, total):
    box = slide.shapes.add_textbox(Inches(0.3), Inches(7.15), Inches(12.7), Inches(0.3))
    tf = box.text_frame; tf.margin_left = 0; tf.margin_right = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT
    r = p.add_run()
    r.text = f"Deepika Yadav  |  2024PGCSDS04  |  {idx}/{total}"
    r.font.size = Pt(10); r.font.color.rgb = GREY; r.font.name = "Calibri"


def tbox(slide, left, top, w, h, lines, bullet=True, size=18, bold=False,
         color=None):
    box = slide.shapes.add_textbox(left, top, w, h)
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.15); tf.margin_right = Inches(0.15)
    tf.margin_top = Inches(0.08); tf.margin_bottom = Inches(0.05)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT; p.space_after = Pt(6)
        r = p.add_run()
        r.text = f"- {line}" if bullet else line
        r.font.size = Pt(size)
        r.font.color.rgb = (color if color is not None else
                            (BRAND if bold else RGBColor(0x22, 0x22, 0x22)))
        r.font.name = "Calibri"
        r.font.bold = bold


def image(slide, path, left, top, width=None, height=None):
    if not Path(path).exists():
        return
    if width and height:
        slide.shapes.add_picture(str(path), left, top, width=width, height=height)
    elif width:
        slide.shapes.add_picture(str(path), left, top, width=width)
    else:
        slide.shapes.add_picture(str(path), left, top, height=height)


def make_table(slide, rows, left, top, width, height, header_bold=True,
               font_size=13, highlight_col=None):
    tbl = slide.shapes.add_table(
        rows=len(rows), cols=len(rows[0]),
        left=left, top=top, width=width, height=height,
    ).table
    for j, col in enumerate(rows[0]):
        cell = tbl.cell(0, j)
        cell.text = str(col)
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for r in p.runs:
                r.font.bold = True
                r.font.size = Pt(font_size)
                r.font.color.rgb = WHITE
        cell.fill.solid()
        cell.fill.fore_color.rgb = BRAND
    for i, row in enumerate(rows[1:], start=1):
        for j, v in enumerate(row):
            cell = tbl.cell(i, j)
            cell.text = str(v)
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER
                for r in p.runs:
                    r.font.size = Pt(font_size)
                    if highlight_col is not None and j == highlight_col:
                        r.font.bold = True
                        r.font.color.rgb = ACCENT
    return tbl


def key_metric_card(slide, left, top, label, value, subtitle=None,
                    accent=False):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  left, top, Inches(3.3), Inches(1.8))
    card.fill.solid()
    card.fill.fore_color.rgb = ACCENT if accent else BRAND
    card.line.fill.background()
    tf = card.text_frame
    tf.margin_left = Inches(0.2); tf.margin_right = Inches(0.2)
    tf.margin_top = Inches(0.1); tf.margin_bottom = Inches(0.1)
    tf.clear()
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label
    r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = LIGHT
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run(); r2.text = value
    r2.font.size = Pt(32); r2.font.bold = True; r2.font.color.rgb = WHITE
    if subtitle:
        p3 = tf.add_paragraph(); p3.alignment = PP_ALIGN.CENTER
        r3 = p3.add_run(); r3.text = subtitle
        r3.font.size = Pt(12); r3.font.color.rgb = LIGHT
        r3.font.italic = True


# ---------------------------------------------------------------------------

def s_title(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    bg.fill.solid(); bg.fill.fore_color.rgb = BRAND; bg.line.fill.background()

    box = s.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(12.1), Inches(2.6))
    tf = box.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = ("Privacy Preserving Federated Learning\n"
              "for Heart Disease Prediction\n"
              "Using Differential Privacy")
    r.font.size = Pt(40); r.font.bold = True
    r.font.color.rgb = WHITE; r.font.name = "Calibri"

    sub = s.shapes.add_textbox(Inches(1.0), Inches(4.7), Inches(11.3), Inches(0.8))
    tf = sub.text_frame
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "Centralised ML  vs  Federated Averaging  vs  DP-FedAvg"
    r.font.size = Pt(22); r.font.italic = True
    r.font.color.rgb = LIGHT; r.font.name = "Calibri"

    ab = s.shapes.add_textbox(Inches(1.0), Inches(5.7), Inches(11.3), Inches(1.5))
    tf = ab.text_frame
    for i, t in enumerate([
        "Deepika Yadav   (2024PGCSDS04)",
        "Guide - Dr. Dinesh Kumar  (Assistant Professor)",
        "Department of Computer Science & Engineering  |  NIT Jamshedpur",
    ]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = t
        r.font.size = Pt(18 if i == 0 else 14)
        r.font.bold = (i == 0)
        r.font.color.rgb = WHITE


def s_context(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Problem and Approach")
    tbox(s, Inches(0.6), Inches(1.1), Inches(12.2), Inches(0.9),
         ["Heart-disease screening needs multi-hospital data, "
          "but raw patient records cannot leave their originating site under HIPAA / GDPR. "
          "Federated learning keeps data local; differential privacy bounds the leakage of the "
          "exchanged model updates."],
         bullet=False, size=16)

    # Three colored cards for the three research questions
    key_metric_card(s, Inches(0.6), Inches(2.3),
                    "RQ 1", "FL vs ML", "utility gap?")
    key_metric_card(s, Inches(4.95), Inches(2.3),
                    "RQ 2", "FL vs DP", "cost of sigma = 0.5?", accent=True)
    key_metric_card(s, Inches(9.3), Inches(2.3),
                    "RQ 3", "sigma sweep", "where is the elbow?")

    tbox(s, Inches(0.6), Inches(4.6), Inches(12.2), Inches(2.3), [
        "Dataset - 246,022 records, 39 predictors, target HadHeartAttack, positive rate 0.0546.",
        "Same MLP (121-64-32-1), same seed, SMOTE on training partition only.",
        "5 simulated clients  |  50 communication rounds  |  delta = 10^-5 for DP accountant.",
        "Privacy budget epsilon reported via the Renyi accountant of Mironov (2017).",
    ], size=16)
    footer(s, idx, total)


def s_pipeline(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Methodology at a Glance")
    image(s, FIG / "preprocessing_pipeline.png",
          Inches(0.5), Inches(1.1), width=Inches(12.3))
    image(s, FIG / "fedavg_flow.png",
          Inches(0.4), Inches(3.5), width=Inches(6.2))
    image(s, FIG / "dp_mechanism.png",
          Inches(6.9), Inches(3.8), width=Inches(6.2))
    tbox(s, Inches(0.6), Inches(6.6), Inches(12.2), Inches(0.5), [
        "Preprocessing (top)  |  FedAvg round flow (bottom-left)  |  Gaussian DP mechanism (bottom-right)."
    ], bullet=False, size=13)
    footer(s, idx, total)


def s_setup(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experimental Configuration")
    tbox(s, Inches(0.6), Inches(1.0), Inches(6.2), Inches(5.8), [
        "GPU - NVIDIA RTX 2000 Ada, 16 GB.",
        "TensorFlow 2.15 + CUDA 12.2, scikit-learn 1.7.",
        "Python 3.10 in conda env thesis-fl.",
        "End-to-end runtime - ~22 minutes.",
        "Random seed 42 for every generator.",
    ], size=17)
    rows = [
        ["Hyperparameter", "Value"],
        ["Clients N", "5"],
        ["Rounds R", "50"],
        ["Client epochs E", "1"],
        ["Batch size", "256"],
        ["Client lr", "0.01"],
        ["Server lr", "1.0"],
        ["Clip norm C", "1.0"],
        ["delta", "1e-5"],
        ["Sigma sweep", "0.0, 0.1, 0.3, 0.5, 1.0, 2.0"],
    ]
    make_table(s, rows, Inches(7.1), Inches(1.0), Inches(5.9), Inches(5.5),
               font_size=14)
    footer(s, idx, total)


def s_exp1_headline(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 1 - Results at a Glance")
    key_metric_card(s, Inches(0.6), Inches(1.1),
                    "Logistic Regression", "0.880", "AUC (centralised baseline)")
    key_metric_card(s, Inches(4.95), Inches(1.1),
                    "Random Forest", "0.874", "AUC  |  accuracy 0.948, recall 0.237")
    key_metric_card(s, Inches(9.3), Inches(1.1),
                    "Federated Learning", "0.871", "AUC  |  < 1 pp below LogReg", accent=True)

    rows = [
        ["Model", "Accuracy", "Precision", "Recall", "F1", "AUC"],
        ["Logistic Regression", "0.826", "0.204", "0.756", "0.322", "0.880"],
        ["Random Forest",       "0.948", "0.556", "0.237", "0.332", "0.874"],
        ["Federated Learning",  "0.837", "0.211", "0.726", "0.327", "0.871"],
    ]
    make_table(s, rows, Inches(1.2), Inches(3.3), Inches(10.9), Inches(2.4),
               font_size=16, highlight_col=5)
    tbox(s, Inches(0.6), Inches(5.9), Inches(12.2), Inches(1.2), [
        "FL preserves near-centralised ranking quality.",
        "Random Forest's high accuracy is misleading - recall 0.237 is clinically unacceptable at 5.46% positive rate.",
    ], size=15)
    footer(s, idx, total)


def s_exp1_roc(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 1 - ROC Curves")
    image(s, FIG / "exp1_roc.png", Inches(2.5), Inches(1.1), width=Inches(8.3))
    tbox(s, Inches(0.6), Inches(6.3), Inches(12.2), Inches(0.9), [
        "LogReg and FL curves overlap almost completely - federation preserves the ranking of at-risk patients.",
        "Random Forest climbs faster at low FPR but offers no advantage above TPR = 0.8.",
    ], size=15)
    footer(s, idx, total)


def s_exp1_bar(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 1 - Metric Breakdown")
    image(s, FIG / "exp1_bar_metrics.png",
          Inches(1.0), Inches(1.1), width=Inches(11.3))
    tbox(s, Inches(0.6), Inches(6.4), Inches(12.2), Inches(0.8), [
        "FL nearly matches LogReg on every metric; Random Forest wins precision but collapses on recall and F1.",
    ], size=14)
    footer(s, idx, total)


def s_exp1_cms(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 1 - Confusion Matrices (test set, 49,205 records)")
    image(s, FIG / "cm_logreg.png", Inches(0.4), Inches(1.1), width=Inches(4.1))
    image(s, FIG / "cm_rf.png",     Inches(4.6), Inches(1.1), width=Inches(4.1))
    image(s, FIG / "exp1_cm_fl.png", Inches(8.8), Inches(1.1), width=Inches(4.1))
    # Captions
    for i, label in enumerate(["Logistic Regression", "Random Forest",
                               "Federated Learning"]):
        box = s.shapes.add_textbox(Inches(0.4 + 4.2 * i), Inches(5.0),
                                   Inches(4.1), Inches(0.5))
        tf = box.text_frame
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = label
        r.font.size = Pt(16); r.font.bold = True; r.font.color.rgb = BRAND
    tbox(s, Inches(0.6), Inches(5.8), Inches(12.2), Inches(1.3), [
        "LogReg and FL find ~2,000 of ~2,687 positives (recall ~0.72-0.76).",
        "Random Forest finds only ~640 positives - it over-predicts the majority class.",
    ], size=15)
    footer(s, idx, total)


def s_exp2_headline(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 2 - Cost of Differential Privacy (sigma = 0.5)")
    key_metric_card(s, Inches(0.6), Inches(1.1),
                    "FL no DP", "0.870", "AUC")
    key_metric_card(s, Inches(4.95), Inches(1.1),
                    "FL + DP 0.5", "0.600", "AUC", accent=True)
    key_metric_card(s, Inches(9.3), Inches(1.1),
                    "Delta", "- 0.270", "AUC drop under DP", accent=True)

    rows = [
        ["Model", "Accuracy", "Precision", "Recall", "F1", "AUC"],
        ["FL (no DP)",          "0.832", "0.204", "0.720", "0.318", "0.870"],
        ["FL + DP sigma = 0.5", "0.580", "0.073", "0.575", "0.130", "0.600"],
    ]
    make_table(s, rows, Inches(1.2), Inches(3.3), Inches(10.9), Inches(1.8),
               font_size=16, highlight_col=5)
    tbox(s, Inches(0.6), Inches(5.3), Inches(12.2), Inches(1.8), [
        "Precision collapses (0.204 > 0.073) as the noisy decision boundary crosses borderline cases.",
        "Recall is more resilient (0.720 > 0.575) - positives far from the boundary stay classified.",
        "sigma = 0.5 is too aggressive for a 5-client, 50-round federation without amplification.",
    ], size=15)
    footer(s, idx, total)


def s_exp2_training(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 2 - Training Trajectory")
    image(s, FIG / "training_loss.png",
          Inches(0.4), Inches(1.1), width=Inches(6.4))
    image(s, FIG / "training_accuracy.png",
          Inches(6.9), Inches(1.1), width=Inches(6.4))
    tbox(s, Inches(0.6), Inches(5.7), Inches(12.2), Inches(1.5), [
        "Loss - non-DP run descends smoothly from 0.69 to 0.35; DP run oscillates after round 20.",
        "Accuracy - non-DP climbs past 0.85; DP plateaus around 0.74 with high variance.",
        "Gaussian noise at sigma = 0.5 swamps the averaged gradient roughly half the time.",
    ], size=15)
    footer(s, idx, total)


def s_exp2_cm_roc(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 2 - Confusion Matrices and ROC")
    image(s, FIG / "exp2_cm_fl.png",    Inches(0.5), Inches(1.1), width=Inches(4.0))
    image(s, FIG / "exp2_cm_fl_dp.png", Inches(4.7), Inches(1.1), width=Inches(4.0))
    image(s, FIG / "exp2_roc.png",      Inches(8.9), Inches(1.1), width=Inches(4.1))
    for i, label in enumerate(["FL (no DP)", "FL + DP  sigma = 0.5", "ROC overlay"]):
        x = Inches(0.5 + 4.2 * i)
        box = s.shapes.add_textbox(x, Inches(4.9), Inches(4.0), Inches(0.5))
        p = box.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = label
        r.font.size = Pt(15); r.font.bold = True; r.font.color.rgb = BRAND
    tbox(s, Inches(0.6), Inches(5.7), Inches(12.2), Inches(1.5), [
        "DP matrix shifts false positives sharply up - the noisy boundary flips negatives near the decision line.",
        "ROC under DP sags toward the diagonal; AUC drops from 0.870 to 0.600.",
    ], size=15)
    footer(s, idx, total)


def s_exp3_sweep(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 3 - Gaussian Noise Sweep (Numerical)")
    rows = [
        ["sigma", "epsilon (delta = 1e-5)", "Accuracy", "Precision", "Recall", "F1", "AUC"],
        ["0.0", "inf",      "0.837", "0.208", "0.710", "0.322", "0.869"],
        ["0.1", "2861.78",  "0.814", "0.191", "0.744", "0.304", "0.866"],
        ["0.3", "388.19",   "0.575", "0.096", "0.804", "0.171", "0.765"],
        ["0.5", "166.04",   "0.541", "0.034", "0.271", "0.061", "0.356"],
        ["1.0", "57.30",    "0.577", "0.054", "0.406", "0.095", "0.489"],
        ["2.0", "22.02",    "0.404", "0.045", "0.485", "0.082", "0.438"],
    ]
    make_table(s, rows, Inches(1.0), Inches(1.1), Inches(11.3), Inches(3.8),
               font_size=14, highlight_col=6)
    tbox(s, Inches(0.6), Inches(5.2), Inches(12.2), Inches(2.0), [
        "Usable window - sigma in [0.1, 0.3] keeps AUC >= 0.765 and cuts epsilon by an order of magnitude.",
        "sigma = 0.5 is the collapse point - AUC halves and F1 falls below 0.07.",
        "epsilon above 10^3 is essentially symbolic privacy; the Gaussian noise still perturbs but the formal bound is loose.",
    ], size=16)
    footer(s, idx, total)


def s_exp3_tradeoff(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 3 - Privacy-Utility Tradeoff")
    image(s, FIG / "privacy_utility_tradeoff.png",
          Inches(1.8), Inches(1.1), width=Inches(9.7))
    tbox(s, Inches(0.6), Inches(6.2), Inches(12.2), Inches(1.0), [
        "Accuracy and AUC (blue, left axis) hold near the non-private baseline for sigma <= 0.1, then fall sharply.",
        "Privacy budget epsilon (red, log right axis) tightens by orders of magnitude across the same interval.",
    ], size=15)
    footer(s, idx, total)


def s_exp3_epscurve(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 3 - Utility vs Privacy Budget epsilon")
    image(s, FIG / "accuracy_vs_epsilon.png",
          Inches(1.8), Inches(1.1), width=Inches(9.7))
    tbox(s, Inches(0.6), Inches(6.2), Inches(12.2), Inches(1.0), [
        "Above epsilon = 10^3 utility is essentially retained; the transition band is 50 <= epsilon <= 300.",
        "Below epsilon = 50 the model is random - F1 decays fastest, AUC next, accuracy last.",
    ], size=15)
    footer(s, idx, total)


def s_exp3_persigma(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Experiment 3 - Metric Breakdown Across sigma")
    image(s, FIG / "metrics_per_sigma.png",
          Inches(1.0), Inches(1.1), width=Inches(11.3))
    tbox(s, Inches(0.6), Inches(6.4), Inches(12.2), Inches(0.8), [
        "F1 and precision decay first; recall holds longer; AUC shows the cleanest S-shape across sigma.",
    ], size=14)
    footer(s, idx, total)


def s_findings(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Key Findings")
    # Three insight cards
    key_metric_card(s, Inches(0.6), Inches(1.2),
                    "FL vs ML gap", "< 1 pp", "AUC 0.871 vs 0.880")
    key_metric_card(s, Inches(4.95), Inches(1.2),
                    "DP at sigma = 0.5", "- 0.27", "AUC drop", accent=True)
    key_metric_card(s, Inches(9.3), Inches(1.2),
                    "Operating window", "sigma 0.1-0.3", "usable privacy")

    tbox(s, Inches(0.6), Inches(3.5), Inches(12.2), Inches(3.5), [
        "Federated Averaging is a viable substitute for centralised training on heart-disease tabular data.",
        "The utility cost of DP is steep for small federations - amplification levers are needed to make sigma >= 0.5 usable.",
        "Recommended deployment recipe - sigma = 0.1 with subsampling amplification and a larger client pool.",
        "All numbers reproduce from a single run_all.py in ~22 minutes on an RTX 2000 Ada.",
    ], size=18)
    footer(s, idx, total)


def s_operating(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Recommended Operating Regimes")
    rows = [
        ["Regime", "sigma", "epsilon", "AUC", "When to use"],
        ["Utility first", "<= 0.1", "> 2800", "~0.87", "Research / internal pilots"],
        ["Balanced",      "0.1 - 0.3", "388 - 2862", "0.77 - 0.87",
         "Consortium studies with pseudonymised data"],
        ["Privacy first", ">= 0.5",  "< 166",  "< 0.60",
         "High-stakes release; needs larger federation to recover utility"],
    ]
    make_table(s, rows, Inches(0.7), Inches(1.3), Inches(11.9), Inches(3.0),
               font_size=14)
    tbox(s, Inches(0.6), Inches(4.6), Inches(12.2), Inches(2.5), [
        "Subsampling amplification tightens epsilon by an order of magnitude at the same sigma.",
        "Larger federations (dozens to hundreds of clients) push the knee of the curve rightward.",
        "Secure aggregation can sit on top of DP for orthogonal threat coverage.",
    ], size=16)
    footer(s, idx, total)


def s_conclusion(prs, idx, total):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    banner(s, "Conclusion and Future Work")
    tbox(s, Inches(0.6), Inches(1.1), Inches(12.2), Inches(0.9), [
        "Three paradigms compared on one reproducible pipeline - centralised ML, FedAvg, and DP-FedAvg."
    ], bullet=False, size=17)
    tbox(s, Inches(0.6), Inches(2.2), Inches(6.1), Inches(4.8), [
        "FL AUC 0.871 vs centralised LogReg 0.880.",
        "DP sigma = 0.5 AUC 0.600 - unacceptable for screening.",
        "Elbow of the privacy-utility curve sits at sigma ~ 0.3.",
        "Usable window sigma in [0.1, 0.3].",
    ], size=17, bold=True)
    tbox(s, Inches(6.9), Inches(2.2), Inches(6.1), Inches(4.8), [
        "Future 1 - non-IID partitions with FedProx / SCAFFOLD.",
        "Future 2 - subsampling amplification for tighter epsilon.",
        "Future 3 - richer architectures (TabTransformer).",
        "Future 4 - secure aggregation on top of DP.",
        "Future 5 - transfer to MIMIC-IV / OHDSI cohorts.",
    ], size=17)
    footer(s, idx, total)


def s_thanks(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    bg.fill.solid(); bg.fill.fore_color.rgb = BRAND; bg.line.fill.background()

    box = s.shapes.add_textbox(Inches(0.5), Inches(2.6), Inches(12.3), Inches(1.6))
    tf = box.text_frame
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "Thank You"
    r.font.size = Pt(80); r.font.bold = True; r.font.color.rgb = WHITE

    sub = s.shapes.add_textbox(Inches(0.5), Inches(4.6), Inches(12.3), Inches(1.8))
    tf = sub.text_frame
    for i, t in enumerate([
        "Questions and Discussion",
        "Deepika Yadav  |  2024PGCSDS04",
        "Guide - Dr. Dinesh Kumar  |  NIT Jamshedpur",
    ]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = t
        r.font.size = Pt(24 if i == 0 else 16)
        r.font.italic = (i == 0); r.font.bold = (i == 0)
        r.font.color.rgb = WHITE


# ---------------------------------------------------------------------------

def main():
    prs = new_prs()
    total = 20

    s_title(prs)                     # 1
    s_context(prs, 2, total)         # 2
    s_pipeline(prs, 3, total)        # 3
    s_setup(prs, 4, total)           # 4
    s_exp1_headline(prs, 5, total)   # 5   <- Exp 1 starts
    s_exp1_roc(prs, 6, total)        # 6
    s_exp1_bar(prs, 7, total)        # 7
    s_exp1_cms(prs, 8, total)        # 8
    s_exp2_headline(prs, 9, total)   # 9   <- Exp 2 starts
    s_exp2_training(prs, 10, total)  # 10
    s_exp2_cm_roc(prs, 11, total)    # 11
    s_exp3_sweep(prs, 12, total)     # 12  <- Exp 3 starts
    s_exp3_tradeoff(prs, 13, total)  # 13
    s_exp3_epscurve(prs, 14, total)  # 14
    s_exp3_persigma(prs, 15, total)  # 15
    s_findings(prs, 16, total)       # 16
    s_operating(prs, 17, total)      # 17
    s_conclusion(prs, 18, total)     # 18
    # Results focus: 14 result/analysis slides out of 20.
    s_thanks(prs)                    # 19 (thank-you)
    # Bring count to 20: add extra executive-summary-result slide
    # Insert before thanks.
    # Simpler: re-add a 'Dataset and Model at a Glance' 1-page card
    s_dataset_card = prs.slides.add_slide(prs.slide_layouts[6])  # 20
    banner(s_dataset_card, "Dataset and Model at a Glance")
    image(s_dataset_card, FIG / "class_dist.png",
          Inches(0.5), Inches(1.1), width=Inches(6.0))
    image(s_dataset_card, FIG / "architecture.png",
          Inches(6.8), Inches(1.1), width=Inches(6.2))
    tbox(s_dataset_card, Inches(0.6), Inches(5.5), Inches(12.2), Inches(1.7), [
        "Heart disease dataset - 246,022 records, 39 predictors, positive rate 0.0546 (class imbalance at left).",
        "System topology - 5 clients with disjoint IID partitions, single server, MLP 121-64-32-1 (at right).",
        "All experiments share this dataset, split, seed, and architecture - only the training procedure varies.",
    ], size=15)
    footer(s_dataset_card, 20, total)

    # Reorder: move dataset_card to position 4, shift thanks to 20.
    from pptx.oxml.ns import qn as _qn
    sldIdLst = prs.slides._sldIdLst
    ids = list(sldIdLst)
    # Current order (indexes): 0..18 = normal, 19 = thanks, 20 = dataset_card
    # Desired order: 0 title, 1 context, 2 pipeline, 3 setup, 4 dataset_card,
    # 5-18 results & closing, 19 thanks
    # Move id 20 (dataset_card) to position 4, and id 19 (thanks) to end.
    dataset_card_id = ids[-1]
    thanks_id = ids[-2]
    sldIdLst.remove(dataset_card_id)
    sldIdLst.remove(thanks_id)
    # Re-insert dataset_card at position 4
    sldIdLst.insert(4, dataset_card_id)
    # Append thanks at the end
    sldIdLst.append(thanks_id)

    prs.save(OUT)
    print(f"Saved {OUT} with {len(prs.slides)} slides")


if __name__ == "__main__":
    main()
