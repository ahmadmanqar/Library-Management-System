# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT_EN = "Calibri"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
GOLD = RGBColor(0xB8, 0x86, 0x0B)
GRAY = RGBColor(0x44, 0x44, 0x44)

def add_par(doc, text="", size=12, bold=False, color=None, align=WD_ALIGN_PARAGRAPH.LEFT,
            space_after=8, space_before=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if text:
        run = p.add_run(text)
        run.bold = bold
        run.font.size = Pt(size)
        run.font.name = FONT_EN
        if color:
            run.font.color.rgb = color
    return p

def add_heading(doc, text, level=1):
    sizes = {1: 20, 2: 16, 3: 13}
    colors = {1: NAVY, 2: NAVY, 3: GOLD}
    p = add_par(doc, text, size=sizes.get(level, 13), bold=True, color=colors.get(level, NAVY),
                space_after=10, space_before=18 if level == 1 else 10)
    if level == 1:
        pPr = p._p.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '10')
        bottom.set(qn('w:space'), '4')
        bottom.set(qn('w:color'), '1F3A5F')
        pBdr.append(bottom)
        pPr.append(pBdr)
    return p

def add_bullet(doc, text):
    add_par(doc, "•  " + text, size=12, space_after=4)

def add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(11)
        run.font.name = FONT_EN
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), '1F3A5F')
        hdr_cells[i]._tc.get_or_add_tcPr().append(shading)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(val))
            run.font.size = Pt(10.5)
            run.font.name = FONT_EN
    return table

def new_doc():
    doc = Document()
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    normal = doc.styles['Normal']
    normal.font.name = FONT_EN
    normal.font.size = Pt(12)
    return doc

doc = new_doc()

# ---------------- Cover Page ----------------
for _ in range(2):
    doc.add_paragraph()
add_par(doc, "Graduation Project 1", size=16, bold=True, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30)

add_par(doc, "Online Library Management System", size=28, bold=True, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)

add_par(doc, "Project Definition and Planning Report", size=15, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=60)

info_table = doc.add_table(rows=4, cols=2)
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
labels = ["Student Name", "Major", "Supervisor", "Date"]
values = ["......................................", "Computer Science / Engineering", "......................................", "2026"]
for i in range(4):
    c0, c1 = info_table.rows[i].cells
    c0.text = ""
    p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r0 = p0.add_run(labels[i] + ":  "); r0.bold = True; r0.font.size = Pt(12); r0.font.name = FONT_EN
    c1.text = ""
    p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r1 = p1.add_run(values[i]); r1.font.size = Pt(12); r1.font.name = FONT_EN
    for cell in (c0, c1):
        cell.paragraphs[0].paragraph_format.space_after = Pt(10)

doc.add_page_break()

# ---------------- Table of Contents ----------------
add_heading(doc, "Table of Contents", level=1)
toc_items = [
    "Chapter 1: Introduction",
    "Chapter 2: Problem Statement and Project Significance",
    "Chapter 3: Objectives and Scope",
    "Chapter 4: Related Systems and Literature Review",
    "Chapter 5: System Requirements",
    "Chapter 6: System Analysis (Use Cases)",
    "Chapter 7: Preliminary System Design (Database and Architecture)",
    "Chapter 8: Tools and Technologies",
    "Chapter 9: Work Plan and Timeline",
    "Chapter 10: Expected Risks and Mitigation Plan",
    "References",
]
for item in toc_items:
    add_par(doc, item, size=12.5)

doc.add_page_break()

# ---------------- Chapter 1 ----------------
add_heading(doc, "Chapter 1: Introduction", level=1)
add_par(doc, "1.1 Overview", size=14, bold=True, color=NAVY)
add_par(doc,
    "In recent years, the world has witnessed a major shift toward digital automation across many sectors, one of "
    "the most notable being libraries. Many educational institutions still rely on paper-based or manual methods "
    "to manage books, borrowing, and returns. This project aims to design and develop an Online Library System "
    "that allows users to browse, search for, and borrow books electronically, while enabling library administrators "
    "to track book circulation, users, due dates, returns, and inventory centrally and accurately."
)
add_par(doc,
    "The proposed system consists of two main interfaces: a user (borrower) interface that allows browsing and "
    "borrowing books and tracking borrowing history, and an admin interface that allows managing books and users, "
    "monitoring borrow/return requests, and issuing alerts as due dates approach or are exceeded."
)

