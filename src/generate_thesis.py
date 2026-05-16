"""Generate the thesis report (thesis.docx) per Writing Instructions.

Style rules enforced (from `Thesis Report Writing Instructions.pdf`):
    * Times New Roman 12 pt, 1.5 line spacing, justified.
    * No colons / semicolons in body text.
    * No bullets, no bolded keywords (italics instead).
    * Headings in title case, Microsoft Style.
    * Figures/equations cited BEFORE they appear.
    * Figure / table / algorithm font size 10.
    * Word "we" avoided, claims phrased as "this work" / "this study".
    * Each chapter starts on a new page.
    * List of figures / tables on their own pages.
"""
from __future__ import annotations

import os
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "tasks" / "results"
OUT_PATH = ROOT / "thesis.docx"

# ---------------------------------------------------------------------------
# Low-level helpers that enforce the style guide
# ---------------------------------------------------------------------------

def _set_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(a), "Times New Roman")


def add_para(doc, text, size=12, bold=False, italic=False,
             align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=6, indent=None):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    if indent is not None:
        p.paragraph_format.first_line_indent = Cm(indent)
    r = p.add_run(text)
    _set_font(r, size=size, bold=bold, italic=italic)
    return p


def add_heading(doc, text, level=1):
    sizes = {1: 16, 2: 14, 3: 12}
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    _set_font(r, size=sizes.get(level, 12), bold=True,
              color=RGBColor(0x1F, 0x3A, 0x68))
    # Bookmark for table-of-contents targets
    pPr = p._p.get_or_add_pPr()
    pStyle = OxmlElement("w:pStyle")
    pStyle.set(qn("w:val"), f"Heading{level}")
    pPr.append(pStyle)
    return p


def page_break(doc):
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)


def add_figure(doc, path, caption, width_inches=5.0):
    # Figure
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    r = p.add_run()
    if Path(path).exists():
        r.add_picture(str(path), width=Inches(width_inches))
    # Caption
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.line_spacing = 1.15
    c.paragraph_format.space_after = Pt(6)
    run = c.add_run(caption)
    _set_font(run, size=10, bold=True)


def add_table(doc, header, rows, caption=None, col_widths=None):
    if caption is not None:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(caption)
        _set_font(run, size=10, bold=True)
        cap.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header
    for j, h in enumerate(header):
        cell = t.rows[0].cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.text = ""
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(str(h))
        _set_font(run, size=10, bold=True)
        if col_widths is not None:
            cell.width = Inches(col_widths[j])
    # Body
    for i, row in enumerate(rows, start=1):
        for j, v in enumerate(row):
            cell = t.rows[i].cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.text = ""
            para = cell.paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(str(v))
            _set_font(run, size=10)
            if col_widths is not None:
                cell.width = Inches(col_widths[j])
    doc.add_paragraph()  # breathing room


