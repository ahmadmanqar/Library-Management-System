# -*- coding: utf-8 -*-
"""
Generates the English GP1 report following the University of Palestine template.
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

# ── helpers ──────────────────────────────────────────────────────────────────

def add_run(para, text, bold=False, italic=False, size=12, font="Times New Roman", color=None):
    run = para.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = font
    if color:
        run.font.color.rgb = color
    return run

def para(doc, text="", bold=False, italic=False, size=12, align=WD_ALIGN_PARAGRAPH.LEFT,
         space_before=0, space_after=6, font="Times New Roman", color=None, first_indent=None):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if first_indent is not None:
        p.paragraph_format.first_line_indent = Cm(first_indent)
    if text:
        add_run(p, text, bold=bold, italic=italic, size=size, font=font, color=color)
    return p

def bullet(doc, text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0.5 + level * 0.5)
    add_run(p, text, size=12)
    return p

def heading1(doc, num, title):
    """Chapter heading: CHAPTER N : TITLE"""
    p = para(doc, f"CHAPTER {num} : {title}", bold=True, size=16,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_before=12, space_after=12)
    return p

def heading2(doc, num, title):
    p = para(doc, f"{num}  {title}", bold=True, size=13, space_before=10, space_after=6)
    return p

def heading3(doc, num, title):
    p = para(doc, f"{num}  {title}", bold=True, italic=True, size=12, space_before=8, space_after=4)
    return p

def divider(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1'); bottom.set(qn('w:color'), 'auto')
    pBdr.append(bottom); pPr.append(pBdr)

def add_table(doc, headers, rows, caption=None):
    if caption:
        para(doc, caption, bold=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        pp = hdr[i].paragraphs[0]
        pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = pp.add_run(h); run.bold = True; run.font.size = Pt(11); run.font.name = "Times New Roman"
        shd = OxmlElement('w:shd')
        shd.set(qn('w:fill'), 'D0D8E8')
        hdr[i]._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = table.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            pp = cells[i].paragraphs[0]
            pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = pp.add_run(str(v)); r.font.size = Pt(11); r.font.name = "Times New Roman"
    para(doc, "", space_after=6)
    return table

# ── document setup ────────────────────────────────────────────────────────────

doc = Document()
section = doc.sections[0]
section.page_height = Cm(29.7); section.page_width = Cm(21)
section.top_margin = Cm(2.54); section.bottom_margin = Cm(2.54)
section.left_margin = Cm(3.17); section.right_margin = Cm(2.54)

# Default style
ns = doc.styles['Normal']
ns.font.name = "Times New Roman"; ns.font.size = Pt(12)

# ── COVER PAGE ────────────────────────────────────────────────────────────────
for _ in range(2): doc.add_paragraph()

para(doc, "University Of Palestine", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para(doc, "Faculty Of Information Technology", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=50)

para(doc, "Online Library Management System", bold=True, size=22, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
para(doc, "(Graduation Project 1)", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=50)

para(doc, "Prepared by :", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para(doc, "......................................................", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30)

para(doc, "Supervised by :", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para(doc, "......................................................", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=80)

para(doc, "© 2026", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)

doc.add_page_break()

# ── ACKNOWLEDGEMENT ───────────────────────────────────────────────────────────
para(doc, "Acknowledgement", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
para(doc,
     "We would like to express our sincere gratitude to our supervisor for their continuous guidance, "
     "support, and valuable feedback throughout this project. We also thank the faculty members of the "
     "Faculty of Information Technology at the University of Palestine for providing us with the knowledge "
     "and skills needed to undertake this work. Our heartfelt thanks go to our families and friends for "
     "their encouragement and patience.",
     size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
doc.add_page_break()

# ── ABSTRACT ─────────────────────────────────────────────────────────────────
para(doc, "Abstract", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
para(doc,
     "This report presents the definition and planning phase of Graduation Project 1 for the development "
     "of an Online Library Management System. Many libraries still rely on paper-based or manual methods "
     "for managing book borrowing and returning, leading to inefficiency, data inaccuracy, and a poor user "
     "experience. The proposed system aims to provide a web-based platform that enables users (borrowers) "
     "to search for, borrow, and track books electronically, while empowering library administrators to "
     "manage the entire book catalog, user accounts, and borrowing operations through a dedicated dashboard.",
     size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
para(doc,
     "The system covers two main roles: Admin and User. Key features include book catalog management, "
     "user registration and authentication, borrowing and return tracking, automated due-date "
     "notifications, and statistical reporting. This report details the problem statement, project "
     "objectives, scope, literature review, methodology, and system requirements including functional "
     "and non-functional requirements, use-case analysis, and a preliminary system design.",
     size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
para(doc,
     "Keywords: Library Management System, Online Library, Book Borrowing, Web Application, Admin Dashboard.",
     size=12, italic=True, space_after=0)
doc.add_page_break()

# ── TABLE OF CONTENTS (manual) ───────────────────────────────────────────────
para(doc, "Table of Contents", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
toc = [
    ("Acknowledgement", "I"),
    ("Abstract", "II"),
    ("List of tables", "VI"),
    ("List of figures", "VII"),
    ("List of abbreviations", "VIII"),
    ("CHAPTER 1 : INTRODUCTION", "1"),
    ("   1.1  Preface", "2"),
    ("   1.2  Background", "2"),
    ("   1.3  Motivation for the research", "3"),
    ("   1.4  Problem statement", "3"),
    ("   1.5  Research question", "4"),
    ("   1.6  Research objectives", "4"),
    ("   1.7  Significance of the research", "5"),
    ("   1.8  Scope and limitations of the research", "5"),
    ("   1.9  Conclusion", "6"),
    ("CHAPTER 2 : LITERATURE REVIEW", "7"),
    ("   2.1  Introduction", "8"),
    ("   2.2  Technologies used", "8"),
    ("   2.3  Related works", "9"),
    ("   2.4  Conclusion", "10"),
    ("CHAPTER 3 : METHODOLOGY", "11"),
    ("   3.1  Introduction", "12"),
    ("   3.2  Methodology used", "12"),
    ("   3.3  Why Agile Methodology?", "13"),
    ("   3.4  When to use Agile?", "13"),
    ("   3.5  Advantages and limitations of the methodology", "14"),
    ("   3.6  Conclusion", "14"),
    ("CHAPTER 4 : REQUIREMENTS ANALYSIS", "15"),
    ("   4.1  Introduction", "16"),
    ("   4.2  System description", "16"),
    ("   4.3  User description", "17"),
    ("   4.4  What is a requirement?", "17"),
    ("   4.5  Requirements gathering", "17"),
    ("   4.6  Functional requirements", "18"),
    ("   4.7  Non-functional requirements", "20"),
    ("   4.8  Development requirements", "21"),
    ("   4.9  System analysis", "21"),
    ("   4.10 Conclusion", "22"),
    ("CHAPTER 5 : DESIGN AND IMPLEMENTATION", "23"),
    ("CHAPTER 6 : TESTING AND EVALUATION", "24"),
    ("CHAPTER 7 : CONCLUSION AND FUTURE WORK", "25"),
    ("References", "26"),
    ("Appendices", "27"),
]
for label, page in toc:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    tab_stops = p.paragraph_format.tab_stops
    tab_stops.add_tab_stop(Cm(14.5), 2)  # right-align tab
    r = p.add_run(label); r.font.size = Pt(12); r.font.name = "Times New Roman"
    if not label.startswith(" ") and label not in ("Acknowledgement","Abstract","List of tables","List of figures","List of abbreviations","References","Appendices"):
        r.bold = True
    r2 = p.add_run(f"\t{page}"); r2.font.size = Pt(12); r2.font.name = "Times New Roman"
doc.add_page_break()

# ── LIST OF TABLES ────────────────────────────────────────────────────────────
para(doc, "List of tables", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
tables_list = [
    ("Table 2.1", "Comparison of Related Library Management Systems", "9"),
    ("Table 3.1", "Agile Methodology: Advantages and Limitations", "14"),
    ("Table 4.1", "Functional Requirements – User", "18"),
    ("Table 4.2", "Functional Requirements – Admin", "19"),
    ("Table 4.3", "Non-Functional Requirements", "20"),
    ("Table 4.4", "Development Requirements", "21"),
    ("Table 4.5", "Main Use Cases", "22"),
]
for ref, cap, pg in tables_list:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(f"{ref}  {cap}"); r.font.size = Pt(12); r.font.name = "Times New Roman"
    r2 = p.add_run(f"  ............  {pg}"); r2.font.size = Pt(12); r2.font.name = "Times New Roman"
doc.add_page_break()

# ── LIST OF FIGURES ───────────────────────────────────────────────────────────
para(doc, "List of figures", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
figures_list = [
    ("Figure 3.1", "Agile Development Lifecycle", "12"),
    ("Figure 4.1", "System Architecture Diagram", "16"),
    ("Figure 4.2", "Use Case Diagram – User Role", "21"),
    ("Figure 4.3", "Use Case Diagram – Admin Role", "21"),
]
for ref, cap, pg in figures_list:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(f"{ref}  {cap}"); r.font.size = Pt(12); r.font.name = "Times New Roman"
    r2 = p.add_run(f"  ............  {pg}"); r2.font.size = Pt(12); r2.font.name = "Times New Roman"
doc.add_page_break()

# ── LIST OF ABBREVIATIONS ─────────────────────────────────────────────────────
para(doc, "List of abbreviations", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
abbr = [
    ("GP", "Graduation Project"),
    ("HTTP", "Hypertext Transfer Protocol"),
    ("HTTPS", "Hypertext Transfer Protocol Secure"),
    ("ID", "Identifier"),
    ("ILS", "Integrated Library System"),
    ("ISBN", "International Standard Book Number"),
    ("LMS", "Library Management System"),
    ("OLMS", "Online Library Management System"),
    ("ORM", "Object Relational Mapping"),
    ("REST", "Representational State Transfer"),
    ("SDLC", "Software Development Life Cycle"),
    ("SQL", "Structured Query Language"),
    ("UI", "User Interface"),
    ("UX", "User Experience"),
    ("WCAG", "Web Content Accessibility Guidelines"),
]
add_table(doc, ["Abbreviation", "Full Form"], abbr)
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 1 : INTRODUCTION
# ═══════════════════════════════════════════════════════════════════════════════
heading1(doc, 1, "INTRODUCTION")
divider(doc)

heading2(doc, "1.1", "Preface")
para(doc,
     "The rapid advancement of information technology has transformed the way institutions manage their "
     "resources and serve their users. Libraries, as fundamental knowledge hubs in educational institutions, "
     "are no exception to this digital transformation. The shift from traditional, paper-based library "
     "management to digital, web-based systems has become a necessity rather than a luxury, particularly in "
     "academic environments where large volumes of books and users must be managed efficiently.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
para(doc,
     "This report introduces the Online Library Management System (OLMS), a Graduation Project 1 initiative "
     "aimed at designing a comprehensive digital solution for library operations. The system is intended to "
     "serve two primary roles: the Library Administrator (Admin) and the End User (Borrower).",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "1.2", "Background")
para(doc,
     "Libraries have existed for centuries as repositories of knowledge and information. With the emergence "
     "of the Internet and digital technologies, library management has undergone significant changes. "
     "Traditional library systems rely heavily on manual record-keeping, which is both time-consuming and "
     "prone to errors.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
para(doc,
     "Modern Integrated Library Systems (ILS) and Online Library Management Systems (OLMS) have emerged to "
     "automate and streamline core library functions such as cataloging, user registration, circulation "
     "(borrowing and returning), and reporting. These systems not only improve operational efficiency but "
     "also enhance the experience for library users by providing remote access to book catalogs and "
     "personal borrowing records.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
para(doc,
     "Despite the availability of commercial and open-source library systems, many small and medium-sized "
     "academic libraries — particularly in developing regions — still rely on spreadsheets or paper-based "
     "records, creating a significant gap between available technology and actual practice.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "1.3", "Motivation for the research")
para(doc,
     "The primary motivation for developing the Online Library Management System stems from the observed "
     "inefficiencies in current library operations at many educational institutions. During preliminary "
     "research, the following pain points were identified:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "Library staff spend considerable time manually recording and tracking borrow/return transactions.",
    "Users have no way to check book availability without physically visiting the library.",
    "Due-date reminders are nonexistent, leading to high rates of overdue books.",
    "Generating management reports is tedious and often inaccurate.",
    "No unified system exists to manage both administrative and user-facing functions in one place.",
]:
    bullet(doc, b)
para(doc,
     "These challenges provided the motivation to design a system that is simple, accessible, and feature-rich "
     "enough to address the real-world needs of library staff and users alike.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "1.4", "Problem statement")
para(doc,
     "The central problem addressed by this project is the lack of an efficient, centralized digital system "
     "for managing library resources and circulation in small-to-medium academic libraries. Specifically:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "Real-time information about book availability is not accessible to users remotely.",
    "There is no automated mechanism to notify borrowers about upcoming or exceeded due dates.",
    "Administrative tasks such as adding books, managing categories, and generating reports are done manually.",
    "No role-based access control exists to separate admin functions from user-facing functions.",
    "Historical borrowing records are difficult to retrieve and analyze for decision-making.",
]:
    bullet(doc, b)

heading2(doc, "1.5", "Research question")
para(doc,
     "This project is guided by the following research question:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
para(doc,
     "\"How can a web-based Online Library Management System be designed to efficiently automate book "
     "circulation operations, provide role-based access for administrators and users, and improve the "
     "overall library experience for both staff and borrowers?\"",
     italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
para(doc,
     "Sub-questions include:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "What are the functional and non-functional requirements for an effective OLMS?",
    "How can automated notifications for due dates be integrated into the system?",
    "What database structure best supports the relationships between books, users, and borrowings?",
    "How can the system be designed to be scalable and maintainable for future enhancements?",
]:
    bullet(doc, b)

heading2(doc, "1.6", "Research objectives")
para(doc, "The objectives of this project are:", align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "To develop a centralized web-based library management system accessible from any device.",
    "To implement a role-based access control system separating Admin and User functionalities.",
    "To enable users to search for, browse, and borrow books electronically.",
    "To automate the recording of borrow dates, due dates, and actual return dates.",
    "To implement an automated notification system for overdue and upcoming due dates.",
    "To provide admins with tools to manage books, categories, users, and generate reports.",
    "To design a relational database that accurately models library entities and their relationships.",
]:
    bullet(doc, b)

heading2(doc, "1.7", "Significance of the research")
para(doc,
     "This project is significant for the following reasons:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "It directly addresses a real operational gap in academic library management.",
    "It reduces the administrative burden on library staff by automating repetitive tasks.",
    "It improves the user experience by providing 24/7 remote access to book catalogs and personal records.",
    "It reduces book loss and overdue rates through automated due-date reminders.",
    "It provides data-driven insights through statistical reports to support library management decisions.",
    "It serves as a scalable foundation that can be extended to support multiple branches or a mobile app in the future.",
]:
    bullet(doc, b)

heading2(doc, "1.8", "Scope and limitations of the research")
para(doc, "The scope of this project includes:", bold=True, space_after=4)
for b in [
    "A web-based system for managing a single library branch.",
    "User registration, authentication, and role-based access control (Admin / User).",
    "Full book catalog management (add, edit, delete, categorize, search).",
    "Borrowing and return management with date tracking.",
    "Automated due-date notification system.",
    "Basic statistical reports for admins.",
]:
    bullet(doc, b)
para(doc, "The following are outside the scope of this project (Limitations):", bold=True, space_after=4)
for b in [
    "Online fine payment processing.",
    "Support for multiple library branches.",
    "A dedicated native mobile application (iOS/Android).",
    "Integration with external library cataloging systems (e.g., Z39.50 protocol).",
    "Physical book barcode/RFID scanning.",
]:
    bullet(doc, b)

heading2(doc, "1.9", "Conclusion")
para(doc,
     "This chapter introduced the Online Library Management System project, outlining the background "
     "behind the need for such a system, the core problem it addresses, the research questions guiding "
     "its development, and the objectives it aims to achieve. The scope of the project has been clearly "
     "defined, along with the current limitations. The subsequent chapters will provide a literature "
     "review, methodology selection, and a detailed requirements analysis to lay the groundwork for "
     "system design and implementation.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 2 : LITERATURE REVIEW
# ═══════════════════════════════════════════════════════════════════════════════
heading1(doc, 2, "LITERATURE REVIEW")
divider(doc)

heading2(doc, "2.1", "Introduction")
para(doc,
     "This chapter provides an overview of the existing technologies and related systems in the field of "
     "library management. It examines previously developed library systems and open-source solutions, "
     "analyzes their strengths and weaknesses, and identifies the gaps that the proposed Online Library "
     "Management System (OLMS) aims to fill.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "2.2", "Technologies used")
para(doc,
     "Modern library management systems are built using a combination of frontend, backend, and database "
     "technologies. The following technologies are commonly used and will be considered for implementation "
     "in the proposed OLMS:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)

heading3(doc, "2.2.1", "Frontend Technologies")
for b in [
    "HTML5 / CSS3 / JavaScript: The foundational building blocks of any web application interface.",
    "React.js: A widely-used JavaScript library for building dynamic, component-based user interfaces.",
    "Bootstrap / Tailwind CSS: CSS frameworks that accelerate responsive UI development.",
]:
    bullet(doc, b)

heading3(doc, "2.2.2", "Backend Technologies")
for b in [
    "Node.js with Express.js: A popular runtime and framework for building RESTful APIs and server-side logic.",
    "RESTful API Architecture: A standard for defining stateless communication between clients and servers.",
]:
    bullet(doc, b)

heading3(doc, "2.2.3", "Database Technologies")
for b in [
    "PostgreSQL: A powerful, open-source relational database system well-suited for structured library data.",
    "Drizzle ORM / Sequelize: Object-Relational Mapping tools that simplify database interactions in JavaScript.",
]:
    bullet(doc, b)

heading3(doc, "2.2.4", "Supporting Tools")
for b in [
    "Git & GitHub: Version control and collaboration platform.",
    "Visual Studio Code: Integrated development environment.",
    "Postman: API testing and documentation tool.",
    "JWT (JSON Web Tokens): For secure, stateless authentication.",
]:
    bullet(doc, b)

heading2(doc, "2.3", "Related works")
para(doc,
     "Several library management systems — both commercial and open-source — were reviewed to understand "
     "the current state of the art:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading3(doc, "2.3.1", "Koha Integrated Library System")
para(doc,
     "Koha is one of the most widely deployed open-source Integrated Library Systems (ILS) globally. It "
     "supports cataloging, circulation, serials management, and OPAC (Online Public Access Catalog). While "
     "comprehensive, Koha is complex to install and configure, and its interface is considered outdated "
     "compared to modern web standards. It is best suited for large libraries with dedicated IT staff.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading3(doc, "2.3.2", "Evergreen ILS")
para(doc,
     "Evergreen is another popular open-source ILS designed originally for a consortium of public libraries. "
     "It handles multi-branch management and patron services well, but — similar to Koha — it has a steep "
     "learning curve and is not optimized for small, single-branch academic libraries.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading3(doc, "2.3.3", "Spreadsheet-Based Systems")
para(doc,
     "Many small academic libraries rely on Microsoft Excel or Google Sheets for managing their inventory "
     "and circulation records. While accessible and inexpensive, these solutions lack automation, concurrent "
     "multi-user access, security, and the ability to send notifications.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

add_table(doc,
    ["System", "Type", "Key Strengths", "Key Weaknesses"],
    [
        ["Koha ILS", "Open-Source", "Comprehensive, multi-branch support", "Complex, outdated UI"],
        ["Evergreen ILS", "Open-Source", "Multi-branch, large-scale", "Steep learning curve"],
        ["Excel/Sheets", "Manual", "Simple, low cost", "No automation, no notifications"],
        ["Proposed OLMS", "Custom Web App", "Modern UI, role-based, notifications, reports", "Single branch (GP1 scope)"],
    ],
    caption="Table 2.1 – Comparison of Related Library Management Systems"
)

heading2(doc, "2.4", "Conclusion")
para(doc,
     "The literature review revealed that while comprehensive open-source library systems exist, they are "
     "overly complex for small academic libraries and lack modern user-friendly interfaces. Meanwhile, "
     "simpler solutions such as spreadsheets fail to address automation and accessibility needs. The "
     "proposed OLMS fills this gap by offering a purpose-built, modern web application with role-based "
     "access, automated notifications, and an intuitive interface for both admins and users.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 3 : METHODOLOGY
# ═══════════════════════════════════════════════════════════════════════════════
heading1(doc, 3, "METHODOLOGY")
divider(doc)

heading2(doc, "3.1", "Introduction")
para(doc,
     "Selecting the appropriate software development methodology is critical to the success of any "
     "software project. The methodology defines the structure, workflow, and practices followed "
     "throughout the software development life cycle (SDLC). This chapter describes the methodology "
     "selected for developing the Online Library Management System and justifies this choice.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "3.2", "Methodology used")
para(doc,
     "The Agile Software Development Methodology was selected for this project. Agile is an iterative "
     "and incremental approach to software development that emphasizes flexibility, collaboration, and "
     "continuous delivery of working software. Specifically, the Scrum framework — a widely-used "
     "implementation of Agile — will be adopted, organizing work into short, time-boxed iterations "
     "called Sprints (typically 1–2 weeks each).",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
para(doc,
     "Under this approach, the project is divided into the following main phases:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "Sprint 0 – Project Initiation: Define scope, set up environment, finalize requirements.",
    "Sprint 1 – Authentication Module: User registration, login, and role management.",
    "Sprint 2 – Book Catalog Module: Add, edit, delete, search, and categorize books.",
    "Sprint 3 – Borrowing & Return Module: Borrow, return, and renew transactions with date tracking.",
    "Sprint 4 – Notification Module: Automated due-date alerts for users.",
    "Sprint 5 – Reporting & Admin Dashboard: Statistical reports and admin control panel.",
    "Sprint 6 – Testing, Evaluation & Final Documentation.",
]:
    bullet(doc, b)

heading2(doc, "3.3", "Why Agile Methodology?")
para(doc,
     "Agile was chosen for the following reasons:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "Flexibility: Requirements for library systems can evolve during development; Agile accommodates changes efficiently.",
    "Early Delivery: Working modules (e.g., login, book catalog) are delivered early and can be demonstrated to the supervisor.",
    "Risk Reduction: Issues are identified and resolved at the end of each sprint rather than at the final stage.",
    "Continuous Feedback: Regular sprint reviews allow the supervisor to provide ongoing guidance.",
]:
    bullet(doc, b)

heading2(doc, "3.4", "When to use Agile?")
para(doc,
     "Agile is most suitable when:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "Project requirements are not fully defined at the outset and may change over time.",
    "The project team is small and can communicate frequently.",
    "The end product needs to be demonstrated iteratively to stakeholders.",
    "The development timeline is short and overlaps between analysis, design, and implementation phases.",
]:
    bullet(doc, b)
para(doc,
     "All of these conditions apply to the Online Library Management System project, making Agile the ideal choice.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "3.5", "Advantages and limitations of the methodology")
add_table(doc,
    ["Advantages", "Limitations"],
    [
        ["Accommodates changing requirements easily", "Requires active stakeholder involvement throughout"],
        ["Delivers working software after each sprint", "Difficult to predict exact project completion date"],
        ["Reduces risk through continuous testing", "May lack comprehensive documentation at each stage"],
        ["Promotes team collaboration and communication", "Scope creep if sprints are not well controlled"],
    ],
    caption="Table 3.1 – Agile Methodology: Advantages and Limitations"
)

heading2(doc, "3.6", "Conclusion")
para(doc,
     "The Agile (Scrum) methodology was selected as the most appropriate framework for the Online Library "
     "Management System project due to its flexibility, iterative delivery, and alignment with the project's "
     "scope and timeline constraints. The methodology will guide all phases of development from "
     "requirements gathering through testing and deployment.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 4 : REQUIREMENTS ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
heading1(doc, 4, "REQUIREMENTS ANALYSIS")
divider(doc)

heading2(doc, "4.1", "Introduction")
para(doc,
     "This chapter presents a comprehensive requirements analysis for the Online Library Management System. "
     "It covers a description of the system and its users, the process used to gather requirements, "
     "the functional and non-functional requirements, and an initial system analysis through use-case "
     "identification.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "4.2", "System description")
para(doc,
     "The Online Library Management System (OLMS) is a web-based application designed to digitize and "
     "automate the core operations of a single-branch academic library. The system provides two distinct "
     "interfaces:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "User Interface: Allows registered borrowers to search the book catalog, borrow available books, track due dates, renew borrowings, and receive automated notifications.",
    "Admin Dashboard: Allows library staff to manage the entire book catalog and categories, manage user accounts, process borrow and return transactions, and generate statistical reports.",
]:
    bullet(doc, b)
para(doc,
     "The system uses a role-based access control mechanism to ensure that each actor can only access "
     "the features relevant to their role. All data is stored in a centralized relational database, "
     "ensuring consistency and integrity across all operations.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "4.3", "User description")
para(doc,
     "The system serves two primary user types:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
heading3(doc, "4.3.1", "End User (Borrower)")
for b in [
    "Profile: Students, researchers, or general readers affiliated with the institution.",
    "Technical level: Basic computer and internet literacy.",
    "Needs: Browse and search for books, borrow/return books, track personal borrowing history, receive reminders.",
]:
    bullet(doc, b)
heading3(doc, "4.3.2", "Administrator (Admin)")
for b in [
    "Profile: Library staff or managers responsible for day-to-day library operations.",
    "Technical level: Moderate; comfortable with web applications.",
    "Needs: Manage all books and categories, manage user accounts, process borrow/return transactions, view reports.",
]:
    bullet(doc, b)

heading2(doc, "4.4", "What is a requirement?")
para(doc,
     "A requirement is a documented description of the functionality, performance, and constraints that "
     "a software system must satisfy. Requirements are broadly classified into:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "Functional Requirements (FR): Describe what the system should DO — specific behaviors and features.",
    "Non-Functional Requirements (NFR): Describe HOW the system should perform — quality attributes such as security, performance, and usability.",
    "Development Requirements: Describe the tools, technologies, and environment needed to build the system.",
]:
    bullet(doc, b)

heading2(doc, "4.5", "Requirements gathering")
para(doc,
     "The following techniques were used to gather and validate requirements for the OLMS:",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
for b in [
    "Literature Review: Studying existing library management systems to identify common features and gaps.",
    "Observation: Analyzing current library operations (manual workflows, paper records) to understand pain points.",
    "Brainstorming: Collaborating with team members and supervisor to define system features.",
    "Use-Case Modeling: Describing user-system interactions to validate completeness of requirements.",
]:
    bullet(doc, b)

heading2(doc, "4.6", "Functional requirements")
para(doc, "The functional requirements are organized by user role:", space_after=6)
add_table(doc,
    ["ID", "Requirement", "Priority"],
    [
        ["FR-U-01", "A user can register a new account with name, email, and password.", "High"],
        ["FR-U-02", "A user can log in using their email and password.", "High"],
        ["FR-U-03", "A user can search for books by title, author, or category.", "High"],
        ["FR-U-04", "A user can view the availability status of each book.", "High"],
        ["FR-U-05", "A user can borrow an available book and receive a due date.", "High"],
        ["FR-U-06", "A user can view their list of currently borrowed books and due dates.", "High"],
        ["FR-U-07", "A user can renew a borrowing if the book is not reserved by another user.", "Medium"],
        ["FR-U-08", "A user receives an automated notification before the due date.", "High"],
        ["FR-U-09", "A user receives an overdue notification if the book is not returned on time.", "High"],
        ["FR-U-10", "A user can view their full borrowing history.", "Medium"],
    ],
    caption="Table 4.1 – Functional Requirements – User"
)
add_table(doc,
    ["ID", "Requirement", "Priority"],
    [
        ["FR-A-01", "An admin can log in to a dedicated admin dashboard.", "High"],
        ["FR-A-02", "An admin can add, edit, and delete book records.", "High"],
        ["FR-A-03", "An admin can manage book categories (add, edit, delete).", "High"],
        ["FR-A-04", "An admin can view and manage all user accounts (activate/deactivate).", "High"],
        ["FR-A-05", "An admin can view and approve or reject borrow requests.", "Medium"],
        ["FR-A-06", "An admin can record a book return and update its status to 'Available'.", "High"],
        ["FR-A-07", "An admin can view a report of the most borrowed books.", "Medium"],
        ["FR-A-08", "An admin can view a report of users with overdue books.", "High"],
        ["FR-A-09", "An admin can view the total count of books by status (available/borrowed).", "Medium"],
        ["FR-A-10", "An admin can manually send a notification to any user.", "Low"],
    ],
    caption="Table 4.2 – Functional Requirements – Admin"
)

heading2(doc, "4.7", "Non-functional requirements")
add_table(doc,
    ["ID", "Category", "Requirement", "Metric"],
    [
        ["NFR-01", "Security", "Passwords stored using bcrypt hashing.", "100% of passwords hashed"],
        ["NFR-02", "Security", "Role-based access control separates admin and user routes.", "No cross-role access"],
        ["NFR-03", "Usability", "Interface is intuitive and requires no special training.", "SUS score ≥ 70"],
        ["NFR-04", "Usability", "System is fully responsive on mobile and desktop browsers.", "Works on all major browsers"],
        ["NFR-05", "Performance", "Book search results load within 2 seconds.", "≤ 2 seconds response"],
        ["NFR-06", "Reliability", "Borrow/return records are persisted accurately without data conflicts.", "0 data integrity errors"],
        ["NFR-07", "Availability", "System available 99% of the time during working hours.", "99% uptime"],
        ["NFR-08", "Scalability", "System can be extended to support multiple branches in a future version.", "Modular architecture"],
        ["NFR-09", "Maintainability", "Code follows standard conventions and is well-documented.", "Clean, commented code"],
    ],
    caption="Table 4.3 – Non-Functional Requirements"
)

heading2(doc, "4.8", "Development requirements")
add_table(doc,
    ["Component", "Tool / Technology"],
    [
        ["Frontend", "React.js, HTML5, CSS3, JavaScript"],
        ["Backend", "Node.js, Express.js"],
        ["Database", "PostgreSQL"],
        ["ORM", "Drizzle ORM"],
        ["Authentication", "JWT (JSON Web Tokens)"],
        ["Version Control", "Git & GitHub"],
        ["IDE", "Visual Studio Code"],
        ["API Testing", "Postman"],
        ["Project Management", "Trello / Notion"],
    ],
    caption="Table 4.4 – Development Requirements"
)

heading2(doc, "4.9", "System analysis")

heading3(doc, "4.9.1", "Use-case diagrams")
para(doc,
     "Two use-case diagrams are defined for the system: one for the User role and one for the Admin role. "
     "[Note: Diagrams to be included in the full design document — GP2.]",
     italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

para(doc, "Main use cases:", bold=True, space_after=4)
add_table(doc,
    ["ID", "Use Case", "Actor", "Description"],
    [
        ["UC-01", "Register", "User", "Create a new user account"],
        ["UC-02", "Login", "User / Admin", "Authenticate and access the system"],
        ["UC-03", "Search Book", "User", "Search catalog by title, author, or category"],
        ["UC-04", "Borrow Book", "User", "Borrow an available book; system records due date"],
        ["UC-05", "Return Book", "User / Admin", "Record the return; status updated to Available"],
        ["UC-06", "Renew Borrowing", "User", "Extend due date if book is not reserved"],
        ["UC-07", "Manage Books", "Admin", "Add, edit, or delete book records"],
        ["UC-08", "Manage Users", "Admin", "View, activate, or deactivate user accounts"],
        ["UC-09", "View Reports", "Admin", "View borrowing statistics and overdue lists"],
        ["UC-10", "Send Notification", "System / Admin", "Automated or manual due-date alert"],
    ],
    caption="Table 4.5 – Main Use Cases"
)

heading3(doc, "4.9.2", "Use-case scenarios")
para(doc, "Scenario: UC-04 – Borrow Book", bold=True, space_after=4)
for row in [
    ("Use Case ID", "UC-04"),
    ("Use Case Name", "Borrow Book"),
    ("Actor", "User (Borrower)"),
    ("Pre-condition", "User is logged in; the book is available (status = Available)"),
    ("Main Flow",
     "1. User searches for a book.\n2. User selects a book and clicks 'Borrow'.\n"
     "3. System checks availability.\n4. System records borrow date and calculates due date (e.g., +14 days).\n"
     "5. System updates book status to 'Borrowed'.\n6. System sends confirmation to user."),
    ("Alternative Flow", "If book is already borrowed, system displays 'Not Available' and suggests similar titles."),
    ("Post-condition", "Borrowing record created; book status updated; user borrowing list updated."),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    r1 = p.add_run(f"{row[0]}:  "); r1.bold = True; r1.font.size = Pt(11); r1.font.name = "Times New Roman"
    r2 = p.add_run(row[1]); r2.font.size = Pt(11); r2.font.name = "Times New Roman"

heading3(doc, "4.9.3", "Sequence diagrams")
para(doc,
     "Sequence diagrams illustrating the message flow for key operations (Login, Borrow Book, Return Book, "
     "Send Notification) will be developed during the implementation phase in Graduation Project 2.",
     italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading3(doc, "4.9.4", "Activity diagrams")
para(doc,
     "Activity diagrams for the main workflows (user registration, book borrowing, book return, and admin "
     "report generation) will be developed during the implementation phase in Graduation Project 2.",
     italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "4.10", "Conclusion")
para(doc,
     "This chapter provided a thorough requirements analysis for the Online Library Management System. "
     "The system's two main actors — the User and the Admin — were described, and their needs were "
     "translated into a comprehensive set of functional and non-functional requirements. Use-case "
     "identification confirmed the completeness and consistency of the requirements. The next chapter "
     "will present the preliminary system design, including the database entity-relationship diagram "
     "and the proposed system architecture.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 5 : DESIGN AND IMPLEMENTATION (placeholder for GP2)
# ═══════════════════════════════════════════════════════════════════════════════
heading1(doc, 5, "DESIGN AND IMPLEMENTATION")
divider(doc)

para(doc,
     "Note: This chapter will be fully developed in Graduation Project 2. A preliminary design overview "
     "is provided below.", italic=True, color=RGBColor(0x60,0x60,0x60), space_after=12)

heading2(doc, "5.1", "Introduction")
para(doc,
     "This chapter will cover the detailed system design including the proposed architecture, database "
     "schema, class diagrams, and initial graphical user interface prototypes.", space_after=8)

heading2(doc, "5.2", "Design strategies")
para(doc,
     "The system will follow a three-tier architecture pattern separating the Presentation Layer "
     "(frontend), Application/Business Logic Layer (backend API), and Data Layer (relational database). "
     "A RESTful API will serve as the communication layer between frontend and backend.", space_after=8)

heading2(doc, "5.3", "System architecture")
para(doc,
     "Client (Browser) ↔ REST API (Node.js/Express) ↔ PostgreSQL Database. Authentication will be "
     "handled via JWT tokens, and all sensitive data will be transmitted over HTTPS.", space_after=8)

heading2(doc, "5.4", "Development environment")
para(doc, "See Table 4.4 – Development Requirements in Chapter 4.", italic=True, space_after=8)

heading2(doc, "5.5", "Class diagram")
para(doc, "To be completed in Graduation Project 2.", italic=True, space_after=8)

heading2(doc, "5.6", "Entity relationship diagram")
para(doc,
     "Preliminary entities: User, Book, Category, Borrow, Notification. Key relationships: "
     "User (1) → (N) Borrow, Book (1) → (N) Borrow, Category (1) → (N) Book.", space_after=8)

heading2(doc, "5.7", "Database schema")
para(doc, "Full schema DDL to be completed in Graduation Project 2.", italic=True, space_after=8)

heading2(doc, "5.8", "Graphical user interfaces")
para(doc, "UI wireframes and mockups to be completed in Graduation Project 2.", italic=True, space_after=8)

heading2(doc, "5.9", "Conclusion")
para(doc,
     "This chapter provided a preliminary overview of the system design. Full design and implementation "
     "details will be presented in Graduation Project 2.", space_after=8)
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 6 : TESTING AND EVALUATION (placeholder)
# ═══════════════════════════════════════════════════════════════════════════════
heading1(doc, 6, "TESTING AND EVALUATION")
divider(doc)
para(doc,
     "Note: This chapter will be fully completed in Graduation Project 2 after implementation.",
     italic=True, color=RGBColor(0x60,0x60,0x60), space_after=12)
for section_num, title in [
    ("6.1","Introduction"), ("6.2","Purpose of software testing"), ("6.3","Stages of tests"),
    ("6.4","Why software testing?"), ("6.5","Checklist for OLMS testing"),
    ("6.6","Test cases"), ("6.7","Evaluation"), ("6.8","Conclusion"),
]:
    heading2(doc, section_num, title)
    para(doc, "To be completed in Graduation Project 2.", italic=True, space_after=6)
doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER 7 : CONCLUSION AND FUTURE WORK
# ═══════════════════════════════════════════════════════════════════════════════
heading1(doc, 7, "CONCLUSION AND FUTURE WORK")
divider(doc)

heading2(doc, "7.1", "Introduction")
para(doc,
     "This chapter summarizes the work completed during Graduation Project 1 and outlines the planned "
     "future work to be carried out in Graduation Project 2.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "7.2", "Conclusion")
para(doc,
     "This report presented the definition and planning phase for the Online Library Management System "
     "(OLMS). The project addresses a clear and practical problem: the inefficiency of manual library "
     "management in small academic institutions. Through a comprehensive analysis covering problem "
     "identification, literature review, methodology selection, and detailed requirements analysis, "
     "a solid foundation has been established for the system's development.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)
para(doc,
     "The Agile (Scrum) methodology was selected for its flexibility and suitability for the project's "
     "size and scope. Functional and non-functional requirements were defined in detail, and a preliminary "
     "use-case analysis confirmed the completeness of the requirements. The proposed system clearly "
     "defines two roles (Admin and User) and covers all core library operations including book management, "
     "borrowing, return tracking, automated notifications, and reporting.",
     align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=8)

heading2(doc, "7.3", "Future work")
para(doc, "The following enhancements are planned for Graduation Project 2 and beyond:", space_after=6)
for b in [
    "Full implementation of the system including all functional modules.",
    "Development of the complete database schema and RESTful API.",
    "Design and development of all UI screens (user interface and admin dashboard).",
    "Integration of the automated notification system (email/in-app).",
    "Comprehensive testing including functional, usability, security, and database testing.",
    "Future extensions: Support for multiple library branches, mobile application, online fine payment.",
]:
    bullet(doc, b)
doc.add_page_break()

# ── REFERENCES ────────────────────────────────────────────────────────────────
para(doc, "References", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
refs = [
    "Sommerville, I. (2015). Software Engineering (10th ed.). Pearson Education Limited.",
    "Pressman, R. S., & Maxim, B. R. (2014). Software Engineering: A Practitioner's Approach (8th ed.). McGraw-Hill Education.",
    "Elmasri, R., & Navathe, S. B. (2016). Fundamentals of Database Systems (7th ed.). Pearson.",
    "Koha Community. (2024). Koha Library Software Documentation. Retrieved from https://koha-community.org",
    "Schwaber, K., & Sutherland, J. (2020). The Scrum Guide. Scrum.org. Retrieved from https://scrumguides.org",
    "MDN Web Docs. (2024). Web Technologies Documentation. Mozilla. Retrieved from https://developer.mozilla.org",
    "Node.js Foundation. (2024). Node.js Documentation. Retrieved from https://nodejs.org/en/docs",
    "PostgreSQL Global Development Group. (2024). PostgreSQL Documentation. Retrieved from https://www.postgresql.org/docs",
]
for i, r in enumerate(refs, 1):
    p = para(doc, f"[{i}]  {r}", size=12, space_after=6)
doc.add_page_break()

# ── APPENDICES ────────────────────────────────────────────────────────────────
para(doc, "Appendices", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
para(doc, "Appendix A – Preliminary Database Entity-Relationship Diagram", bold=True, space_after=4)
para(doc,
     "The following entities and their relationships form the basis of the OLMS database design:",
     space_after=6)
for b in [
    "User (UserID, FullName, Email, PasswordHash, Role, Status, CreatedAt)",
    "Book (BookID, Title, Author, CategoryID [FK], ISBN, TotalCopies, AvailableCopies, Status)",
    "Category (CategoryID, CategoryName)",
    "Borrow (BorrowID, UserID [FK], BookID [FK], BorrowDate, DueDate, ReturnDate, Status)",
    "Notification (NotificationID, UserID [FK], Message, Type, SentAt, IsRead)",
]:
    bullet(doc, b)

para(doc, "", space_after=10)
para(doc, "Appendix B – Glossary of Terms", bold=True, space_after=4)
glossary = [
    ("Admin", "A library staff member with full system management privileges."),
    ("Borrower", "A registered user who can borrow books from the library."),
    ("Due Date", "The deadline by which a borrowed book must be returned."),
    ("Overdue", "A book that has not been returned by its due date."),
    ("OLMS", "Online Library Management System — the system developed in this project."),
    ("ILS", "Integrated Library System — a comprehensive platform for all library operations."),
    ("Sprint", "A time-boxed iteration in Agile/Scrum development, typically 1–2 weeks."),
]
for term, defn in glossary:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(f"{term}: "); r1.bold = True; r1.font.size = Pt(12); r1.font.name = "Times New Roman"
    r2 = p.add_run(defn); r2.font.size = Pt(12); r2.font.name = "Times New Roman"

doc.save("Graduation_Project1_OLMS_EN_UoP.docx")
print("done")