add_par(doc, "1.2 Problem Statement", size=14, bold=True, color=NAVY)
add_par(doc,
    "Many small and medium-sized libraries (school, university, and public) still rely on paper records or basic "
    "spreadsheets to manage borrowing and returns, leading to several problems:"
)
for b in [
    "Difficulty knowing which books are available or borrowed in real time.",
    "No automated reminders for due dates, increasing late returns and lost books.",
    "Slow search process for a specific book within a paper archive or unstructured files.",
    "Difficulty producing accurate reports on borrowing activity and most active users.",
    "No unified system that lets users track their own borrowings remotely.",
]:
    add_bullet(doc, b)

add_par(doc, "1.3 Project Significance", size=14, bold=True, color=NAVY)
add_par(doc,
    "This project provides an integrated technical solution that helps libraries transition from manual work to "
    "an organized digital system, saving time and effort, reducing human error, improving the end-user experience, "
    "and giving library management precise control and monitoring tools to support decision-making."
)

doc.add_page_break()

# ---------------- Chapter 2 ----------------
add_heading(doc, "Chapter 2: Problem Statement and Project Significance", level=1)
add_par(doc, "2.1 Detailed Problem Definition", size=14, bold=True, color=NAVY)
add_par(doc,
    "In the absence of specialized digital systems, book borrowing is often managed through notebooks or simple "
    "spreadsheets that do not support fast search or notifications, do not allow multiple users to access data "
    "securely at the same time, and provide no interface for end users to track or renew their borrowings without "
    "physically visiting the library."
)
add_par(doc, "2.2 System Stakeholders", size=14, bold=True, color=NAVY)
for b in [
    "User (Borrower): a student or reader who wants to browse and borrow books and track due dates.",
    "Admin (Library Manager): responsible for managing books, categories, users, and borrow/return requests.",
]:
    add_bullet(doc, b)

doc.add_page_break()

# ---------------- Chapter 3 ----------------
add_heading(doc, "Chapter 3: Objectives and Scope", level=1)
add_par(doc, "3.1 General Objective", size=14, bold=True, color=NAVY)
add_par(doc, "To design and develop an integrated electronic library management system that enables efficient and secure electronic borrowing and returning of books.")

add_par(doc, "3.2 Specific Objectives", size=14, bold=True, color=NAVY)
for b in [
    "Provide a centralized database of all books, classified by category, author, and status (available/borrowed).",
    "Enable users to search, browse, and borrow books electronically.",
    "Automatically record the borrow date, due date, and actual return date.",
    "Send notifications to users as the due date approaches or is exceeded.",
    "Enable admins to manage books (add, edit, delete) and manage user accounts.",
    "Provide statistical reports (most borrowed books, most active users, overdue books).",
    "Provide a permission system separating the admin interface from the user interface.",
]:
    add_bullet(doc, b)

add_par(doc, "3.3 Project Scope", size=14, bold=True, color=NAVY)
add_par(doc,
    "This project focuses on developing a web system for managing a single library (one branch). The scope includes: "
    "book management, user management, borrow/return operations, notifications, and basic reports. At this stage, "
    "the scope does NOT include: online payment for fines, support for multiple library branches, or a mobile app "
    "(these can be considered future extensions)."
)

add_par(doc, "3.4 Project Constraints", size=14, bold=True, color=NAVY)
for b in [
    "The time allocated for Graduation Project 1 and 2.",
    "Reliance on open-source technologies to reduce cost.",
    "Internet connectivity required to use the system (web-based system).",
]:
    add_bullet(doc, b)

doc.add_page_break()

