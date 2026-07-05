# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT_AR = "Arial"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
GOLD = RGBColor(0xB8, 0x86, 0x0B)
GRAY = RGBColor(0x44, 0x44, 0x44)

def set_rtl(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    bidi = OxmlElement('w:bidi')
    bidi.set(qn('w:val'), "1")
    pPr.append(bidi)

def set_run_rtl(run):
    rPr = run._r.get_or_add_rPr()
    rtl = OxmlElement('w:rtl')
    rtl.set(qn('w:val'), "1")
    rPr.append(rtl)
    run.font.name = FONT_AR
    r = run._r.rPr.rFonts
    if r is None:
        r = OxmlElement('w:rFonts')
        run._r.rPr.append(r)
    r.set(qn('w:cs'), FONT_AR)
    r.set(qn('w:ascii'), FONT_AR)
    r.set(qn('w:hAnsi'), FONT_AR)

def add_par(doc, text="", size=12, bold=False, color=None, align=WD_ALIGN_PARAGRAPH.RIGHT,
            space_after=8, space_before=0, style=None):
    p = doc.add_paragraph(style=style)
    set_rtl(p)
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if text:
        run = p.add_run(text)
        run.bold = bold
        run.font.size = Pt(size)
        if color:
            run.font.color.rgb = color
        set_run_rtl(run)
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

def add_bullet(doc, text, level=0):
    p = add_par(doc, "• " + text if level == 0 else "  ○ " + text, size=12, space_after=4)
    return p

def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        set_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_run_rtl(run)
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), '1F3A5F')
        hdr_cells[i]._tc.get_or_add_tcPr().append(shading)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            set_rtl(p)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(val))
            run.font.size = Pt(10.5)
            set_run_rtl(run)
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
    normal.font.name = FONT_AR
    normal.font.size = Pt(12)
    rpr = normal.element.get_or_add_rPr()
    rFonts = rpr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rpr.append(rFonts)
    rFonts.set(qn('w:cs'), FONT_AR)
    doc.settings.element.append(OxmlElement('w:bidi')) if False else None
    return doc

doc = new_doc()

# ---------------- Cover Page ----------------
for _ in range(2):
    doc.add_paragraph()