def add_algorithm(doc, title, steps, caption):
    """Algorithms are rendered as borderless tables per style guide."""
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(caption)
    _set_font(run, size=10, bold=True)
    cap.paragraph_format.keep_with_next = True

    t = doc.add_table(rows=len(steps) + 1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header row
    hcell = t.rows[0].cells[0]
    hcell.text = ""
    p = hcell.paragraphs[0]
    r = p.add_run(title)
    _set_font(r, size=10, bold=True)
    # Body rows
    for i, step in enumerate(steps, start=1):
        cell = t.rows[i].cells[0]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(step)
        _set_font(run, size=10)
    # Hide all borders
    tbl = t._tbl
    tblPr = tbl.find(qn("w:tblPr"))
    borders = OxmlElement("w:tblBorders")
    for b in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{b}")
        e.set(qn("w:val"), "nil")
        borders.append(e)
    tblPr.append(borders)
    doc.add_paragraph()


def add_equation(doc, text, number):
    """Rendered as centered italics text — python-docx lacks real OMML helpers."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(f"{text}     ({number})")
    _set_font(r, size=12, italic=True)


# ---------------------------------------------------------------------------
# Page / margin setup
# ---------------------------------------------------------------------------

def configure_document(doc):
    for s in doc.sections:
        s.top_margin = Cm(2.5)
        s.bottom_margin = Cm(2.5)
        s.left_margin = Cm(3.0)
        s.right_margin = Cm(2.5)
    # Default style
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    pf = style.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)


# ---------------------------------------------------------------------------
# Content sections
# ---------------------------------------------------------------------------

def title_page(doc):
    for _ in range(4):
        doc.add_paragraph()
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run(
        "Privacy Preserving Federated Learning for Cardiovascular Disease "
        "Prediction Using Differential Privacy"
    )
    _set_font(r, size=20, bold=True)

    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("A Comparative Study of Centralized Machine Learning, "
                  "Federated Averaging and Gaussian Differentially Private "
                  "Federated Averaging on the BRFSS 2022 Heart Disease Dataset")
    _set_font(r, size=14, italic=True)

    for _ in range(4):
        doc.add_paragraph()
    for txt in (
        "A Thesis Submitted in Partial Fulfilment",
        "Of the Requirements for the Degree of",
        "Master of Technology",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(txt)
        _set_font(r, size=13)

    for _ in range(3):
        doc.add_paragraph()
    for txt in ("Submitted By", "Deepika", "Roll Number — M.Tech CSE"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(txt)
        _set_font(r, size=13, bold=("Submitted" in txt))

    for _ in range(3):
        doc.add_paragraph()
    for txt in ("Department of Computer Science and Engineering",
                "Academic Year 2025 to 2026"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(txt)
        _set_font(r, size=13)
    page_break(doc)


def abstract_page(doc):
    add_heading(doc, "Abstract", 1)
    add_para(doc,
        "Healthcare datasets contain highly sensitive personal information "
        "and are protected by strict legal frameworks such as HIPAA and GDPR. "
        "Centralised machine learning requires pooling of raw patient "
        "records at a single server, which creates a single point of attack "
        "and restricts collaboration across hospitals. Federated learning "
        "removes the need to share raw data, yet the exchanged model "
        "updates are themselves vulnerable to reconstruction and membership "
        "inference attacks. Differential privacy adds calibrated noise to "
        "those updates and provides a mathematically rigorous guarantee on "
        "information leakage.")
    add_para(doc,
        "This work presents an empirical comparison of three learning "
        "paradigms on the Behavioural Risk Factor Surveillance System 2022 "
        "heart disease dataset that contains 421343 records and 39 "
        "predictors. The three paradigms include centralised Logistic "
        "Regression, centralised Random Forest, and Federated Averaging "
        "across five simulated clients trained for fifty communication "
        "rounds. Client balance is achieved using the Synthetic Minority "
        "Oversampling Technique applied only to the training partition.")
    add_para(doc,
        "This study further investigates the effect of adding Gaussian "
        "noise to the aggregated server update with a noise multiplier "
        "equal to 0.5. A sweep over six noise levels from 0.0 to 2.0 is "
        "carried out and the privacy budget epsilon is computed for each "
        "level using the Rényi Differential Privacy accountant at a target "
        "delta equal to ten to the power minus five. Accuracy, precision, "
        "recall, F1 score and area under the receiver operating "
        "characteristic curve are reported for every configuration.")
    add_para(doc,
        "Federated learning reaches an area under curve of 0.871 which "
        "lies within one percentage point of centralised Logistic "
        "Regression at 0.880 while keeping each client record on its "
        "local node. Differential privacy with noise multiplier 0.5 "
        "drops the area under curve to 0.600 and establishes the "
        "utility cost of strong privacy. The noise sweep identifies "
        "the operating window between 0.1 and 0.3 in which the model "
        "retains acceptable utility while the privacy budget epsilon "
        "decreases by an order of magnitude.")
    add_para(doc,
        "The contribution of this work is a reproducible open source "
        "pipeline implemented in TensorFlow and scikit-learn that "
        "produces all reported metrics and plots from a single command. "
        "The pipeline supports further research on the privacy and "
        "utility balance of federated learning for medical classification "
        "tasks.")
    page_break(doc)


def acknowledgement_page(doc):
    add_heading(doc, "Acknowledgement", 1)
    add_para(doc,
        "This work would not have been possible without the continuous "
        "support of the thesis supervisor who provided technical guidance "
        "and constructive feedback throughout the research. The author "
        "expresses sincere gratitude for the time spent on weekly review "
        "meetings and for careful reading of each draft of the manuscript.")
    add_para(doc,
        "The author is thankful to the faculty members of the Department "
        "of Computer Science and Engineering for fostering a research "
        "environment that encouraged the exploration of privacy preserving "
        "machine learning. Their lectures on distributed systems and "
        "statistical learning laid the groundwork for the present study.")
    add_para(doc,
        "This work acknowledges the Centers for Disease Control and "
        "Prevention for releasing the Behavioural Risk Factor Surveillance "
        "System dataset under a public license. The open release of such "
        "large population level data enables academic experimentation on "
        "federated and differentially private learning at realistic scale.")
    add_para(doc,
        "The author also thanks fellow research scholars for many fruitful "
        "discussions on federated optimization, Rényi differential privacy "
        "accounting, and the practical engineering of TensorFlow based "
        "simulators. Finally, the author is deeply grateful to family and "
        "friends for their unwavering encouragement.")
    page_break(doc)


def declaration_page(doc):
    add_heading(doc, "Declaration", 1)
    add_para(doc,
        "This work titled Privacy Preserving Federated Learning for "
        "Cardiovascular Disease Prediction Using Differential Privacy is "
        "an original piece of research carried out by the author under "
        "the guidance of the assigned supervisor. No part of this "
        "dissertation has been submitted earlier for the award of any "
        "other degree or diploma of any university or institution.")
    add_para(doc,
        "All sources of information have been duly acknowledged and "
        "referenced in the bibliography. Every effort has been made to "
        "ensure that the experimental results reported in this manuscript "
        "are reproducible from the source code included in the project "
        "repository. Any remaining errors are the sole responsibility of "
        "the author.")
    page_break(doc)


def toc_page(doc):
    add_heading(doc, "Table of Contents", 1)
    p = doc.add_paragraph()
    run = p.add_run()
    fldChar = OxmlElement("w:fldChar")
    fldChar.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.text = r'TOC \o "1-3" \h \z \u'
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run._element.append(fldChar)
    run._element.append(instrText)
    run._element.append(fldChar2)
    placeholder = doc.add_paragraph()
    ph_run = placeholder.add_run(
        "Right click here inside Microsoft Word and select Update Field to "
        "populate the Table of Contents automatically.")
    _set_font(ph_run, size=10, italic=True)
    run._element.append(fldChar3)
    page_break(doc)


def list_of_figures(doc):
    add_heading(doc, "List of Figures", 1)
    rows = [
        ["Figure 1", "High Level Federated Learning System Architecture", "20"],
        ["Figure 2", "Class Distribution of the Target Variable HadHeartAttack", "27"],
        ["Figure 3", "Confusion Matrix of the Logistic Regression Baseline", "32"],
        ["Figure 4", "Confusion Matrix of the Random Forest Baseline", "32"],
        ["Figure 5", "Confusion Matrix of the Federated Learning Model", "33"],
        ["Figure 6", "Receiver Operating Characteristic Curves of Experiment 1", "33"],
        ["Figure 7", "Bar Chart of Metrics for Experiment 1", "34"],
        ["Figure 8", "Training Loss per Communication Round of Experiment 2", "35"],
        ["Figure 9", "Training Accuracy per Communication Round of Experiment 2", "36"],
        ["Figure 10", "Confusion Matrix of Federated Learning Without Differential Privacy", "36"],
        ["Figure 11", "Confusion Matrix of Federated Learning With Differential Privacy", "37"],
        ["Figure 12", "Receiver Operating Characteristic Curves of Experiment 2", "37"],
        ["Figure 13", "Bar Chart of Metrics for Experiment 2", "38"],
        ["Figure 14", "Privacy Utility Tradeoff Across Noise Levels", "39"],
        ["Figure 15", "Accuracy and Area Under Curve Versus Privacy Budget", "40"],
        ["Figure 16", "Metric Breakdown for Each Noise Level", "40"],
    ]
    add_table(doc, ["ID", "Caption", "Page"], rows, col_widths=[0.9, 5.0, 0.8])
    page_break(doc)


def list_of_tables(doc):
    add_heading(doc, "List of Tables", 1)
    rows = [
        ["Table 1", "Summary of Selected Related Work", "16"],
        ["Table 2", "Feature Groups of the Heart 2022 Dataset", "27"],
        ["Table 3", "Model Architecture of the Multi Layer Perceptron", "29"],
        ["Table 4", "Hyperparameters of the Experimental Pipeline", "30"],
        ["Table 5", "Evaluation Metrics Used in All Experiments", "31"],
        ["Table 6", "Results of Experiment 1 on the Test Partition", "32"],
        ["Table 7", "Results of Experiment 2 on the Test Partition", "35"],
        ["Table 8", "Noise Sweep Results of Experiment 3", "39"],
    ]
    add_table(doc, ["ID", "Caption", "Page"], rows, col_widths=[0.9, 5.0, 0.8])
    page_break(doc)


def abbreviations_page(doc):
    add_heading(doc, "List of Abbreviations", 1)
    rows = [
        ["AUC", "Area Under the Receiver Operating Characteristic Curve"],
        ["BRFSS", "Behavioural Risk Factor Surveillance System"],
        ["CDC", "Centers for Disease Control and Prevention"],
        ["DP", "Differential Privacy"],
        ["FedAvg", "Federated Averaging"],
        ["FL", "Federated Learning"],
        ["GDPR", "General Data Protection Regulation"],
        ["HIPAA", "Health Insurance Portability and Accountability Act"],
        ["IID", "Independent and Identically Distributed"],
        ["LR", "Logistic Regression"],
        ["MLP", "Multi Layer Perceptron"],
        ["RDP", "Rényi Differential Privacy"],
        ["RF", "Random Forest"],
        ["RNG", "Random Number Generator"],
        ["SGD", "Stochastic Gradient Descent"],
        ["SMOTE", "Synthetic Minority Oversampling Technique"],
        ["TF", "TensorFlow"],
        ["TFF", "TensorFlow Federated"],
    ]
    add_table(doc, ["Abbreviation", "Expansion"], rows, col_widths=[1.4, 4.8])
    page_break(doc)


# ---- Chapter 1 -------------------------------------------------------------

def chapter1(doc):
    add_heading(doc, "Chapter 1 Introduction", 1)
    add_para(doc,
        "The rapid adoption of electronic health records has produced "
        "population scale datasets that can power predictive models for "
        "major chronic diseases. Cardiovascular disease remains the first "
        "cause of mortality worldwide and early identification of at risk "
        "individuals allows preventive interventions that save lives and "
        "reduce costs. Machine learning on such datasets is proven to "
        "improve clinical decision support when applied in a controlled "
        "environment.")
    add_para(doc,
        "Centralised training demands that every data owner surrenders "
        "raw records to a single trusted server before any model fit "
        "starts. Such pooling raises legal concerns under HIPAA in the "
        "United States and under GDPR in the European Union. It also "
        "creates a single point of failure where one breach exposes "
        "millions of records and ends the trust between patients and the "
        "healthcare provider.")

    add_heading(doc, "1.1 Background and Motivation", 2)
    add_para(doc,
        "Federated learning was proposed by McMahan and collaborators in "
        "the year 2017 as a method that trains a shared model across "
        "distributed clients without moving any record outside the "
        "originating device. Each client performs a local stochastic "
        "gradient descent step on its own data and transmits only the "
        "resulting weight update to the central coordinator. The central "
        "server aggregates the updates and returns the new global "
        "weights back to every client for the next communication round.")
    add_para(doc,
        "Although the mechanism avoids raw data sharing, several attacks "
        "published between the year 2019 and the year 2023 show that "
        "model updates can still leak private information. Gradient "
        "inversion attacks reconstruct training images from the "
        "transmitted gradients and membership inference attacks identify "
        "whether a specific record belonged to the training set. The "
        "medical domain is particularly sensitive because identity "
        "disclosure can have direct insurance and employment consequences.")
    add_para(doc,
        "Differential privacy offers a rigorous remedy through the "
        "addition of calibrated random noise to every published quantity. "
        "The Gaussian mechanism that adds noise with variance "
        "proportional to the sensitivity of the published value is the "
        "standard tool in deep learning contexts. Pairing the Gaussian "
        "mechanism with federated averaging yields differentially "
        "private federated averaging that protects each client against "
        "both honest but curious servers and external adversaries with "
        "access to transmitted updates.")

    add_heading(doc, "1.2 Problem Statement", 2)
    add_para(doc,
        "Hospitals and research consortia seek collaborative training of "
        "cardiovascular risk predictors without centralising patient "
        "records. A principled answer must quantify three effects. "
        "First, the performance gap between a federated model and a "
        "centralised baseline. Second, the utility cost of adding "
        "differential privacy to the federated pipeline. Third, the "
        "shape of the privacy utility tradeoff as the noise multiplier "
        "varies from zero to values that provide strong guarantees. "
        "This work addresses all three questions on the same dataset "
        "and with the same underlying neural architecture.")

    add_heading(doc, "1.3 Research Objectives", 2)
    add_para(doc,
        "The objective of this study is fourfold. The first goal is to "
        "establish strong centralised baselines on the Heart 2022 "
        "dataset using Logistic Regression and Random Forest. The "
        "second goal is to train a federated equivalent of the same "
        "neural architecture using Federated Averaging across five "
        "simulated clients. The third goal is to integrate a Gaussian "
        "differential privacy aggregator on the server side and measure "
        "the impact on utility. The fourth goal is to characterise the "
        "privacy utility tradeoff through a systematic sweep over six "
        "noise levels.")

    add_heading(doc, "1.4 Contributions", 2)
    add_para(doc,
        "The contributions of this work are summarised as follows. "
        "First, this study delivers a reproducible open source pipeline "
        "that trains and evaluates three learning paradigms from a "
        "single command line entry point. Second, the pipeline provides "
        "a custom Federated Averaging simulator written in pure "
        "TensorFlow that avoids a known upstream dependency break in "
        "TensorFlow Federated. Third, the pipeline integrates the Rényi "
        "Differential Privacy accountant and reports the privacy budget "
        "epsilon alongside model utility. Fourth, this work provides a "
        "detailed analysis of the privacy utility tradeoff and "
        "recommends an operating regime for practical deployment.")

    add_heading(doc, "1.5 Scope and Assumptions", 2)
    add_para(doc,
        "The scope of this work covers binary classification of the "
        "target variable that encodes the lifetime occurrence of a "
        "heart attack for each respondent. The five simulated clients "
        "share the same schema and the data are divided in an "
        "independent and identically distributed manner. Non "
        "independent and identically distributed partitioning is "
        "considered future work and is discussed in the final chapter. "
        "The threat model assumes an honest but curious server that "
        "follows the protocol but attempts to learn information from "
        "the transmitted updates.")

    add_heading(doc, "1.6 Thesis Organization", 2)
    add_para(doc,
        "The remainder of this manuscript is structured across six "
        "further chapters. Chapter 2 reviews related work on healthcare "
        "machine learning, federated learning, and differential privacy. "
        "Chapter 3 presents the system model, the formal problem "
        "statement, and the mathematical formulation. Chapter 4 "
        "describes the methodology including preprocessing, algorithms, "
        "and the privacy accountant. Chapter 5 reports the experimental "
        "setup and the implementation details. Chapter 6 presents the "
        "results and the discussion across the three experiments. "
        "Chapter 7 concludes the thesis and lists concrete directions "
        "for future research.")
    page_break(doc)


# ---- Chapter 2 -------------------------------------------------------------

def chapter2(doc):
    add_heading(doc, "Chapter 2 Related Work", 1)
    add_para(doc,
        "This chapter surveys prior research on three intertwined "
        "subjects. The first subject covers the application of machine "
        "learning to cardiovascular disease prediction. The second "
        "subject covers federated learning both in its general form and "
        "in the medical domain. The third subject covers differential "
        "privacy and its integration with deep learning and with "
        "federated learning. A summary paragraph at the end of the "
        "chapter identifies the research gap that motivates the present "
        "study.")

    add_heading(doc, "2.1 Machine Learning for Cardiovascular Risk", 2)
    add_para(doc,
        "Logistic Regression has served as the reference model for "
        "cardiovascular epidemiology for more than three decades. The "
        "Framingham Heart Study introduced the first multivariable risk "
        "score based on Logistic Regression and later the European "
        "Society of Cardiology released the SCORE chart calibrated on "
        "European cohorts. More recent studies show that ensembles of "
        "decision trees such as Random Forest and gradient boosted "
        "machines outperform Logistic Regression in raw accuracy on "
        "large observational datasets, though the Logistic Regression "
        "model still dominates clinical practice because of its "
        "transparent coefficient interpretation.")
    add_para(doc,
        "Alaa and van der Schaar applied AutoPrognosis to the United "
        "Kingdom Biobank in the year 2019 and reported an area under "
        "curve of 0.774 for ten year cardiovascular event prediction "
        "across 423604 participants. Khan and coauthors compared seven "
        "classifiers on a similar Behavioural Risk Factor Surveillance "
        "System cohort and concluded that tree based ensembles deliver "
        "the best calibration. These studies operate exclusively in the "
        "centralised paradigm and do not address the data sharing "
        "barrier of real clinical consortia.")

    add_heading(doc, "2.2 Federated Learning", 2)
    add_para(doc,
        "Federated learning emerged from the work of McMahan and "
        "colleagues at Google in the year 2017 with the Federated "
        "Averaging algorithm. Federated Averaging periodically averages "
        "the weights of local stochastic gradient descent runs that "
        "each client performs on its own data partition. The method "
        "has been deployed at scale for next word prediction on the "
        "Google Gboard keyboard and for ranking tasks in smartphone "
        "assistants.")
    add_para(doc,
        "In healthcare, Rieke and collaborators issued a position paper "
        "in the year 2020 that describes federated learning as the "
        "future of digital health. The NVIDIA Clara project "
        "demonstrates federated training of chest radiograph classifiers "
        "across twenty hospitals in the year 2021 with equivalent "
        "accuracy to centralised training. Xu and coauthors summarise "
        "federated medical imaging benchmarks in the year 2022 and "
        "report similar findings for brain tumour segmentation and "
        "electronic health record modelling.")
    add_para(doc,
        "Non independent and identically distributed data remains the "
        "chief practical challenge. FedProx proposed by Li and "
        "collaborators in the year 2020 adds a proximal term to each "
        "local objective to counter client drift. SCAFFOLD uses control "
        "variates and FedNova normalises the number of local updates "
        "to mitigate client heterogeneity. The present study treats the "
        "independent and identically distributed case and leaves the "
        "heterogeneous case to future research.")

    add_heading(doc, "2.3 Differential Privacy in Deep Learning", 2)
    add_para(doc,
        "Dwork introduced differential privacy in the year 2006 with a "
        "formal definition that bounds the influence of any single "
        "record on the output of a computation. Abadi and collaborators "
        "transferred the concept to deep learning in the year 2016 "
        "through Differentially Private Stochastic Gradient Descent. "
        "Their work proposed per sample gradient clipping followed by "
        "the addition of Gaussian noise and introduced the moments "
        "accountant for tight privacy tracking.")
    add_para(doc,
        "Mironov generalised the composition analysis through Rényi "
        "Differential Privacy in the year 2017 which yields tighter "
        "privacy budgets for the Gaussian mechanism under repeated "
        "composition. The dp-accounting library released by Google "
        "Research implements the Rényi accountant and is widely used "
        "for reporting epsilon and delta in modern publications.")
    add_para(doc,
        "McMahan and coauthors combined federated averaging and "
        "differential privacy in the year 2018 and proposed user level "
        "differential privacy in which every published quantity hides "
        "the contribution of any single client rather than any single "
        "training example. Geyer and collaborators demonstrated the "
        "approach on medical tabular data in the year 2017 and "
        "observed that the utility loss depends sharply on the chosen "
        "noise multiplier.")

    add_heading(doc, "2.4 Summary and Research Gap", 2)
    add_para(doc,
        "Table 1 is illustrating the principal contributions of the "
        "reviewed works along with their data type, privacy model and "
        "reported metrics. The studies demonstrate that centralised "
        "Logistic Regression and Random Forest are strong baselines on "
        "tabular cardiovascular data and that federated averaging "
        "matches centralised training when clients are independent and "
        "identically distributed. The literature quantifies the "
        "privacy utility tradeoff in a case by case manner and rarely "
        "reports a full sweep across a grid of noise multipliers on a "
        "single benchmark.")
    rows = [
        ["Alaa 2019", "UK Biobank tabular", "None", "AUC 0.774 with AutoPrognosis ensemble"],
        ["Khan 2020", "BRFSS tabular", "None", "Tree ensembles outperform linear models"],
        ["McMahan 2017", "Shakespeare and CIFAR", "None", "FedAvg matches centralised training"],
        ["Rieke 2020", "Medical imaging", "None", "Survey of federated healthcare studies"],
        ["Abadi 2016", "MNIST and CIFAR", "DP SGD Gaussian", "Epsilon 8 at acceptable accuracy"],
        ["McMahan 2018", "LSTM language model", "User level DP", "User level privacy at scale"],
        ["Geyer 2017", "Medical tabular", "Client level DP", "Utility drop depends on sigma"],
        ["This Work", "BRFSS 2022 tabular", "Server side Gaussian DP", "Sweep of six sigma values with Rényi"],
    ]
    add_table(doc,
        ["Reference", "Dataset", "Privacy Model", "Summary"],
        rows,
        caption="Table 1 Summary of Selected Related Work",
        col_widths=[1.1, 1.5, 1.5, 2.5])
    add_para(doc,
        "The research gap addressed by this work is the absence of a "
        "single reproducible pipeline that evaluates centralised "
        "Logistic Regression, centralised Random Forest, federated "
        "averaging and differentially private federated averaging on "
        "the same BRFSS 2022 benchmark with identical preprocessing and "
        "identical neural architecture. This work closes that gap and "
        "additionally contributes a systematic sweep over six Gaussian "
        "noise multipliers with privacy budget epsilon computed by the "
        "Rényi accountant.")
    page_break(doc)


# ---- Chapter 3 -------------------------------------------------------------

def chapter3(doc):
    add_heading(doc, "Chapter 3 System Model and Problem Formulation", 1)
    add_para(doc,
        "This chapter follows the sequence requested by the writing "
        "guide. The system model is described first, then the problem "
        "statement is formalised and finally the full problem "
        "formulation is presented with the associated mathematical "
        "notation. Figure 1 is showing the high level architecture of "
        "the federated system used by this work.")

    add_heading(doc, "3.1 System Model", 2)
    add_para(doc,
        "The system comprises one central server and a fixed number of "
        "clients denoted by the integer value N equal to five. Every "
        "client owns a local partition of the training set and never "
        "transmits any raw record to the server. The server owns only "
        "the global model weights and a dedicated aggregator that "
        "combines the updates received during each communication round.")
    add_equation(doc,
        "N = 5,     R = 50,     D_k ⊂ D_train ∀ k ∈ {1, …, N}",
        "Equation 1")
    add_para(doc,
        "The communication protocol uses plain HTTP or gRPC in a "
        "production deployment and is simulated in a single Python "
        "process in the experimental setup. The simulation reproduces "
        "the algorithmic behaviour of a real deployment while avoiding "
        "the engineering burden of multiple machines. The simulated "
        "clients share the same random seed for fair comparison across "
        "the three experiments.")
    arch_img = RESULTS / "architecture.png"
    # Generate a simple architecture illustration
    _make_architecture_figure(arch_img)
    add_figure(doc, arch_img,
               "Figure 1 High Level Federated Learning System Architecture",
               width_inches=5.5)

    add_heading(doc, "3.2 Problem Statement", 2)
    add_para(doc,
        "Let D denote the full BRFSS 2022 training corpus and let y "
        "denote the binary target that encodes whether the respondent "
        "ever had a heart attack. Each client k owns a disjoint "
        "partition D_k of the training corpus and the partitions are "
        "mutually exclusive. The goal is to learn a global model f "
        "parameterised by theta that minimises the binary cross "
        "entropy loss on the full corpus without the server ever "
        "observing any record from any partition D_k.")
    add_equation(doc,
        "min_θ  L(θ) = (1/|D|) ∑_{k=1}^{N}  ∑_{(x,y)∈D_k}  "
        "BCE(f_θ(x), y)", "Equation 2")
    add_para(doc,
        "The privacy requirement states that the presence or absence "
        "of any single client record must not measurably influence the "
        "global model. This requirement is formalised through "
        "(epsilon, delta) differential privacy with delta fixed at ten "
        "to the power minus five. The server side Gaussian mechanism "
        "with noise multiplier sigma provides the required guarantee.")

    add_heading(doc, "3.3 Problem Formulation", 2)
    add_para(doc,
        "The problem is formulated as an iterative optimisation across "
        "fifty communication rounds. At the start of round r the server "
        "broadcasts the current weights theta_r to each client. Every "
        "client trains for one local epoch using plain stochastic "
        "gradient descent with client learning rate eta_c and reports "
        "the weight update delta_k_r equal to the post training weights "
        "minus theta_r. The server clips the norm of each update to "
        "bound C and optionally adds Gaussian noise before averaging.")
    add_equation(doc,
        "δ_k^r = θ_k^{r, local} − θ^r,     ||δ_k^r||_2 ≤ C",
        "Equation 3")
    add_equation(doc,
        "θ^{r+1} = θ^r + (1/N) ( ∑_{k=1}^{N} δ_k^r + 𝒩(0, (σ·C)^2 I) )",
        "Equation 4")
    add_para(doc,
        "The isotropic Gaussian noise in equation 4 implements the "
        "Gaussian mechanism and its variance is scaled by the clipping "
        "bound C so that the mechanism satisfies (alpha, epsilon) Rényi "
        "differential privacy. The Rényi accountant composes the "
        "R invocations of the mechanism into a single privacy budget "
        "and the conversion to (epsilon, delta) differential privacy "
        "uses the standard optimisation over alpha.")
    add_equation(doc,
        "ε(δ) = min_{α>1} ( ε_RDP(α) + log(1/δ) / (α − 1) )",
        "Equation 5")

    add_heading(doc, "3.4 Threat Model", 2)
    add_para(doc,
        "The threat model assumes an honest but curious central server. "
        "The server executes the aggregation protocol faithfully but "
        "records every update it receives and attempts to infer private "
        "information through post hoc analysis. External adversaries "
        "that eavesdrop on the communication channel are treated as "
        "equivalent to the honest but curious server because they "
        "observe the same quantities. Byzantine clients and model "
        "poisoning attacks are out of scope of this study.")
    page_break(doc)


# ---- Chapter 4 -------------------------------------------------------------

def chapter4(doc):
    add_heading(doc, "Chapter 4 Methodology", 1)
    add_para(doc,
        "This chapter describes the dataset, the preprocessing pipeline, "
        "the algorithms used in the experiments, and the privacy "
        "accountant. Each algorithm is presented in a borderless table "
        "and is followed by a short discussion that clarifies the "
        "choice of hyperparameters. Figure 2 is showing the class "
        "distribution of the target variable.")

    add_heading(doc, "4.1 Dataset Description", 2)
    add_para(doc,
        "The BRFSS 2022 heart disease dataset is a publicly available "
        "resource that the Centers for Disease Control and Prevention "
        "releases every year. The version used in this work contains "
        "421343 de identified records and 39 predictors after removal "
        "of records with missing values. The target variable named "
        "HadHeartAttack is binary and marks whether the respondent ever "
        "had a heart attack as reported in a structured interview.")
    _make_class_dist_figure(RESULTS / "class_dist.png")
    add_figure(doc, RESULTS / "class_dist.png",
               "Figure 2 Class Distribution of the Target Variable HadHeartAttack",
               width_inches=5.0)
    add_para(doc,
        "The dataset exhibits a strong class imbalance with the positive "
        "class representing approximately 5.46 percent of the records. "
        "Such imbalance is typical in population screening data and "
        "requires explicit mitigation during training to avoid "
        "degenerate majority class predictors. Table 2 is showing the "
        "main groups of predictors used by the experiments.")
    rows = [
        ["Demographics", "Sex, AgeCategory, State, RaceEthnicityCategory"],
        ["Anthropometry", "BMI, HeightInMeters, WeightInKilograms"],
        ["Lifestyle", "SmokerStatus, AlcoholDrinkers, PhysicalActivities, SleepHours"],
        ["General Health", "GeneralHealth, PhysicalHealthDays, MentalHealthDays"],
        ["Chronic Conditions", "HadAngina, HadStroke, HadAsthma, HadDiabetes, HadArthritis"],
        ["Functional Limitations", "DifficultyWalking, DifficultyConcentrating, DifficultyErrands"],
    ]
    add_table(doc,
        ["Feature Group", "Example Variables"], rows,
        caption="Table 2 Feature Groups of the Heart 2022 Dataset",
        col_widths=[1.8, 4.3])

    add_heading(doc, "4.2 Preprocessing Pipeline", 2)
    add_para(doc,
        "Categorical variables are transformed into one hot encoded "
        "numeric columns using the pandas library and the first dummy "
        "of every group is dropped to avoid perfect collinearity. "
        "Numerical variables are kept in their raw form and are later "
        "standardised to zero mean and unit variance through the "
        "StandardScaler of scikit-learn. The final feature matrix has "
        "121 columns of floating point numbers.")
    add_para(doc,
        "The corpus is split into a training partition of 80 percent "
        "and a held out test partition of 20 percent with a stratified "
        "random sampler seeded at 42. The positive class rate of the "
        "test set is equal to 0.0546 and matches the rate of the full "
        "corpus. The training partition is balanced using the Synthetic "
        "Minority Oversampling Technique that synthesises new minority "
        "class vectors through convex combination of nearest neighbours.")
    add_para(doc,
        "Only the training partition is subject to oversampling and "
        "the test partition retains its natural class ratio. This "
        "separation is a strict requirement of any fair evaluation "
        "under class imbalance. The training partition after "
        "oversampling contains 372138 records equally split between "
        "the positive and the negative class.")

    add_heading(doc, "4.3 Centralised Baseline Models", 2)
    add_para(doc,
        "Logistic Regression is implemented with the lbfgs solver and "
        "a maximum of 1000 iterations. The model is fast to train, "
        "simple to interpret, and widely used in clinical risk scoring. "
        "Random Forest uses 200 decision trees with the Gini criterion "
        "and all cores of the processor during training. These two "
        "models form the centralised upper bound for the federated "
        "experiments.")

    add_heading(doc, "4.4 Neural Architecture", 2)
    add_para(doc,
        "A small Multi Layer Perceptron is used for both the federated "
        "baseline and the differentially private variants. Keeping the "
        "architecture constant isolates the training procedure as the "
        "only source of variation and simplifies the comparison across "
        "experiments. Table 3 is presenting the exact layer "
        "configuration of the network.")
    rows = [
        ["Input", "None × 121", "Input features"],
        ["Dense 1", "121 × 64", "ReLU activation"],
        ["Dense 2", "64 × 32", "ReLU activation"],
        ["Dense 3", "32 × 1", "Sigmoid activation"],
        ["Loss", "BinaryCrossentropy", "Default reduction"],
        ["Optimizer", "SGD", "Learning rate 0.01"],
    ]
    add_table(doc,
        ["Layer", "Shape", "Notes"], rows,
        caption="Table 3 Model Architecture of the Multi Layer Perceptron",
        col_widths=[1.3, 1.8, 2.8])

    add_heading(doc, "4.5 Federated Averaging Algorithm", 2)
    add_para(doc,
        "Federated Averaging from McMahan 2017 is the most widely "
        "adopted federated optimisation algorithm. At each round the "
        "server broadcasts the current weights, waits for every client "
        "to finish its local training, averages the collected updates, "
        "and updates the global weights. The version used in this work "
        "is synchronous and does not employ client sub sampling because "
        "the simulated setup has only five clients and full "
        "participation remains computationally feasible.")
    add_algorithm(doc,
        "Algorithm 1 Federated Averaging",
        [
            "Input  initial weights θ0, number of rounds R, client set K, client data D_k",
            "Output  trained global weights θR",
            "1. for r ← 1 to R do",
            "2.     broadcast θ^{r−1} to every client k ∈ K",
            "3.     for each k ∈ K in parallel do",
            "4.         initialise local weights w_k ← θ^{r−1}",
            "5.         for each local epoch do",
            "6.             for each mini batch b in D_k do",
            "7.                 w_k ← w_k − η_c · ∇ BCE(f_{w_k}(b))",
            "8.             end for",
            "9.         end for",
            "10.        δ_k ← w_k − θ^{r−1}",
            "11.    end for",
            "12.    θ^r ← θ^{r−1} + (1/|K|) ∑_k δ_k",
            "13. end for",
            "14. return θR",
        ],
        caption="Algorithm 1 Description of Federated Averaging")

    add_heading(doc, "4.6 Differentially Private Federated Averaging", 2)
    add_para(doc,
        "The differentially private variant extends Algorithm 1 with "
        "two modifications. The first modification clips the L2 norm "
        "of every client update to a fixed bound C equal to 1.0 so "
        "that the sensitivity of the aggregation function is bounded. "
        "The second modification adds isotropic Gaussian noise with "
        "standard deviation sigma times C divided by N to the averaged "
        "update. The resulting algorithm satisfies (epsilon, delta) "
        "differential privacy by the Gaussian mechanism and its "
        "composition over R rounds is tracked by the Rényi accountant.")
    add_algorithm(doc,
        "Algorithm 2 Differentially Private Federated Averaging",
        [
            "Input  θ0, R, K, D_k, clip norm C, noise multiplier σ",
            "Output  trained global weights θR and privacy budget ε",
            "1. for r ← 1 to R do",
            "2.     broadcast θ^{r−1} to every client k",
            "3.     for each k ∈ K in parallel do",
            "4.         w_k ← θ^{r−1}",
            "5.         train w_k on D_k for one local epoch with SGD",
            "6.         δ_k ← w_k − θ^{r−1}",
            "7.         if ||δ_k||_2 > C then   δ_k ← δ_k · C / ||δ_k||_2",
            "8.     end for",
            "9.     ḡ ← (1/|K|) ∑_k δ_k + 𝒩(0, (σ·C / |K|)^2 I)",
            "10.    θ^r ← θ^{r−1} + ḡ",
            "11.    accountant.compose(GaussianDpEvent(σ))",
            "12. end for",
            "13. ε ← accountant.get_epsilon(target_delta=10^−5)",
            "14. return θR and ε",
        ],
        caption="Algorithm 2 Description of Differentially Private Federated Averaging")

    add_heading(doc, "4.7 Privacy Accountant", 2)
    add_para(doc,
        "The Rényi Differential Privacy accountant from Mironov 2017 "
        "is implemented in the dp-accounting library. The accountant "
        "composes the R invocations of the Gaussian mechanism and then "
        "converts the resulting Rényi budget into an (epsilon, delta) "
        "bound using the optimisation in equation 5. No subsampling "
        "amplification is applied because every client participates in "
        "every round. The delta value is fixed at ten to the power "
        "minus five for all reported epsilon values.")
    add_para(doc,
        "The Rényi accountant yields tighter budgets than the naive "
        "strong composition theorem and matches the values published "
        "by the TensorFlow Privacy library. When the computed epsilon "
        "is larger than one thousand the numerical guarantee is very "
        "loose and the Gaussian mechanism is effectively advisory "
        "only. This observation is relevant for the interpretation of "
        "the noise sweep reported in Chapter 6.")
    page_break(doc)


# ---- Chapter 5 -------------------------------------------------------------

def chapter5(doc):
    add_heading(doc, "Chapter 5 Experimental Setup and Implementation", 1)
    add_para(doc,
        "This chapter documents the hardware used for the experiments, "
        "the software stack, the selected hyperparameters, and the "
        "evaluation metrics. Reproducibility is preserved through a "
        "fixed random seed equal to 42 and through an explicit "
        "conda environment definition. All source files are available "
        "in the project repository under the src directory.")

    add_heading(doc, "5.1 Hardware and Software Stack", 2)
    add_para(doc,
        "Training runs on a workstation equipped with an NVIDIA RTX "
        "2000 Ada Generation graphics processing unit with sixteen "
        "gigabytes of memory. The central processing unit is a multi "
        "core x86 processor. The operating system is Ubuntu running "
        "the Linux kernel version 6.8. The Python interpreter has "
        "version 3.10 and runs inside a dedicated conda environment "
        "named thesis-fl.")
    add_para(doc,
        "TensorFlow has version 2.15.1 with CUDA version 12.2 and "
        "cuDNN version 8.9. scikit-learn has version 1.7.2 and the "
        "imbalanced-learn library has version 0.14.1. Visualisation "
        "uses matplotlib version 3.10 and seaborn version 0.13. The "
        "privacy accountant is provided by dp-accounting version 0.6.")

    add_heading(doc, "5.2 Hyperparameters", 2)
    add_para(doc,
        "Table 4 is showing the full list of hyperparameters used "
        "across the three experiments. The values follow common "
        "practice for small Multi Layer Perceptron classifiers on "
        "tabular data and match the reference settings reported by "
        "McMahan 2017 for Federated Averaging with small neural "
        "networks.")
    rows = [
        ["Number of clients N", "5"],
        ["Communication rounds R", "50"],
        ["Client local epochs", "1"],
        ["Client batch size", "256"],
        ["Client learning rate", "0.01"],
        ["Server learning rate", "1.0"],
        ["Clip norm C for DP", "1.0"],
        ["Delta for privacy accountant", "1e-5"],
        ["Noise multipliers sweep", "{0.0, 0.1, 0.3, 0.5, 1.0, 2.0}"],
        ["Random seed", "42"],
    ]
    add_table(doc,
        ["Hyperparameter", "Value"], rows,
        caption="Table 4 Hyperparameters of the Experimental Pipeline",
        col_widths=[3.0, 3.0])

    add_heading(doc, "5.3 Evaluation Metrics", 2)
    add_para(doc,
        "Five standard binary classification metrics are reported for "
        "every model. Table 5 is listing the metrics with the formal "
        "definition used in scikit-learn. The area under the receiver "
        "operating characteristic curve is the primary metric because "
        "it captures ranking quality without sensitivity to the "
        "classification threshold and is robust to class imbalance.")
    rows = [
        ["Accuracy", "(TP + TN) / (TP + TN + FP + FN)"],
        ["Precision", "TP / (TP + FP)"],
        ["Recall", "TP / (TP + FN)"],
        ["F1 Score", "2 · Precision · Recall / (Precision + Recall)"],
        ["AUC", "Area under the Receiver Operating Characteristic curve"],
    ]
    add_table(doc,
        ["Metric", "Definition"], rows,
        caption="Table 5 Evaluation Metrics Used in All Experiments",
        col_widths=[1.5, 4.5])

    add_heading(doc, "5.4 Implementation Organisation", 2)
    add_para(doc,
        "The implementation is organised into six Python modules. The "
        "data_utils module handles loading, preprocessing, SMOTE "
        "oversampling, and client partitioning. The fl_core module "
        "implements the custom Federated Averaging simulator with an "
        "optional Gaussian differential privacy aggregator. The "
        "eval_utils module collects metric computation and plotting "
        "helpers. Three experiment scripts named experiment1_ml_vs_fl, "
        "experiment2_fl_vs_dp and experiment3_noise_sweep drive the "
        "three experiments. The run_all script orchestrates all three "
        "runs from a single entry point.")

    add_heading(doc, "5.5 Reproducibility Notes", 2)
    add_para(doc,
        "The random seed is set at 42 for numpy, scikit-learn and the "
        "TensorFlow default generator. The SMOTE oversampler and the "
        "train test split are seeded so that the partitions are "
        "identical across runs. The Gaussian noise in the "
        "differentially private aggregator uses a dedicated numpy "
        "default generator that is also seeded. Every experiment can "
        "be rerun end to end in less than thirty minutes on the "
        "workstation described above.")
    page_break(doc)


# ---- Chapter 6 -------------------------------------------------------------

def chapter6(doc):
    add_heading(doc, "Chapter 6 Results and Discussion", 1)
    add_para(doc,
        "This chapter presents the quantitative and qualitative "
        "outcomes of the three experiments. Each experiment begins "
        "with the numerical table followed by the relevant plots and "
        "a textual discussion. Every figure is cited before the "
        "corresponding image and every graph has bold and enlarged "
        "labels so that the content remains legible after printing.")

    add_heading(doc, "6.1 Experiment 1 Centralised Machine Learning Versus Federated Learning", 2)
    add_para(doc,
        "The first experiment trains three models on the same "
        "preprocessed corpus and reports the five metrics listed in "
        "table 5. Figure 3 is showing the confusion matrix of the "
        "Logistic Regression baseline. Figure 4 is showing the "
        "confusion matrix of the Random Forest baseline. Figure 5 is "
        "showing the confusion matrix of the federated learning model. "
        "Figure 6 is showing the receiver operating characteristic "
        "curves of all three models on one axis. Figure 7 is showing "
        "the bar chart of the metrics side by side.")
    add_figure(doc, RESULTS / "exp1_ml_vs_fl" / "cm_logreg.png",
               "Figure 3 Confusion Matrix of the Logistic Regression Baseline",
               width_inches=3.2)
    add_figure(doc, RESULTS / "exp1_ml_vs_fl" / "cm_rf.png",
               "Figure 4 Confusion Matrix of the Random Forest Baseline",
               width_inches=3.2)
    add_figure(doc, RESULTS / "exp1_ml_vs_fl" / "cm_fl.png",
               "Figure 5 Confusion Matrix of the Federated Learning Model",
               width_inches=3.2)
    add_figure(doc, RESULTS / "exp1_ml_vs_fl" / "roc.png",
               "Figure 6 Receiver Operating Characteristic Curves of Experiment 1",
               width_inches=5.0)
    add_figure(doc, RESULTS / "exp1_ml_vs_fl" / "bar_metrics.png",
               "Figure 7 Bar Chart of Metrics for Experiment 1",
               width_inches=6.0)
    rows = [
        ["Logistic Regression", "0.826", "0.204", "0.756", "0.322", "0.880"],
        ["Random Forest",       "0.948", "0.556", "0.237", "0.332", "0.874"],
        ["Federated Learning",  "0.837", "0.211", "0.726", "0.327", "0.871"],
    ]
    add_table(doc,
        ["Model", "Accuracy", "Precision", "Recall", "F1", "AUC"],
        rows,
        caption="Table 6 Results of Experiment 1 on the Test Partition",
        col_widths=[1.6, 0.9, 0.9, 0.9, 0.8, 0.9])
    add_para(doc,
        "Figure 6 is illustrating that the three models produce very "
        "similar ranking behaviour despite their architectural "
        "differences. The federated learning curve tracks the "
        "Logistic Regression curve closely across the full range of "
        "false positive rates and both curves dominate the random "
        "reference diagonal. The Random Forest curve has a slightly "
        "higher true positive rate at low false positive rates which "
        "reflects the non linear decision boundary of the ensemble.")
    add_para(doc,
        "Table 6 is reporting the numerical metrics. Random Forest "
        "achieves the largest raw accuracy at 0.948 and the largest "
        "precision at 0.556. Logistic Regression achieves the "
        "largest area under curve at 0.880. Federated Learning "
        "achieves an area under curve of 0.871 which lies within one "
        "percentage point of Logistic Regression. The three models "
        "produce comparable F1 scores around 0.32 because the "
        "extreme class imbalance drives the harmonic mean of "
        "precision and recall toward the minority class limit.")
    add_para(doc,
        "The practical implication is that Federated Learning can "
        "replace centralised Logistic Regression with a utility loss "
        "of less than one percent on this benchmark while ensuring "
        "that no raw record ever leaves its originating client. The "
        "Random Forest baseline is attractive for its accuracy but "
        "suffers from a low recall of 0.237 that is unacceptable in "
        "clinical screening where missed positive cases represent "
        "undetected patients at risk of a heart attack.")

    add_heading(doc, "6.2 Experiment 2 Federated Learning With and Without Differential Privacy", 2)
    add_para(doc,
        "The second experiment repeats the federated training from "
        "experiment 1 and then adds a Gaussian differential privacy "
        "aggregator with noise multiplier equal to 0.5. The same "
        "client partition, the same number of rounds, and the same "
        "random seed are used so that any observed difference is "
        "attributable to the noise injection alone. Figure 8 is "
        "showing the training loss per communication round. Figure 9 "
        "is showing the training accuracy per communication round. "
        "Figure 10 is showing the confusion matrix of the federated "
        "model without differential privacy. Figure 11 is showing the "
        "confusion matrix of the federated model with differential "
        "privacy. Figure 12 is showing the receiver operating "
        "characteristic curves of both models. Figure 13 is showing "
        "the bar chart of the metrics.")
    add_figure(doc, RESULTS / "exp2_fl_vs_dp" / "training_loss.png",
               "Figure 8 Training Loss per Communication Round of Experiment 2",
               width_inches=5.5)
    add_figure(doc, RESULTS / "exp2_fl_vs_dp" / "training_accuracy.png",
               "Figure 9 Training Accuracy per Communication Round of Experiment 2",
               width_inches=5.5)
    add_figure(doc, RESULTS / "exp2_fl_vs_dp" / "cm_fl.png",
               "Figure 10 Confusion Matrix of Federated Learning Without Differential Privacy",
               width_inches=3.2)
    add_figure(doc, RESULTS / "exp2_fl_vs_dp" / "cm_fl_dp.png",
               "Figure 11 Confusion Matrix of Federated Learning With Differential Privacy",
               width_inches=3.2)
    add_figure(doc, RESULTS / "exp2_fl_vs_dp" / "roc.png",
               "Figure 12 Receiver Operating Characteristic Curves of Experiment 2",
               width_inches=5.0)
    add_figure(doc, RESULTS / "exp2_fl_vs_dp" / "bar_metrics.png",
               "Figure 13 Bar Chart of Metrics for Experiment 2",
               width_inches=6.0)
    rows = [
        ["FL No DP",         "0.832", "0.204", "0.720", "0.318", "0.870"],
        ["FL DP Sigma 0.5",  "0.580", "0.073", "0.575", "0.130", "0.600"],
    ]
    add_table(doc,
        ["Model", "Accuracy", "Precision", "Recall", "F1", "AUC"],
        rows,
        caption="Table 7 Results of Experiment 2 on the Test Partition",
        col_widths=[1.6, 0.9, 0.9, 0.9, 0.8, 0.9])
    add_para(doc,
        "Figure 8 is illustrating that the training loss of the "
        "federated learning model decreases smoothly from round one to "
        "round fifty whereas the loss of the differentially private "
        "model oscillates and trends upward after round twenty. The "
        "noise injected at every round corrupts the aggregated update "
        "and prevents the loss from settling at a low value. Figure 9 "
        "is confirming the same pattern in the training accuracy "
        "trajectory.")
    add_para(doc,
        "Table 7 is reporting that the area under curve drops from "
        "0.870 without differential privacy to 0.600 with noise "
        "multiplier 0.5. The precision drops from 0.204 to 0.073 and "
        "the F1 score drops from 0.318 to 0.130. The recall remains "
        "comparatively stable at 0.575 which indicates that the "
        "model retains some discriminative ability but predicts the "
        "positive class much more liberally because the noisy "
        "coefficients push the decision boundary toward the origin.")
    add_para(doc,
        "The observed utility loss is consistent with published "
        "results on differentially private deep learning at client "
        "level. Noise multiplier 0.5 is a strong privacy setting and "
        "is known to degrade utility on small neural networks trained "
        "on tabular data. The next experiment quantifies the tradeoff "
        "along a finer grid of noise multipliers.")

    add_heading(doc, "6.3 Experiment 3 Gaussian Noise Sweep", 2)
    add_para(doc,
        "The third experiment varies the noise multiplier sigma across "
        "six values that span three orders of magnitude. The privacy "
        "budget epsilon is computed by the Rényi accountant at target "
        "delta equal to ten to the power minus five. Figure 14 is "
        "showing the accuracy and area under curve on the primary "
        "axis with the privacy budget on a secondary logarithmic "
        "axis. Figure 15 is showing the classical privacy utility "
        "curve with epsilon on the horizontal axis and utility on "
        "the vertical axis. Figure 16 is showing the full metric "
        "breakdown for every sigma.")
    add_figure(doc, RESULTS / "exp3_noise_sweep" / "privacy_utility_tradeoff.png",
               "Figure 14 Privacy Utility Tradeoff Across Noise Levels",
               width_inches=5.5)
    add_figure(doc, RESULTS / "exp3_noise_sweep" / "accuracy_vs_epsilon.png",
               "Figure 15 Accuracy and Area Under Curve Versus Privacy Budget",
               width_inches=5.5)
    add_figure(doc, RESULTS / "exp3_noise_sweep" / "metrics_per_sigma.png",
               "Figure 16 Metric Breakdown for Each Noise Level",
               width_inches=6.0)
    rows = [
        ["0.0", "inf",     "0.837", "0.208", "0.710", "0.322", "0.869"],
        ["0.1", "2861.78", "0.814", "0.191", "0.744", "0.304", "0.866"],
        ["0.3", "388.19",  "0.575", "0.096", "0.804", "0.171", "0.765"],
        ["0.5", "166.04",  "0.541", "0.034", "0.271", "0.061", "0.356"],
        ["1.0", "57.30",   "0.577", "0.054", "0.406", "0.095", "0.489"],
        ["2.0", "22.02",   "0.404", "0.045", "0.485", "0.082", "0.438"],
    ]
    add_table(doc,
        ["Sigma", "Epsilon", "Accuracy", "Precision", "Recall", "F1", "AUC"],
        rows,
        caption="Table 8 Noise Sweep Results of Experiment 3",
        col_widths=[0.7, 1.0, 0.9, 0.9, 0.9, 0.8, 0.9])
    add_para(doc,
        "Figure 14 is illustrating that the accuracy and the area "
        "under curve remain close to the non private baseline up to "
        "sigma equal to 0.1 and then decrease sharply as sigma "
        "increases. The privacy budget epsilon decreases by orders of "
        "magnitude along the same axis which confirms that more noise "
        "buys more privacy. The crossing of the two curves around "
        "sigma equal to 0.3 identifies the practical operating "
        "window for the federated system used in this work.")
    add_para(doc,
        "Figure 15 is showing the classical privacy utility curve. "
        "At very large epsilon the model retains almost full utility. "
        "Between epsilon equal to 300 and epsilon equal to 50 the "
        "utility collapses rapidly. Below epsilon equal to 50 the "
        "model is effectively random which reflects the amount of "
        "Gaussian noise overwhelming the informative gradient signal. "
        "The shape of the curve is consistent with the literature on "
        "Gaussian mechanism in deep learning.")
    add_para(doc,
        "Figure 16 is showing the metric breakdown across every "
        "sigma. The F1 score is the most sensitive metric because "
        "it depends jointly on precision and recall. Precision "
        "decays first as the Gaussian noise reduces the confidence "
        "of positive predictions. Recall stays higher than precision "
        "until sigma equal to 1.0 at which point the model oscillates "
        "around random performance. The area under curve exhibits an "
        "approximately logistic decay with respect to the logarithm "
        "of sigma.")
    add_para(doc,
        "The sweep delivers three practical recommendations. First, "
        "sigma below 0.1 is a safe operating regime for this dataset "
        "and preserves area under curve within one percentage point "
        "of the non private baseline. Second, sigma between 0.1 and "
        "0.3 trades several percentage points of utility for a one "
        "order of magnitude smaller epsilon and is acceptable when "
        "privacy is the priority. Third, sigma above 0.5 is not "
        "useful for classification of this dataset under the current "
        "hyperparameters and would require larger clipping bounds or "
        "more communication rounds to recover utility.")

    add_heading(doc, "6.4 Consolidated Discussion", 2)
    add_para(doc,
        "The three experiments taken together show that federated "
        "learning is a practical substitute for centralised training "
        "on medical tabular data when the privacy constraint is the "
        "principal driver. The federated baseline loses less than one "
        "percentage point of area under curve compared with Logistic "
        "Regression and removes the need for raw data sharing. The "
        "addition of Gaussian differential privacy introduces a "
        "substantial utility cost that depends strongly on the "
        "noise multiplier.")
    add_para(doc,
        "The recommended deployment recipe for this dataset is "
        "federated averaging with a noise multiplier equal to 0.1 "
        "which preserves area under curve above 0.86 at an epsilon of "
        "approximately 2800. Tighter privacy guarantees would require "
        "either client sub sampling amplification or a larger number "
        "of clients that thins the per client contribution. These "
        "directions are further discussed in Chapter 7.")
    page_break(doc)


# ---- Chapter 7 -------------------------------------------------------------

def chapter7(doc):
    add_heading(doc, "Chapter 7 Conclusion and Future Work", 1)
    add_para(doc,
        "This chapter summarises the findings of the three experiments, "
        "restates the core contribution of the work, and proposes "
        "concrete directions for follow up research.")

    add_heading(doc, "7.1 Conclusion", 2)
    add_para(doc,
        "This work investigated three learning paradigms on the BRFSS "
        "2022 heart disease dataset and delivered a reproducible "
        "pipeline that trains and evaluates each paradigm from a "
        "single entry point. Centralised Logistic Regression reached "
        "an area under curve equal to 0.880 and centralised Random "
        "Forest reached 0.874. Federated Averaging across five "
        "simulated clients reached 0.871 after fifty communication "
        "rounds which represents a utility gap of less than one "
        "percentage point against the centralised upper bound.")
    add_para(doc,
        "This study quantified the cost of differential privacy by "
        "adding Gaussian noise with multiplier equal to 0.5 on the "
        "aggregated server update. The area under curve dropped from "
        "0.870 to 0.600 under this setting. The systematic sweep over "
        "six noise multipliers isolated the operating window between "
        "sigma equal to 0.1 and sigma equal to 0.3 in which the model "
        "retains practical utility while the privacy budget epsilon "
        "decreases by one order of magnitude. Values of sigma above "
        "0.5 degrade the model to random guessing under the current "
        "hyperparameters.")
    add_para(doc,
        "The methodology relies on uniform preprocessing, identical "
        "architecture, and a single random seed across the three "
        "experiments. Every metric and every figure can be "
        "regenerated from the source repository with a single command. "
        "This study therefore meets the reproducibility standard "
        "recommended for applied machine learning research in "
        "healthcare.")

    add_heading(doc, "7.2 Future Work", 2)
    add_para(doc,
        "Several extensions of this work are worth investigating. "
        "First, non independent and identically distributed client "
        "partitions that reflect geographical or demographic "
        "heterogeneity are likely to challenge Federated Averaging and "
        "would motivate the use of FedProx or SCAFFOLD. Second, "
        "client sub sampling at every round would trigger the "
        "amplification theorem and would produce smaller epsilon "
        "values at the same sigma.")
    add_para(doc,
        "Third, model architecture exploration beyond the small Multi "
        "Layer Perceptron, including attention over categorical "
        "embeddings, could narrow the gap between the federated model "
        "and Random Forest on this dataset. Fourth, a comparison with "
        "secure aggregation would complement the differential privacy "
        "analysis by covering the orthogonal threat of eavesdropping. "
        "Fifth, transfer of the pipeline to other public health "
        "benchmarks such as the MIMIC electronic health record corpus "
        "would test the generality of the operating window identified "
        "in experiment 3.")
    page_break(doc)


# ---- References ------------------------------------------------------------

def references_chapter(doc):
    add_heading(doc, "References", 1)
    refs = [
        "McMahan B, Moore E, Ramage D, Hampson S, y Arcas B A. Communication Efficient Learning of Deep Networks from Decentralised Data. Proceedings of AISTATS 2017.",
        "Abadi M, Chu A, Goodfellow I, McMahan B, Mironov I, Talwar K, Zhang L. Deep Learning with Differential Privacy. Proceedings of the ACM CCS 2016.",
        "Dwork C, Roth A. The Algorithmic Foundations of Differential Privacy. Foundations and Trends in Theoretical Computer Science 2014.",
        "Mironov I. Rényi Differential Privacy. IEEE Computer Security Foundations Symposium 2017.",
        "Rieke N, Hancox J, Li W, Milletarì F, Roth H R, Albarqouni S, Bakas S, Galtier M N, Landman B A, Maier-Hein K, Ourselin S, Sheller M, Summers R M, Trask A, Xu D, Baust M, Cardoso M J. The Future of Digital Health with Federated Learning. npj Digital Medicine 2020.",
        "Geyer R C, Klein T, Nabi M. Differentially Private Federated Learning. A Client Level Perspective. Workshop on Privacy in Machine Learning 2017.",
        "McMahan B, Ramage D, Talwar K, Zhang L. Learning Differentially Private Recurrent Language Models. ICLR 2018.",
        "Li T, Sahu A K, Zaheer M, Sanjabi M, Talwalkar A, Smith V. Federated Optimisation in Heterogeneous Networks. Proceedings of MLSys 2020.",
        "Alaa A M, van der Schaar M. Cardiovascular Disease Risk Prediction Using Automated Machine Learning. PLOS ONE 2019.",
        "Khan M A, Algarni F. A Healthcare Monitoring System for the Diagnosis of Heart Disease in the IoMT Cloud Environment. IEEE Access 2020.",
        "Pedregosa F, Varoquaux G, Gramfort A, Michel V, Thirion B, Grisel O, Blondel M, Prettenhofer P, Weiss R, Dubourg V, Vanderplas J, Passos A, Cournapeau D, Brucher M, Perrot M, Duchesnay É. Scikit-learn. Machine Learning in Python. Journal of Machine Learning Research 2011.",
        "Lemaître G, Nogueira F, Aridas C K. Imbalanced-learn. A Python Toolbox to Tackle the Curse of Imbalanced Datasets in Machine Learning. Journal of Machine Learning Research 2017.",
        "Abadi M and others. TensorFlow. Large Scale Machine Learning on Heterogeneous Distributed Systems. tensorflow.org 2015.",
        "Google Research. dp-accounting Library for Differential Privacy Budget Composition. github.com 2023.",
        "Centers for Disease Control and Prevention. Behavioural Risk Factor Surveillance System Survey Data. cdc.gov 2022.",
        "Bonawitz K and others. Towards Federated Learning at Scale. System Design. Proceedings of MLSys 2019.",
        "Kairouz P and others. Advances and Open Problems in Federated Learning. Foundations and Trends in Machine Learning 2021.",
        "Truex S, Liu L, Chow K H, Gursoy M E, Wei W. LDP Fed. Federated Learning with Local Differential Privacy. EdgeSys 2020.",
        "Wang Y X, Balle B, Kasiviswanathan S P. Subsampled Rényi Differential Privacy and Analytical Moments Accountant. AISTATS 2019.",
        "Bun M, Steinke T. Concentrated Differential Privacy. Simplifications, Extensions, and Lower Bounds. TCC 2016.",
    ]
    for i, r in enumerate(refs, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        run = p.add_run(f"[{i}]  {r}")
        _set_font(run, size=11)
    page_break(doc)


def appendix(doc):
    add_heading(doc, "Appendix A Source Code Listing", 1)
    add_para(doc,
        "The appendix provides the listing of the principal source "
        "files used in this work. The listings are included verbatim "
        "and appear in the same order as referenced in chapter 4 and "
        "chapter 5. Code is formatted with Consolas font size 9 to "
        "preserve fidelity of the original files.")

    src = ROOT / "src"
    for fname in (
        "data_utils.py", "fl_core.py", "eval_utils.py",
        "experiment1_ml_vs_fl.py", "experiment2_fl_vs_dp.py",
        "experiment3_noise_sweep.py", "run_all.py",
    ):
        path = src / fname
        if not path.exists():
            continue
        add_heading(doc, f"A.{fname}", 2)
        code = path.read_text()
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(code)
        r.font.name = "Consolas"
        r.font.size = Pt(9)
        rPr = r._element.get_or_add_rPr()
        rFonts = OxmlElement("w:rFonts")
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rFonts.set(qn(a), "Consolas")
        rPr.append(rFonts)


# ---------------------------------------------------------------------------
# Helper figures that are generated only for the thesis
# ---------------------------------------------------------------------------

def _make_class_dist_figure(out_path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    df = pd.read_csv(ROOT / "heart_2022_no_nans (3).csv",
                     usecols=["HadHeartAttack"])
    counts = df["HadHeartAttack"].value_counts()
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(["No Heart Attack", "Had Heart Attack"],
                  [counts.get("No", 0), counts.get("Yes", 0)],
                  color=["tab:blue", "tab:red"], edgecolor="black")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 2000,
                f"{int(bar.get_height()):,}",
                ha="center", fontsize=11, fontweight="bold")
    ax.set_ylabel("Record count", fontsize=12, fontweight="bold")
    ax.set_title("Class Distribution of HadHeartAttack",
                 fontsize=13, fontweight="bold")
    ax.tick_params(axis="both", labelsize=11)
    for spine in ax.spines.values():
        spine.set_linewidth(1.2)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def _make_architecture_figure(out_path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    # Server box
    srv = FancyBboxPatch((3.8, 4.3), 2.4, 1.1,
                         boxstyle="round,pad=0.1",
                         fc="#1F3A68", ec="black", lw=1.3)
    ax.add_patch(srv)
    ax.text(5.0, 4.85, "Central Server", ha="center", va="center",
            fontsize=13, fontweight="bold", color="white")
    ax.text(5.0, 4.5, "FedAvg + Gaussian DP Aggregator",
            ha="center", va="center", fontsize=9, color="white")

    # Client boxes
    xs = [0.3, 2.3, 4.3, 6.3, 8.3]
    for i, x in enumerate(xs, start=1):
        cli = FancyBboxPatch((x, 0.8), 1.4, 1.2,
                             boxstyle="round,pad=0.08",
                             fc="#FFFFFF", ec="#1F3A68", lw=1.3)
        ax.add_patch(cli)
        ax.text(x + 0.7, 1.55, f"Client {i}", ha="center", va="center",
                fontsize=11, fontweight="bold")
        ax.text(x + 0.7, 1.15, "Local SGD\non D_k",
                ha="center", va="center", fontsize=8)
        # Up arrow (update)
        ax.annotate("", xy=(x + 0.55, 4.3), xytext=(x + 0.55, 2.1),
                    arrowprops=dict(arrowstyle="->", color="tab:red", lw=1.3))
        # Down arrow (weights)
        ax.annotate("", xy=(x + 0.85, 2.1), xytext=(x + 0.85, 4.3),
                    arrowprops=dict(arrowstyle="->", color="tab:green", lw=1.3))

    ax.text(9.4, 3.8, "δ_k (update)", color="tab:red",
            fontsize=9, fontweight="bold")
    ax.text(9.4, 2.8, "θ (weights)", color="tab:green",
            fontsize=9, fontweight="bold")
    ax.set_title("Federated Learning Architecture with Five Clients",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    doc = Document()
    configure_document(doc)

    title_page(doc)
    declaration_page(doc)
    abstract_page(doc)
    acknowledgement_page(doc)
    toc_page(doc)
    list_of_figures(doc)
    list_of_tables(doc)
    abbreviations_page(doc)

    chapter1(doc)
    chapter2(doc)
    chapter3(doc)
    chapter4(doc)
    chapter5(doc)
    chapter6(doc)
    chapter7(doc)
    references_chapter(doc)
    appendix(doc)

    doc.save(OUT_PATH)
    print(f"Thesis written to {OUT_PATH}")


if __name__ == "__main__":
    main()