# ---------------- Chapter 4 ----------------
add_heading(doc, "Chapter 4: Related Systems and Literature Review", level=1)
add_par(doc,
    "Several related systems and solutions used globally and locally for library management were reviewed, in "
    "order to identify best practices and gaps that the proposed system will address."
)
add_table(doc,
    ["System", "Strengths", "Weaknesses"],
    [
        ["Koha (Open Source ILS)", "Comprehensive, supports multiple branches", "Relatively complex with a dated interface"],
        ["Local university library systems", "Tailored to the university environment", "Often lack automated alerts or have a weak user interface"],
        ["Excel sheets / paper records", "Simple and inexpensive", "Error-prone, no search or notification support"],
    ]
)
add_par(doc, "", space_after=4)
add_par(doc,
    "Based on this comparison, the proposed system aims to combine ease of use, automated due-date reminders, and "
    "a modern, simple interface for both users and admins, without the added complexity found in large-scale systems."
)

doc.add_page_break()

# ---------------- Chapter 5 ----------------
add_heading(doc, "Chapter 5: System Requirements", level=1)
add_par(doc, "5.1 Functional Requirements", size=14, bold=True, color=NAVY)

add_par(doc, "A. User (Borrower) Requirements", size=12.5, bold=True, color=GOLD)
for b in [
    "Create an account and log in to the system.",
    "Browse the list of available books and search by title, author, or category.",
    "Borrow an available book electronically, recorded in the system.",
    "View the list of currently borrowed books and their due dates.",
    "Renew a borrowing period (if the book is not reserved by another user).",
    "Receive notifications as the due date approaches or is exceeded.",
    "View a historical record of all previous borrowing transactions.",
]:
    add_bullet(doc, b)

add_par(doc, "B. Admin (Library Manager) Requirements", size=12.5, bold=True, color=GOLD)
for b in [
    "Log in to a dashboard separate from the user interface.",
    "Add a new book and edit or delete its data.",
    "Manage book categories.",
    "Manage user accounts (activate/deactivate, view data).",
    "Monitor and approve or reject borrow requests when necessary.",
    "Record a book return and update its status to available.",
    "View reports: most requested books, users with overdue returns, total books by status.",
    "Send manual or automated notifications to overdue users.",
]:
    add_bullet(doc, b)

add_par(doc, "5.2 Non-Functional Requirements", size=14, bold=True, color=NAVY)
add_table(doc,
    ["Requirement", "Description"],
    [
        ["Security", "Password encryption and separation of admin/user permissions"],
        ["Usability", "Simple, clear interface suitable for all age groups"],
        ["Performance", "Fast response when searching and displaying book lists"],
        ["Reliability", "Accurate recording of borrow/return dates without data conflicts"],
        ["Scalability", "Ability to add future features such as multiple branches or a mobile app"],
        ["Compatibility", "The system works across different browsers and devices (responsive design)"],
    ]
)

doc.add_page_break()

# ---------------- Chapter 6 ----------------
add_heading(doc, "Chapter 6: System Analysis (Use Cases)", level=1)
add_par(doc, "6.1 Actors", size=14, bold=True, color=NAVY)
for b in [
    "User / Borrower",
    "Admin / Library Manager",
    "System (for automated notifications)",
]:
    add_bullet(doc, b)

add_par(doc, "6.2 Main Use Cases Table", size=14, bold=True, color=NAVY)
add_table(doc,
    ["ID", "Use Case", "Actor", "Brief Description"],
    [
        ["UC-1", "Login", "User/Admin", "Validate credentials and access the system"],
        ["UC-2", "Search for a Book", "User", "Search by title/author/category"],
        ["UC-3", "Borrow a Book", "User", "Request to borrow an available book and record the due date"],
        ["UC-4", "Return a Book", "User/Admin", "Record the return and update the book status"],
        ["UC-5", "Renew Borrowing", "User", "Extend the borrowing period for a non-reserved book"],
        ["UC-6", "Manage Books", "Admin", "Add/edit/delete book records"],
        ["UC-7", "Manage Users", "Admin", "View/activate/deactivate user accounts"],
        ["UC-8", "View Reports", "Admin", "Review borrowing and overdue statistics"],
        ["UC-9", "Send Due-Date Notification", "System", "Automatic alert as the due date approaches or is exceeded"],
    ]
)
add_par(doc,
    "Note: During the detailed design phase (Graduation Project 2), a Use Case Diagram and Sequence Diagrams "
    "for each main use case will be produced.", size=11, color=GRAY)

doc.add_page_break()