add_par(doc, "مشروع التخرج الأول", size=16, bold=True, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
add_par(doc, "(Graduation Project 1)", size=13, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30)

add_par(doc, "نظام مكتبة إلكترونية", size=30, bold=True, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
add_par(doc, "Online Library Management System", size=16, bold=True, color=GOLD, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)

add_par(doc, "تقرير توصيف وتخطيط المشروع", size=15, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=60)

info_table = doc.add_table(rows=4, cols=2)
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
labels = ["اسم الطالب", "التخصص", "المشرف", "التاريخ"]
values = ["......................................", "هندسة/علوم حاسوب", "......................................", "2026"]
for i in range(4):
    c0, c1 = info_table.rows[i].cells
    c1.text = ""
    p1 = c1.paragraphs[0]; set_rtl(p1); p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p1.add_run(labels[i] + "  :"); r1.bold = True; r1.font.size = Pt(12); set_run_rtl(r1)
    c0.text = ""
    p0 = c0.paragraphs[0]; set_rtl(p0); p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r0 = p0.add_run(values[i]); r0.font.size = Pt(12); set_run_rtl(r0)
    for cell in (c0, c1):
        cell.paragraphs[0].paragraph_format.space_after = Pt(10)

doc.add_page_break()

# ---------------- Table of Contents (manual) ----------------
add_heading(doc, "فهرس المحتويات", level=1)
toc_items = [
    "الفصل الأول: المقدمة",
    "الفصل الثاني: مشكلة الدراسة وأهمية المشروع",
    "الفصل الثالث: الأهداف والنطاق",
    "الفصل الرابع: الدراسات والأنظمة المشابهة",
    "الفصل الخامس: متطلبات النظام",
    "الفصل السادس: تحليل النظام (حالات الاستخدام)",
    "الفصل السابع: تصميم النظام الأولي (قاعدة البيانات والمعمارية)",
    "الفصل الثامن: التقنيات والأدوات المستخدمة",
    "الفصل التاسع: خطة العمل والجدول الزمني",
    "الفصل العاشر: المخاطر المتوقعة وخطة معالجتها",
    "المراجع",
]
for i, item in enumerate(toc_items, 1):
    add_par(doc, f"{item}", size=12.5)

doc.add_page_break()

# ---------------- Chapter 1: Introduction ----------------
add_heading(doc, "الفصل الأول: المقدمة", level=1)
add_par(doc, "1.1 نبذة عامة", size=14, bold=True, color=NAVY)
add_par(doc,
    "شهد العالم في السنوات الأخيرة تحولاً كبيراً نحو الأتمتة الرقمية في مختلف القطاعات، ومن أبرزها قطاع المكتبات "
    "الذي ما زال في كثير من المؤسسات التعليمية يعتمد على الطرق الورقية أو اليدوية في إدارة الكتب والإعارة والإرجاع. "
    "يهدف هذا المشروع إلى تصميم وتطوير نظام مكتبة إلكترونية (Online Library System) يتيح للمستخدمين تصفح الكتب "
    "المتوفرة، والبحث عنها، واستعارتها إلكترونياً، مع تمكين إدارة المكتبة (الأدمن) من متابعة حركة الكتب، والمستخدمين، "
    "ومواعيد الاستحقاق والإرجاع، وإدارة المخزون بشكل مركزي ودقيق."
)
add_par(doc,
    "يتكون النظام المقترح من واجهتين رئيسيتين: واجهة خاصة بالمستخدم (المستعير) تتيح له تصفح الكتب واستعارتها ومتابعة "
    "تاريخ استعاراته، وواجهة خاصة بالمسؤول (الأدمن) تتيح له إدارة الكتب والمستخدمين ومتابعة طلبات الاستعارة والإرجاع "
    "وإصدار التنبيهات عند اقتراب أو تجاوز موعد الإرجاع."
)

add_par(doc, "1.2 مشكلة الدراسة", size=14, bold=True, color=NAVY)
add_par(doc,
    "تعاني كثير من المكتبات الصغيرة والمتوسطة (المدرسية والجامعية والعامة) من الاعتماد على السجلات الورقية أو "
    "ملفات إكسل بسيطة لإدارة عمليات الإعارة والإرجاع، مما يؤدي إلى مشاكل عدة منها:"
)
for b in [
    "صعوبة معرفة الكتب المتاحة والمستعارة في وقت حقيقي.",
    "عدم وجود تنبيهات آلية بمواعيد استحقاق إرجاع الكتب، مما يزيد من نسبة التأخير والفقدان.",
    "بطء عملية البحث عن كتاب معين ضمن أرشيف ورقي أو ملفات غير مهيكلة.",
    "صعوبة إعداد تقارير دقيقة عن حركة الاستعارة والمستخدمين الأكثر نشاطاً.",
    "غياب نظام موحّد يتيح للمستخدم متابعة استعاراته من أي مكان.",
]:
    add_bullet(doc, b)

add_par(doc, "1.3 أهمية المشروع", size=14, bold=True, color=NAVY)
add_par(doc,
    "تكمن أهمية هذا المشروع في تقديم حل تقني متكامل يسهّل على المكتبات الانتقال من العمل اليدوي إلى نظام رقمي "
    "منظم، مما يوفر الوقت والجهد، ويقلل نسبة الأخطاء البشرية، ويحسّن تجربة المستخدم النهائي، ويمنح إدارة المكتبة "
    "أدوات تحكم ومتابعة دقيقة تساعد في اتخاذ القرار."
)

doc.add_page_break()

# ---------------- Chapter 2 ----------------
add_heading(doc, "الفصل الثاني: مشكلة الدراسة وأهمية المشروع", level=1)
add_par(doc, "2.1 تعريف المشكلة بشكل تفصيلي", size=14, bold=True, color=NAVY)
add_par(doc,
    "في ظل غياب الأنظمة الرقمية المتخصصة، تُدار عملية استعارة الكتب في كثير من الأحيان عبر دفاتر أو جداول بسيطة "
    "لا تدعم البحث السريع أو التنبيهات، ولا تتيح تعدد المستخدمين للوصول إلى البيانات في آن واحد بشكل آمن، كما لا "
    "توفر أي واجهة للمستخدم النهائي لمتابعة استعاراته أو تجديدها دون التوجه فعلياً إلى المكتبة."
)
add_par(doc, "2.2 المستفيدون من النظام", size=14, bold=True, color=NAVY)
for b in [
    "المستخدم (المستعير): طالب أو قارئ يرغب بتصفح الكتب واستعارتها ومتابعة تواريخ الإرجاع.",
    "الأدمن (مسؤول المكتبة): مسؤول عن إدارة الكتب، الفئات، المستخدمين، وطلبات الإعارة والإرجاع.",
]:
    add_bullet(doc, b)

doc.add_page_break()

# ---------------- Chapter 3 ----------------
add_heading(doc, "الفصل الثالث: الأهداف والنطاق", level=1)
add_par(doc, "3.1 الهدف العام", size=14, bold=True, color=NAVY)
add_par(doc, "تصميم وتطوير نظام إلكتروني متكامل لإدارة المكتبات يتيح إعارة وإرجاع الكتب إلكترونياً بكفاءة وأمان.")

add_par(doc, "3.2 الأهداف الفرعية", size=14, bold=True, color=NAVY)
for b in [
    "توفير قاعدة بيانات مركزية لجميع الكتب مع تصنيفها حسب الفئة والمؤلف والحالة (متاح/مستعار).",
    "تمكين المستخدم من البحث عن الكتب وتصفحها واستعارتها إلكترونياً.",
    "تسجيل تلقائي لتاريخ الاستعارة وتاريخ الاستحقاق وتاريخ الإرجاع الفعلي.",
    "إرسال تنبيهات للمستخدم عند اقتراب أو تجاوز موعد الإرجاع.",
    "تمكين الأدمن من إدارة الكتب (إضافة، تعديل، حذف) وإدارة حسابات المستخدمين.",
    "توفير تقارير إحصائية (الكتب الأكثر استعارة، المستخدمون الأكثر نشاطاً، الكتب المتأخرة).",
    "توفير نظام صلاحيات يفصل بين واجهة الأدمن وواجهة المستخدم.",
]:
    add_bullet(doc, b)

add_par(doc, "3.3 نطاق المشروع", size=14, bold=True, color=NAVY)
add_par(doc,
    "يركز هذا المشروع على تطوير نظام ويب لإدارة مكتبة واحدة (فرع واحد)، ويشمل النطاق: إدارة الكتب، إدارة المستخدمين، "
    "عمليات الإعارة والإرجاع، التنبيهات، والتقارير الأساسية. لا يشمل النطاق في هذه المرحلة: الدفع الإلكتروني للغرامات، "
    "دعم عدة فروع مكتبات، أو تطبيق الهاتف المحمول (يمكن اعتبارها امتدادات مستقبلية)."
)

add_par(doc, "3.4 محددات المشروع", size=14, bold=True, color=NAVY)
for b in [
    "المدة الزمنية المخصصة لمشروع التخرج الأول والثاني.",
    "الاعتماد على تقنيات مفتوحة المصدر لتقليل التكلفة.",
    "الحاجة لاتصال بالإنترنت لاستخدام النظام (نظام ويب).",
]:
    add_bullet(doc, b)

doc.add_page_break()

# ---------------- Chapter 4 ----------------
add_heading(doc, "الفصل الرابع: الدراسات والأنظمة المشابهة", level=1)
add_par(doc,
    "تم الاطلاع على عدد من الأنظمة والحلول المشابهة المستخدمة عالمياً ومحلياً في إدارة المكتبات، لاستخلاص أفضل "
    "الممارسات وتحديد الفجوات التي سيعالجها النظام المقترح."
)
add_table(doc,
    ["النظام", "المميزات", "أوجه القصور"],
    [
        ["Koha (نظام مفتوح المصدر)", "شامل ومتكامل، يدعم عدة فروع", "معقد نسبياً وواجهة غير حديثة"],
        ["أنظمة مكتبات جامعية محلية", "مخصصة لبيئة الجامعة", "غالباً بدون تنبيهات آلية أو واجهة ضعيفة للمستخدم"],
        ["حلول Excel/سجلات ورقية", "بسيطة وغير مكلفة", "عرضة للأخطاء، لا تدعم البحث أو التنبيهات"],
    ]
)
add_par(doc, "", space_after=4)
add_par(doc,
    "بناءً على هذه المقارنة، يهدف النظام المقترح إلى الجمع بين البساطة في الاستخدام، والتنبيهات الآلية لمواعيد "
    "الإرجاع، وواجهة حديثة وسهلة لكل من المستخدم والأدمن، دون التعقيد الزائد الموجود في الأنظمة الكبيرة."
)

doc.add_page_break()

# ---------------- Chapter 5: Requirements ----------------
add_heading(doc, "الفصل الخامس: متطلبات النظام", level=1)
add_par(doc, "5.1 المتطلبات الوظيفية (Functional Requirements)", size=14, bold=True, color=NAVY)

add_par(doc, "أ. متطلبات خاصة بالمستخدم (المستعير)", size=12.5, bold=True, color=GOLD)
for b in [
    "إنشاء حساب وتسجيل الدخول إلى النظام.",
    "تصفح قائمة الكتب المتاحة والبحث عنها حسب العنوان أو المؤلف أو الفئة.",
    "استعارة كتاب متاح إلكترونياً وتحديد ذلك في النظام.",
    "عرض قائمة الكتب المستعارة حالياً وتواريخ الاستحقاق.",
    "تجديد فترة الاستعارة (إن كان الكتاب غير محجوز من مستخدم آخر).",
    "استلام تنبيهات عند اقتراب أو تجاوز موعد الإرجاع.",
    "عرض سجل تاريخي لجميع عمليات الاستعارة السابقة.",
]:
    add_bullet(doc, b)

add_par(doc, "ب. متطلبات خاصة بالأدمن (مسؤول المكتبة)", size=12.5, bold=True, color=GOLD)
for b in [
    "تسجيل الدخول إلى لوحة تحكم منفصلة عن واجهة المستخدم.",
    "إضافة كتاب جديد وتعديل بياناته أو حذفه.",
    "إدارة فئات الكتب (تصنيفات).",
    "إدارة حسابات المستخدمين (تفعيل/تعطيل، عرض البيانات).",
    "متابعة طلبات الإعارة والموافقة عليها أو رفضها إن لزم.",
    "تسجيل عملية إرجاع الكتاب وتحديث حالته إلى متاح.",
    "عرض تقارير: الكتب الأكثر طلباً، المستخدمون المتأخرون في الإرجاع، إجمالي الكتب حسب الحالة.",
    "إرسال تنبيه يدوي أو آلي للمستخدمين المتأخرين.",
]:
    add_bullet(doc, b)

add_par(doc, "5.2 المتطلبات غير الوظيفية (Non-Functional Requirements)", size=14, bold=True, color=NAVY)
add_table(doc,
    ["المتطلب", "الوصف"],
    [
        ["الأمان (Security)", "تشفير كلمات المرور، وفصل صلاحيات الأدمن عن المستخدم"],
        ["سهولة الاستخدام (Usability)", "واجهة بسيطة وواضحة تناسب جميع الفئات العمرية"],
        ["الأداء (Performance)", "استجابة سريعة عند البحث وعرض قوائم الكتب"],
        ["الموثوقية (Reliability)", "دقة تسجيل تواريخ الاستعارة والإرجاع دون تعارض بيانات"],
        ["قابلية التوسع (Scalability)", "إمكانية إضافة ميزات مستقبلية مثل عدة فروع أو تطبيق موبايل"],
        ["التوافقية (Compatibility)", "عمل النظام على مختلف المتصفحات والأجهزة (تصميم متجاوب)"],
    ]
)

doc.add_page_break()

# ---------------- Chapter 6: Use Cases ----------------
add_heading(doc, "الفصل السادس: تحليل النظام (حالات الاستخدام)", level=1)
add_par(doc, "6.1 الفاعلون (Actors)", size=14, bold=True, color=NAVY)
for b in [
    "المستخدم / المستعير (User)",
    "الأدمن / مسؤول المكتبة (Admin)",
    "النظام (لإرسال التنبيهات الآلية)",
]:
    add_bullet(doc, b)

add_par(doc, "6.2 جدول حالات الاستخدام الرئيسية", size=14, bold=True, color=NAVY)
add_table(doc,
    ["رقم", "حالة الاستخدام", "الفاعل", "الوصف المختصر"],
    [
        ["UC-1", "تسجيل الدخول", "مستخدم/أدمن", "التحقق من بيانات الدخول والدخول إلى النظام"],
        ["UC-2", "البحث عن كتاب", "مستخدم", "البحث حسب العنوان/المؤلف/الفئة"],
        ["UC-3", "استعارة كتاب", "مستخدم", "طلب استعارة كتاب متاح وتسجيل تاريخ الاستحقاق"],
        ["UC-4", "إرجاع كتاب", "مستخدم/أدمن", "تسجيل إرجاع الكتاب وتحديث حالته"],
        ["UC-5", "تجديد الاستعارة", "مستخدم", "تمديد فترة الاستعارة لكتاب غير محجوز"],
        ["UC-6", "إدارة الكتب", "أدمن", "إضافة/تعديل/حذف بيانات الكتب"],
        ["UC-7", "إدارة المستخدمين", "أدمن", "عرض/تفعيل/تعطيل حسابات المستخدمين"],
        ["UC-8", "عرض التقارير", "أدمن", "استعراض إحصائيات الاستعارة والتأخير"],
        ["UC-9", "إرسال تنبيه استحقاق", "النظام", "إشعار تلقائي عند اقتراب/تجاوز موعد الإرجاع"],
    ]
)
add_par(doc,
    "ملاحظة: سيتم في مرحلة التصميم التفصيلي (مشروع التخرج الثاني) رسم مخطط حالات الاستخدام (Use Case Diagram) "
    "ومخطط تسلسل العمليات (Sequence Diagrams) لكل حالة استخدام رئيسية.", size=11, color=GRAY)

doc.add_page_break()

# ---------------- Chapter 7: Design ----------------
add_heading(doc, "الفصل السابع: تصميم النظام الأولي", level=1)
add_par(doc, "7.1 الكيانات الرئيسية لقاعدة البيانات (ERD المبدئي)", size=14, bold=True, color=NAVY)
add_table(doc,
    ["الكيان (Entity)", "أهم الحقول (Attributes)"],
    [
        ["User (المستخدم)", "المعرف، الاسم، البريد الإلكتروني، كلمة المرور، الدور (مستخدم/أدمن)، الحالة"],
        ["Book (الكتاب)", "المعرف، العنوان، المؤلف، الفئة، الرقم التسلسلي ISBN، عدد النسخ، الحالة"],
        ["Category (الفئة)", "المعرف، اسم الفئة"],
        ["Borrow (الاستعارة)", "المعرف، معرف المستخدم، معرف الكتاب، تاريخ الاستعارة، تاريخ الاستحقاق، تاريخ الإرجاع الفعلي، الحالة"],
        ["Notification (التنبيه)", "المعرف، معرف المستخدم، النص، النوع، التاريخ، حالة القراءة"],
    ]
)
add_par(doc, "", space_after=4)
add_par(doc,
    "العلاقات الأساسية: يمتلك المستخدم الواحد عدة عمليات استعارة (One-to-Many)، ويمكن أن يكون للكتاب الواحد عدة "
    "سجلات استعارة عبر الزمن (One-to-Many)، وينتمي كل كتاب إلى فئة واحدة (Many-to-One)."
)

add_par(doc, "7.2 المعمارية العامة المقترحة للنظام", size=14, bold=True, color=NAVY)
add_par(doc,
    "يُقترح بناء النظام وفق نمط العميل-الخادم (Client-Server) باستخدام معمارية ثلاثية الطبقات:"
)
for b in [
    "طبقة العرض (Presentation Layer): واجهة ويب للمستخدم وواجهة لوحة تحكم للأدمن.",
    "طبقة منطق الأعمال (Application/Business Logic Layer): خادم يدير عمليات الاستعارة، الإرجاع، التنبيهات والصلاحيات.",
    "طبقة البيانات (Data Layer): قاعدة بيانات علائقية لتخزين الكتب والمستخدمين وسجلات الاستعارة.",
]:
    add_bullet(doc, b)

doc.add_page_break()

# ---------------- Chapter 8: Tools ----------------
add_heading(doc, "الفصل الثامن: التقنيات والأدوات المستخدمة", level=1)
add_table(doc,
    ["الجانب", "التقنية المقترحة"],
    [
        ["واجهة المستخدم (Frontend)", "React.js / HTML5 - CSS3 - JavaScript"],
        ["الخادم (Backend)", "Node.js (Express) أو ما يعادلها"],
        ["قاعدة البيانات (Database)", "PostgreSQL أو MySQL"],
        ["التحكم بالإصدارات", "Git & GitHub"],
        ["بيئة التطوير", "Visual Studio Code"],
        ["إدارة المشروع", "Trello / Notion لتوزيع المهام ومتابعة التقدم"],
    ]
)

doc.add_page_break()

# ---------------- Chapter 9: Timeline ----------------
add_heading(doc, "الفصل التاسع: خطة العمل والجدول الزمني", level=1)
add_par(doc,
    "فيما يلي خطة عمل مبدئية موزعة على مراحل مشروع التخرج الأول، على أن يتم استكمال التنفيذ والاختبار في مشروع "
    "التخرج الثاني."
)
add_table(doc,
    ["المرحلة", "الوصف", "المدة التقديرية"],
    [
        ["1", "دراسة المشكلة وجمع المتطلبات", "أسبوعان"],
        ["2", "مراجعة الأنظمة المشابهة وتحليلها", "أسبوع"],
        ["3", "تحديد متطلبات النظام (وظيفية وغير وظيفية)", "أسبوعان"],
        ["4", "تحليل حالات الاستخدام والفاعلين", "أسبوع"],
        ["5", "التصميم الأولي لقاعدة البيانات والمعمارية", "أسبوعان"],
        ["6", "اختيار التقنيات وإعداد بيئة العمل", "أسبوع"],
        ["7", "توثيق وإعداد تقرير مشروع التخرج الأول", "أسبوعان"],
    ]
)

doc.add_page_break()

# ---------------- Chapter 10: Risks ----------------
add_heading(doc, "الفصل العاشر: المخاطر المتوقعة وخطة معالجتها", level=1)
add_table(doc,
    ["الخطر", "خطة المعالجة"],
    [
        ["تأخر جمع المتطلبات بدقة", "التواصل المستمر مع المشرف وتحديد نطاق واضح مسبقاً"],
        ["تعقيد التصميم في المراحل اللاحقة", "اعتماد تصميم مرحلي (Incremental) وتوثيق كل مرحلة"],
        ["نقص الخبرة ببعض التقنيات", "تخصيص وقت للتعلم الذاتي والاستعانة بمصادر موثوقة"],
        ["ضيق الوقت المخصص للمشروع", "وضع جدول زمني واقعي مع هامش أمان لكل مرحلة"],
    ]
)

doc.add_page_break()

# ---------------- References ----------------
add_heading(doc, "المراجع", level=1)
refs = [
    "Sommerville, I. (2015). Software Engineering (10th ed.). Pearson Education.",
    "Pressman, R. S., & Maxim, B. R. (2014). Software Engineering: A Practitioner's Approach (8th ed.). McGraw-Hill.",
    "Koha Library Software Documentation. https://koha-community.org",
    "Elmasri, R., & Navathe, S. B. (2016). Fundamentals of Database Systems (7th ed.). Pearson.",
    "MDN Web Docs. https://developer.mozilla.org",
]
for i, r in enumerate(refs, 1):
    add_par(doc, f"[{i}] {r}", size=11)

doc.save("Graduation_Project1_Online_Library_AR.docx")
print("done ar")