# ---------------- Chapter 7 ----------------
add_heading(doc, "Chapter 7: Preliminary System Design", level=1)
add_par(doc, "7.1 Main Database Entities (Preliminary ERD)", size=14, bold=True, color=NAVY)
add_table(doc,
    ["Entity", "Key Attributes"],
    [
        ["User", "ID, Name, Email, Password, Role (User/Admin), Status"],
        ["Book", "ID, Title, Author, Category, ISBN, Number of Copies, Status"],
        ["Category", "ID, Category Name"],
        ["Borrow", "ID, User ID, Book ID, Borrow Date, Due Date, Actual Return Date, Status"],
        ["Notification", "ID, User ID, Message, Type, Date, Read Status"],
    ]
)
add_par(doc, "", space_after=4)
add_par(doc,
    "Key relationships: a single user has many borrow records (One-to-Many); a single book can have many borrow "
    "records over time (One-to-Many); each book belongs to a single category (Many-to-One)."
)

add_par(doc, "7.2 Proposed System Architecture", size=14, bold=True, color=NAVY)
add_par(doc, "A Client-Server architecture with three layers is proposed:")
for b in [
    "Presentation Layer: a web interface for users and a dashboard interface for admins.",
    "Application/Business Logic Layer: a server that manages borrowing, returns, notifications, and permissions.",
    "Data Layer: a relational database storing books, users, and borrowing records.",
]:
    add_bullet(doc, b)

doc.add_page_break()

# ---------------- Chapter 8 ----------------
add_heading(doc, "Chapter 8: Tools and Technologies", level=1)
add_table(doc,
    ["Aspect", "Proposed Technology"],
    [
        ["Frontend", "React.js / HTML5 - CSS3 - JavaScript"],
        ["Backend", "Node.js (Express) or equivalent"],
        ["Database", "PostgreSQL or MySQL"],
        ["Version Control", "Git & GitHub"],
        ["Development Environment", "Visual Studio Code"],
        ["Project Management", "Trello / Notion for task distribution and progress tracking"],
    ]
)

doc.add_page_break()

# ---------------- Chapter 9 ----------------
add_heading(doc, "Chapter 9: Work Plan and Timeline", level=1)
add_par(doc,
    "The following is a preliminary work plan distributed across the phases of Graduation Project 1, with "
    "implementation and testing to be completed in Graduation Project 2."
)
add_table(doc,
    ["Phase", "Description", "Estimated Duration"],
    [
        ["1", "Problem study and requirements gathering", "2 weeks"],
        ["2", "Review and analysis of related systems", "1 week"],
        ["3", "Defining system requirements (functional and non-functional)", "2 weeks"],
        ["4", "Use case and actor analysis", "1 week"],
        ["5", "Preliminary database and architecture design", "2 weeks"],
        ["6", "Selecting technologies and setting up the environment", "1 week"],
        ["7", "Documentation and preparation of the Graduation Project 1 report", "2 weeks"],
    ]
)

doc.add_page_break()

# ---------------- Chapter 10 ----------------
add_heading(doc, "Chapter 10: Expected Risks and Mitigation Plan", level=1)
add_table(doc,
    ["Risk", "Mitigation Plan"],
    [
        ["Delay in accurately gathering requirements", "Continuous communication with the supervisor and defining a clear scope in advance"],
        ["Increasing design complexity in later phases", "Adopt an incremental design approach and document each phase"],
        ["Lack of experience with certain technologies", "Allocate time for self-learning and use reliable resources"],
        ["Limited time allocated for the project", "Set a realistic timeline with a safety margin for each phase"],
    ]
)

doc.add_page_break()

# ---------------- References ----------------
add_heading(doc, "References", level=1)
refs = [
    "Sommerville, I. (2015). Software Engineering (10th ed.). Pearson Education.",
    "Pressman, R. S., & Maxim, B. R. (2014). Software Engineering: A Practitioner's Approach (8th ed.). McGraw-Hill.",
    "Koha Library Software Documentation. https://koha-community.org",
    "Elmasri, R., & Navathe, S. B. (2016). Fundamentals of Database Systems (7th ed.). Pearson.",
    "MDN Web Docs. https://developer.mozilla.org",
]
for i, r in enumerate(refs, 1):
    add_par(doc, f"[{i}] {r}", size=11)

doc.save("Graduation_Project1_Online_Library_EN.docx")
print("done en")
