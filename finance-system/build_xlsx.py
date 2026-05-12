#!/usr/bin/env python3
"""
بناء ملف Excel كامل لنظام الإدارة المالية الشخصية للأسرة السعودية
Family CFO System – SAR Edition
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import CellIsRule, FormulaRule, ColorScaleRule
from openpyxl.workbook.views import BookView

# ════════════════════════════════════════════════════════════
# الأنماط (Styles)
# ════════════════════════════════════════════════════════════

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1F4E78")
TOTAL_FILL = PatternFill("solid", fgColor="D9E1F2")
TOTAL_FONT = Font(name="Calibri", size=11, bold=True)
ALERT_FILL_RED = PatternFill("solid", fgColor="F8CBAD")
ALERT_FILL_YELLOW = PatternFill("solid", fgColor="FFF2CC")
ALERT_FILL_GREEN = PatternFill("solid", fgColor="C6EFCE")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
RIGHT = Alignment(horizontal="right", vertical="center", wrap_text=True)
THIN = Side(border_style="thin", color="B4B4B4")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def style_header(ws, row, num_cols):
    for col in range(1, num_cols + 1):
        c = ws.cell(row=row, column=col)
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
        c.alignment = CENTER
        c.border = BORDER


def style_data(ws, start_row, end_row, num_cols):
    for r in range(start_row, end_row + 1):
        for col in range(1, num_cols + 1):
            c = ws.cell(row=r, column=col)
            c.alignment = RIGHT
            c.border = BORDER


def style_total(ws, row, num_cols):
    for col in range(1, num_cols + 1):
        c = ws.cell(row=row, column=col)
        c.fill = TOTAL_FILL
        c.font = TOTAL_FONT
        c.border = BORDER


def set_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


# ════════════════════════════════════════════════════════════
# إنشاء المصنف
# ════════════════════════════════════════════════════════════

wb = Workbook()
wb.remove(wb.active)

# اتجاه RTL يُضبط لكل ورقة عبر sheet_view.rightToLeft = True


# ════════════════════════════════════════════════════════════
# 1. DASH – لوحة التحكم
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("DASH")
ws.sheet_view.rightToLeft = True

ws["A1"] = "📊 لوحة التحكم المالية"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:F1")

headers = ["المؤشر KPI", "القيمة", "المعادلة", "الهدف", "الحالة", "التنبيه"]
for i, h in enumerate(headers, 1):
    ws.cell(row=3, column=i, value=h)
style_header(ws, 3, 6)

dash_data = [
    ("الدخل الشهري",       "=SUM(INC!D2:D20)",                              "—",      '=IF(B4>0,"🟢","🔴")', ""),
    ("إجمالي المصروفات",   "=SUM(FIX!E2:E20)+SUMIFS(VAR!D:D,VAR!A:A,\">=\"&DATE(2026,5,1),VAR!A:A,\"<=\"&DATE(2026,5,31))", "—", '=IF(B5<B4*0.7,"🟢","🟠")', ""),
    ("إجمالي الأقساط",     "=SUMIF(DEBT!K:K,\"نشط\",DEBT!G:G)",              "—",      '=IF(B6/B4<0.33,"🟢","🔴")', ""),
    ("صافي التدفق",        "=B4-B5-B6",                                     ">15% من الدخل", '=IF(B7/B4>0.15,"🟢",IF(B7>0,"🟠","🔴"))', '=IF(B7<0,"🔴 عجز شهري - راجع المصروفات","")'),
    ("نسبة الالتزامات DTI", "=B6/B4",                                        "<33%",   '=IF(B8<0.33,"🟢",IF(B8<0.45,"🟠","🔴"))', '=IF(B8>0.33,"🟠 الالتزامات قريبة من السقف","")'),
    ("معدل الادخار",       "=(CASH!C7+CASH!C8)/B4",                          ">20%",   '=IF(B9>0.20,"🟢",IF(B9>0.10,"🟠","🔴"))', '=IF(B9<0.10,"🟠 معدل الادخار منخفض","")'),
    ("تغطية الطوارئ (شهر)", "=EMRG!D7/(SUM(FIX!E2:E20)+B6)",                 ">=6",    '=IF(B10>=6,"🟢",IF(B10>=3,"🟡","🔴"))', '=IF(B10<3,"🔴 صندوق الطوارئ غير كافٍ","")'),
    ("صافي الثروة",        "=NW!D8-NW!D13",                                  "ينمو شهرياً", '=IF(B11>0,"🟢","🔴")', ""),
    ("درجة المخاطر",       "=RISK!E12",                                       "<30",    '=IF(B12<=30,"🟢",IF(B12<=60,"🟡",IF(B12<=80,"🟠","🔴")))', '=IF(B12>60,"🔴 مخاطر مرتفعة","")'),
    ("الفائض السنوي المتوقع", "=B7*12",                                       "—",      "—", ""),
]

for i, (name, formula, target, status, alert) in enumerate(dash_data, start=4):
    ws.cell(row=i, column=1, value=name)
    ws.cell(row=i, column=2, value=formula)
    ws.cell(row=i, column=3, value=formula if isinstance(formula, str) and formula.startswith("=") else "—")
    ws.cell(row=i, column=4, value=target)
    ws.cell(row=i, column=5, value=status)
    ws.cell(row=i, column=6, value=alert)
    # عمود B هو القيمة الفعلية، عمود C يبقى نص للمعادلة المرجعية
    ws.cell(row=i, column=3, value="(انظر القيمة في B)")

style_data(ws, 4, 13, 6)
ws.cell(row=8, column=2).number_format = "0.00%"
ws.cell(row=9, column=2).number_format = "0.00%"

ws["A15"] = "🎯 قواعد القراءة"
ws["A15"].font = Font(bold=True, size=12, color="1F4E78")
ws.merge_cells("A15:F15")

rules = [
    "🟢 أخضر: المؤشر داخل النطاق الآمن",
    "🟡 أصفر: انتباه - يحتاج متابعة",
    "🟠 برتقالي: تحذير - يحتاج إجراء قريب",
    "🔴 أحمر: خطر - يحتاج إجراء فوري",
]
for i, r in enumerate(rules, start=16):
    ws.cell(row=i, column=1, value=r)
    ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=6)

set_widths(ws, [28, 18, 35, 18, 12, 45])


# ════════════════════════════════════════════════════════════
# 2. INC – الدخل
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("INC")
ws.sheet_view.rightToLeft = True

ws["A1"] = "💰 الدخل الشهري"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:G1")

headers = ["الشهر", "المصدر", "النوع", "الصافي (ر.س.)", "التكرار", "الاستقرار", "ملاحظات"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 7)

inc_rows = [
    ("2026-05", "راتب أساسي", "راتب", 18000, "شهري", "ثابت", "بعد التأمينات والاستقطاعات"),
    ("2026-05", "بدل سكن", "بدل", 3000, "شهري", "قابل للإلغاء", "يختفي عند النقل أو التملك"),
    ("2026-05", "بدل نقل", "بدل", 1000, "شهري", "ثابت", ""),
    ("2026-05", "عمل جانبي", "جانبي", 1000, "شهري", "متغير", "غير مضمون"),
    ("2026-05", "إيجار عقار", "إيجار", 0, "شهري", "—", "لا يوجد حالياً"),
]
for r, row in enumerate(inc_rows, start=3):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)
style_data(ws, 3, 7, 7)

ws.cell(row=9, column=3, value="إجمالي الدخل")
ws.cell(row=9, column=4, value="=SUM(D3:D7)")
ws.cell(row=10, column=3, value="الراتب الأساسي فقط (سيناريو سيء)")
ws.cell(row=10, column=4, value="=D3")
ws.cell(row=11, column=3, value="نسبة الدخل المضمون")
ws.cell(row=11, column=4, value="=(D3+D5)/D9")
ws.cell(row=11, column=4).number_format = "0.00%"
ws.cell(row=12, column=3, value="استقرار الدخل (مؤشر)")
ws.cell(row=12, column=4, value="=1-STDEV(D3:D7)/AVERAGE(D3:D7)")
ws.cell(row=12, column=4).number_format = "0.00"

style_total(ws, 9, 7)
style_total(ws, 10, 7)
style_total(ws, 11, 7)
style_total(ws, 12, 7)

set_widths(ws, [12, 20, 12, 16, 12, 16, 30])


# ════════════════════════════════════════════════════════════
# 3. FIX – المصروفات الثابتة
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("FIX")
ws.sheet_view.rightToLeft = True

ws["A1"] = "🏠 المصروفات الثابتة"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:H1")

headers = ["التصنيف", "البند", "الجهة", "يوم الاستحقاق", "الشهري (ر.س.)", "السنوي", "قابل للتفاوض؟", "ملاحظات"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 8)

fix_rows = [
    ("سكن", "إيجار", "المالك", 1, 3500, None, "لا", "عقد سنوي"),
    ("فواتير", "كهرباء", "SEC", 15, 600, None, "لا", "متوسط"),
    ("فواتير", "مياه", "NWC", 15, 80, None, "لا", ""),
    ("اتصالات", "جوال + إنترنت", "STC", 5, 350, None, "نعم", "قابل للتقليل بـ100"),
    ("تعليم", "مدرسة الأبناء", "المدرسة", 25, 2000, None, "لا", "÷12"),
    ("تأمين", "سيارة", "شركة تأمين", 10, 250, None, "نعم", "قارن سنوياً"),
    ("اشتراكات", "بث رقمي", "منصات", 1, 120, None, "نعم", "راجع الاستخدام"),
]
for r, row in enumerate(fix_rows, start=3):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)
    ws.cell(row=r, column=6, value=f"=E{r}*12")

style_data(ws, 3, 9, 8)

ws.cell(row=10, column=4, value="إجمالي الثابت")
ws.cell(row=10, column=5, value="=SUM(E3:E9)")
ws.cell(row=10, column=6, value="=SUM(F3:F9)")
ws.cell(row=11, column=4, value="نسبة من الدخل")
ws.cell(row=11, column=5, value="=E10/INC!D9")
ws.cell(row=11, column=5).number_format = "0.00%"
ws.cell(row=11, column=8, value="الآمن <40%")

style_total(ws, 10, 8)
style_total(ws, 11, 8)

set_widths(ws, [14, 20, 16, 14, 14, 14, 14, 28])


# ════════════════════════════════════════════════════════════
# 4. VAR – المصروفات المتغيرة
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("VAR")
ws.sheet_view.rightToLeft = True

ws["A1"] = "🛒 المصروفات المتغيرة (سجل يومي)"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:G1")

headers = ["التاريخ", "الفئة", "البند", "المبلغ (ر.س.)", "طريقة الدفع", "التصنيف", "ملاحظات"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 7)

from datetime import date
var_rows = [
    (date(2026,5,2),  "طعام",      "بقالة أسبوعية",  450, "بطاقة", "N",  ""),
    (date(2026,5,3),  "وقود",      "تعبئة سيارة",    180, "بطاقة", "N",  ""),
    (date(2026,5,5),  "ترفيه",     "مطعم عائلي",     320, "كاش",   "W",  ""),
    (date(2026,5,7),  "أسرة",      "ملابس أبناء",    600, "بطاقة", "SN", "موسمي"),
    (date(2026,5,10), "اشتراكات",  "بث رقمي إضافي",   50, "بطاقة", "C",  "يلغى"),
    (date(2026,5,12), "طعام",      "بقالة أسبوعية",  420, "بطاقة", "N",  ""),
    (date(2026,5,15), "صيانة",     "زيت سيارة",      280, "بطاقة", "N",  ""),
    (date(2026,5,18), "ترفيه",     "مقهى",            95, "كاش",   "W",  ""),
]
for r, row in enumerate(var_rows, start=3):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)
style_data(ws, 3, 10, 7)

ws.cell(row=12, column=3, value="إجمالي الشهر")
ws.cell(row=12, column=4, value="=SUM(D3:D11)")
ws.cell(row=13, column=3, value="نسبة الضروري (N)")
ws.cell(row=13, column=4, value='=SUMIF(F3:F11,"N",D3:D11)/D12')
ws.cell(row=13, column=4).number_format = "0.00%"
ws.cell(row=14, column=3, value="نسبة الرفاهية (W)")
ws.cell(row=14, column=4, value='=SUMIF(F3:F11,"W",D3:D11)/D12')
ws.cell(row=14, column=4).number_format = "0.00%"
ws.cell(row=15, column=3, value="نسبة الحذف (C)")
ws.cell(row=15, column=4, value='=SUMIF(F3:F11,"C",D3:D11)/D12')
ws.cell(row=15, column=4).number_format = "0.00%"

style_total(ws, 12, 7)
style_total(ws, 13, 7)
style_total(ws, 14, 7)
style_total(ws, 15, 7)

ws["A17"] = "📋 رموز التصنيف:"
ws["A17"].font = Font(bold=True)
ws["A18"] = "N = ضروري (Need) | SN = شبه ضروري | W = رفاهية (Want) | C = يحذف فوراً"
ws.merge_cells("A18:G18")

set_widths(ws, [14, 14, 22, 14, 14, 12, 22])


# ════════════════════════════════════════════════════════════
# 5. DEBT – الالتزامات
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("DEBT")
ws.sheet_view.rightToLeft = True

ws["A1"] = "💳 الالتزامات والديون"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:N1")

headers = ["الالتزام", "النوع", "الجهة", "الأصل", "المتبقي", "تاريخ البداية",
           "القسط الشهري", "المدة (شهر)", "المتبقي (شهر)", "نسبة الربح",
           "الحالة", "إجمالي الربح", "الأولوية", "أثر على DTI"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 14)

debt_rows = [
    ("قرض شخصي",         "شخصي",  "بنك أ",       200000, 145000, date(2024,1,1), 4200, 60, None, 0.055, "نشط", None, 2, None),
    ("تمويل سيارة",       "سيارة", "شركة تمويل",   90000,  55000, date(2023,6,1), 1850, 60, None, 0.048, "نشط", None, 3, None),
    ("بطاقة ائتمانية",     "بطاقة", "بنك ب",         8000,   8000, date(2026,3,1),  800, 12, None, 0.18,  "نشط", None, 1, None),
    ("قرض حسن",          "قرض حسن", "جهة خيرية",  30000,  20000, date(2024,3,1),  500, 60, None, 0.0,   "نشط", None, 5, None),
    ("تمويل عقاري محتمل", "عقاري", "البنك السعودي", 720000, 720000, date(2026,6,1), 4420,300, None, 0.055, "محتمل", None, "—", None),
]
for r, row in enumerate(debt_rows, start=3):
    for c, val in enumerate(row, 1):
        if val is not None:
            ws.cell(row=r, column=c, value=val)
    # I = المتبقي بالأشهر
    ws.cell(row=r, column=9, value=f"=H{r}-DATEDIF(F{r},TODAY(),\"m\")")
    # L = إجمالي الربح
    ws.cell(row=r, column=12, value=f"=(G{r}*H{r})-D{r}")
    # N = أثر على DTI
    ws.cell(row=r, column=14, value=f"=G{r}/INC!D9")
    ws.cell(row=r, column=14).number_format = "0.00%"
    ws.cell(row=r, column=10).number_format = "0.00%"

style_data(ws, 3, 7, 14)

ws.cell(row=9, column=6, value="إجمالي الأقساط النشطة")
ws.cell(row=9, column=7, value='=SUMIF(K3:K7,"نشط",G3:G7)')
ws.cell(row=10, column=6, value="DTI الحالي")
ws.cell(row=10, column=7, value="=G9/INC!D9")
ws.cell(row=10, column=7).number_format = "0.00%"
ws.cell(row=11, column=6, value="DTI مع التمويل العقاري")
ws.cell(row=11, column=7, value="=(G9+G7)/INC!D9")
ws.cell(row=11, column=7).number_format = "0.00%"
ws.cell(row=12, column=6, value="حكم التمويل الجديد")
ws.cell(row=12, column=7, value='=IF(G11<0.33,"آمن ✅",IF(G11<0.45,"مخاطرة 🟠","ممنوع 🔴"))')

style_total(ws, 9, 14)
style_total(ws, 10, 14)
style_total(ws, 11, 14)
style_total(ws, 12, 14)

set_widths(ws, [22, 12, 16, 12, 12, 14, 12, 12, 14, 12, 10, 14, 10, 12])


# ════════════════════════════════════════════════════════════
# 6. HOME – السكن والعقار
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("HOME")
ws.sheet_view.rightToLeft = True

ws["A1"] = "🏘️ مقارنة قرارات السكن"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:G1")

headers = ["المعيار", "إيجار حالياً", "شراء جاهز", "شراء على الخارطة", "بناء أرض", "بيع أصل", "تأجير + استثمار"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 7)

home_data = [
    ("التكلفة الإجمالية",     0,      800000, 750000, 950000, 0, 0),
    ("الدفعة الأولى",        0,      80000,  75000,  200000, 0, 0),
    ("مبلغ التمويل",         0,      720000, 675000, 750000, 0, 0),
    ("مدة التمويل (سنة)",     0,      25,     25,     20,     0, 0),
    ("نسبة الربح",           0,      0.055,  0.053,  0.06,   0, 0),
    ("القسط الشهري",         3500,   None,   None,   None,   0, 3500),
    ("إجمالي الربح",          0,      None,   None,   None,   0, 0),
    ("الدعم السكني",         0,      100000, 100000, 100000, 0, 0),
    ("أثر السيولة (1-10)",   9,      3,      4,      2,      7, 8),
    ("أثر الديون (1-10)",    10,     3,      4,      2,      9, 9),
    ("بناء الأصول (1-10)",   2,      9,      8,      9,      5, 6),
    ("مناسبة الأسرة (1-10)", 7,      8,      7,      9,      5, 7),
    ("المرونة (1-10)",       10,     3,      4,      2,      8, 9),
    ("المخاطر (1-10)",       3,      7,      8,      9,      5, 4),
    ("العائد المتوقع (1-10)", 3,     8,      8,      9,      4, 7),
    ("الضغط الشهري (1-10)",  4,      8,      7,      9,      3, 4),
]
for r, row in enumerate(home_data, start=3):
    for c, val in enumerate(row, 1):
        if val is not None:
            ws.cell(row=r, column=c, value=val)

# معادلات القسط الشهري (الصف 8 = القسط)
ws.cell(row=8, column=3, value="=PMT(C7/12,C6*12,-C5)")  # شراء جاهز
ws.cell(row=8, column=4, value="=PMT(D7/12,D6*12,-D5)")
ws.cell(row=8, column=5, value="=PMT(E7/12,E6*12,-E5)")

# إجمالي الربح
ws.cell(row=9, column=3, value="=C8*C6*12-C5")
ws.cell(row=9, column=4, value="=D8*D6*12-D5")
ws.cell(row=9, column=5, value="=E8*E6*12-E5")

# نسبة الربح كنسبة مئوية
for col in range(2, 8):
    ws.cell(row=7, column=col).number_format = "0.00%"

# الدرجة المرجحة (الصف 19)
ws.cell(row=19, column=1, value="الدرجة المرجحة /100")
ws.cell(row=19, column=1).font = TOTAL_FONT
weights_formula = (
    "=(B11*0.20+B12*0.15+B13*0.15+B14*0.15+(11-B16)*0.10+(11-B16)*0.10+B17*0.10+(11-B18)*0.05)*10"
)
for col_letter in ["B","C","D","E","F","G"]:
    ws.cell(row=19, column=ord(col_letter)-64, value=weights_formula.replace("B", col_letter))

style_data(ws, 3, 18, 7)
style_total(ws, 19, 7)

# توصية
ws.cell(row=20, column=1, value="التوصية")
ws.cell(row=20, column=1).font = TOTAL_FONT
ws.cell(row=20, column=2, value='=IF(B19=MAX(B19:G19),"✅ الأفضل","")')
for c, col in enumerate(["B","C","D","E","F","G"], start=2):
    ws.cell(row=20, column=c, value=f'=IF({col}19=MAX($B$19:$G$19),"✅ الأفضل","")')
style_total(ws, 20, 7)

set_widths(ws, [24, 16, 16, 18, 16, 16, 18])


# ════════════════════════════════════════════════════════════
# 7. EMRG – صندوق الطوارئ
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("EMRG")
ws.sheet_view.rightToLeft = True

ws["A1"] = "🚨 صندوق الطوارئ"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:F1")

headers = ["التاريخ", "النوع", "المبلغ", "الرصيد", "السبب", "الحساب"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 6)

emrg_rows = [
    (date(2026,1,15), "إيداع", 2000,  2000, "بداية",        "حساب طوارئ"),
    (date(2026,2,15), "إيداع", 2000,  4000, "شهري",         "حساب طوارئ"),
    (date(2026,3,15), "إيداع", 2000,  6000, "شهري",         "حساب طوارئ"),
    (date(2026,4,15), "سحب",  -1500,  4500, "عطل سيارة",    "حساب طوارئ"),
    (date(2026,5,15), "إيداع", 2500,  7000, "تعويض + شهري", "حساب طوارئ"),
]
for r, row in enumerate(emrg_rows, start=3):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)
style_data(ws, 3, 7, 6)

ws.cell(row=9, column=2, value="الرصيد الحالي")
ws.cell(row=9, column=4, value="=D7")
ws.cell(row=10, column=2, value="المصروفات الحرجة شهرياً")
ws.cell(row=10, column=4, value='=SUM(FIX!E3:E9)+SUMIF(DEBT!K3:K7,"نشط",DEBT!G3:G7)+SUMIF(VAR!F3:F11,"N",VAR!D3:D11)')
ws.cell(row=11, column=2, value="الهدف (6 أشهر)")
ws.cell(row=11, column=4, value="=D10*6")
ws.cell(row=12, column=2, value="نسبة التغطية")
ws.cell(row=12, column=4, value="=D9/D11")
ws.cell(row=12, column=4).number_format = "0.00%"
ws.cell(row=13, column=2, value="أشهر التغطية")
ws.cell(row=13, column=4, value="=D9/D10")
ws.cell(row=13, column=4).number_format = "0.00"
ws.cell(row=14, column=2, value="التصنيف")
ws.cell(row=14, column=4, value='=IF(D13>=6,"🟢 ممتاز",IF(D13>=3,"🟡 مقبول",IF(D13>=1,"🟠 ضعيف","🔴 خطر")))')

for r in range(9, 15):
    style_total(ws, r, 6)

set_widths(ws, [14, 22, 14, 14, 22, 16])


# ════════════════════════════════════════════════════════════
# 8. INV – الاستثمارات
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("INV")
ws.sheet_view.rightToLeft = True

ws["A1"] = "📈 المحفظة الاستثمارية"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:L1")

headers = ["الأصل", "النوع", "السوق", "العملة", "المستثمر", "القيمة الحالية",
           "ربح/خسارة", "العائد %", "% من المحفظة", "المخاطر", "الأفق", "الهدف"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 12)

inv_rows = [
    ("صندوق مؤشر سعودي", "صندوق", "تداول",   "SAR", 30000, 33500),
    ("صكوك حكومية",      "صكوك",  "SAR",     "SAR", 20000, 20800),
    ("سهم محلي",         "سهم",   "تداول",   "SAR", 15000, 14200),
    ("صندوق عالمي",      "صندوق", "عالمي",   "USD", 20000, 22000),
    ("ذهب",             "ذهب",   "محلي",    "SAR",  5000,  5500),
    ("نقد استثماري",     "نقد",   "SAR",     "SAR",  6000,  6000),
]
extras = [("M",5,"تقاعد"), ("L",3,"سيولة"), ("H",5,"تقاعد"), ("M",10,"تقاعد"), ("M","تحوط","حماية"), ("L","قصير","فرص")]
for r, (row, extra) in enumerate(zip(inv_rows, extras), start=3):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)
    ws.cell(row=r, column=7, value=f"=F{r}-E{r}")
    ws.cell(row=r, column=8, value=f"=G{r}/E{r}")
    ws.cell(row=r, column=8).number_format = "0.00%"
    ws.cell(row=r, column=9, value=f"=F{r}/$F$10")
    ws.cell(row=r, column=9).number_format = "0.00%"
    ws.cell(row=r, column=10, value=extra[0])
    ws.cell(row=r, column=11, value=extra[1])
    ws.cell(row=r, column=12, value=extra[2])

style_data(ws, 3, 8, 12)

ws.cell(row=10, column=4, value="إجمالي")
ws.cell(row=10, column=5, value="=SUM(E3:E8)")
ws.cell(row=10, column=6, value="=SUM(F3:F8)")
ws.cell(row=10, column=7, value="=F10-E10")
ws.cell(row=10, column=8, value="=G10/E10")
ws.cell(row=10, column=8).number_format = "0.00%"

ws.cell(row=11, column=4, value="نسبة عالية المخاطر (H)")
ws.cell(row=11, column=5, value='=SUMIF(J3:J8,"H",F3:F8)/F10')
ws.cell(row=11, column=5).number_format = "0.00%"

ws.cell(row=12, column=4, value="أكبر تركيز")
ws.cell(row=12, column=5, value="=MAX(I3:I8)")
ws.cell(row=12, column=5).number_format = "0.00%"

ws.cell(row=13, column=4, value="التشخيص")
ws.cell(row=13, column=5, value='=IF(E12>0.30,"⚠️ أعد التوازن","✅ متوازنة")')

for r in range(10, 14):
    style_total(ws, r, 12)

set_widths(ws, [22, 12, 12, 10, 12, 14, 12, 10, 12, 10, 10, 14])


# ════════════════════════════════════════════════════════════
# 9. GOAL – الأهداف
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("GOAL")
ws.sheet_view.rightToLeft = True

ws["A1"] = "🎯 الأهداف المالية"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:K1")

headers = ["الهدف", "النوع", "المبلغ المطلوب", "المتوفر", "المتبقي", "التاريخ المستهدف",
           "الأشهر", "ادخار/شهر", "الأولوية", "واقعي؟", "الإجراء"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 11)

goals = [
    ("صندوق طوارئ كامل", "قصير",  50000,    7000,  date(2027,5,1), 1, "ادخار شهري"),
    ("دفعة أرض",         "متوسط", 200000,   25000, date(2029,5,1), 2, "تقليل الرفاهية"),
    ("تعليم الأبناء",     "طويل",  300000,   10000, date(2036,9,1), 3, "استثمار شهري"),
    ("التقاعد",          "طويل",  2000000,  81500, date(2046,1,1), 4, "زيادة الدخل"),
    ("رحلة عائلية",      "قصير",  15000,    3000,  date(2026,12,1), 5, "من الفائض"),
]
for r, g in enumerate(goals, start=3):
    ws.cell(row=r, column=1, value=g[0])
    ws.cell(row=r, column=2, value=g[1])
    ws.cell(row=r, column=3, value=g[2])
    ws.cell(row=r, column=4, value=g[3])
    ws.cell(row=r, column=5, value=f"=C{r}-D{r}")
    ws.cell(row=r, column=6, value=g[4])
    ws.cell(row=r, column=7, value=f'=DATEDIF(TODAY(),F{r},"m")')
    ws.cell(row=r, column=8, value=f"=E{r}/G{r}")
    ws.cell(row=r, column=9, value=g[5])
    ws.cell(row=r, column=10, value=f'=IF(H{r}<=DASH!B7*0.5,"✅","❌")')
    ws.cell(row=r, column=11, value=g[6])

style_data(ws, 3, 7, 11)

ws.cell(row=9, column=7, value="إجمالي ادخار شهري مطلوب")
ws.cell(row=9, column=8, value="=SUM(H3:H7)")
ws.cell(row=10, column=7, value="الفائض المتاح")
ws.cell(row=10, column=8, value="=DASH!B7")
ws.cell(row=11, column=7, value="هل مجموع الأهداف واقعي؟")
ws.cell(row=11, column=8, value='=IF(H9<=H10,"✅ نعم","❌ أعد ترتيب الأولويات")')

for r in range(9, 12):
    style_total(ws, r, 11)

set_widths(ws, [22, 10, 14, 12, 12, 14, 10, 12, 10, 10, 22])


# ════════════════════════════════════════════════════════════
# 10. CASH – التدفق النقدي
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("CASH")
ws.sheet_view.rightToLeft = True

ws["A1"] = "💸 التدفق النقدي الشهري (متوقع مقابل فعلي)"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:H1")

headers = ["البند", "متوقع", "فعلي", "الانحراف", "% الانحراف", "السبب", "الإجراء", "الحالة"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 8)

cash_rows = [
    ("الدخل",                23000, 23000, "—",            "🟢"),
    ("المصروفات الثابتة",      6900,  6850, "تحت السقف",    "🟢"),
    ("المصروفات المتغيرة",     4500,  5400, "مطاعم زائدة",  "🟠"),
    ("الأقساط",              7350,  7350, "—",            "🟢"),
    ("الادخار (طوارئ)",        2000,  1500, "عجز",          "🟠"),
    ("الاستثمار",             2000,  1500, "تأجيل",        "🟠"),
    ("الفائض/العجز",          250,   400,  "—",            "🟢"),
]
for r, row in enumerate(cash_rows, start=3):
    ws.cell(row=r, column=1, value=row[0])
    ws.cell(row=r, column=2, value=row[1])
    ws.cell(row=r, column=3, value=row[2])
    ws.cell(row=r, column=4, value=f"=C{r}-B{r}")
    ws.cell(row=r, column=5, value=f"=IFERROR(D{r}/B{r},0)")
    ws.cell(row=r, column=5).number_format = "0.00%"
    ws.cell(row=r, column=6, value=row[3])
    ws.cell(row=r, column=8, value=row[4])

style_data(ws, 3, 9, 8)

ws.cell(row=10, column=1, value="الرصيد بداية الشهر")
ws.cell(row=10, column=2, value=8000)
ws.cell(row=10, column=3, value=8000)
ws.cell(row=11, column=1, value="الرصيد المتوقع نهاية")
ws.cell(row=11, column=2, value="=B10+B9")
ws.cell(row=12, column=1, value="الرصيد الفعلي نهاية")
ws.cell(row=12, column=3, value=8400)
ws.cell(row=13, column=1, value="فرق غير مفسر")
ws.cell(row=13, column=3, value="=C12-B11")

for r in range(10, 14):
    style_total(ws, r, 8)

set_widths(ws, [22, 12, 12, 12, 12, 22, 22, 10])


# ════════════════════════════════════════════════════════════
# 11. NW – صافي الثروة
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("NW")
ws.sheet_view.rightToLeft = True

ws["A1"] = "💎 صافي الثروة"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:F1")

headers = ["القسم", "الفئة", "البند", "القيمة", "السيولة (1-10)", "ملاحظات"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 6)

nw_assets = [
    ("الأصول", "نقد",       "حساب جاري",            8000,   10, ""),
    ("الأصول", "نقد",       "صندوق طوارئ",          7000,    9, "EMRG"),
    ("الأصول", "استثمار",   "محفظة استثمارية",     102000,   7, "INV"),
    ("الأصول", "تقاعد",     "تأمينات اجتماعية",     45000,   1, "غير سائل"),
    ("الأصول", "أصول أخرى", "سيارة",                75000,   5, "قيمة سوقية"),
    ("الأصول", "أصول أخرى", "ذهب وعائلي",           15000,   7, ""),
]
for r, row in enumerate(nw_assets, start=3):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)
style_data(ws, 3, 8, 6)

ws.cell(row=9, column=3, value="إجمالي الأصول")
ws.cell(row=9, column=4, value="=SUM(D3:D8)")
style_total(ws, 9, 6)

nw_liab = [
    ("الخصوم", "قرض شخصي",      "بنك أ",       145000),
    ("الخصوم", "تمويل سيارة",    "شركة تمويل",   55000),
    ("الخصوم", "بطاقة ائتمانية", "بنك ب",         8000),
    ("الخصوم", "قرض حسن",       "جهة خيرية",    20000),
]
for r, row in enumerate(nw_liab, start=10):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)
style_data(ws, 10, 13, 6)

ws.cell(row=14, column=3, value="إجمالي الخصوم")
ws.cell(row=14, column=4, value="=SUM(D10:D13)")
ws.cell(row=15, column=3, value="صافي الثروة")
ws.cell(row=15, column=4, value="=D9-D14")
ws.cell(row=16, column=3, value="نسبة السيولة (>25% آمن)")
ws.cell(row=16, column=4, value='=SUMIFS(D3:D8,E3:E8,">=7")/D9')
ws.cell(row=16, column=4).number_format = "0.00%"
ws.cell(row=17, column=3, value="نسبة الرافعة (<40% آمن)")
ws.cell(row=17, column=4, value="=D14/D9")
ws.cell(row=17, column=4).number_format = "0.00%"

for r in range(14, 18):
    style_total(ws, r, 6)

set_widths(ws, [10, 16, 22, 14, 14, 22])


# ════════════════════════════════════════════════════════════
# 12. RISK – تحليل المخاطر
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("RISK")
ws.sheet_view.rightToLeft = True

ws["A1"] = "⚠️ تحليل المخاطر المالية"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:F1")

headers = ["#", "المعيار", "السؤال", "المدخل", "الدرجة (0-10)", "قاعدة التسجيل"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 6)

risk_rows = [
    (1, "DTI",              "نسبة الأقساط من الدخل",     "32%",            6,  "<25=0 / 25-33=3 / 33-45=6 / >45=10"),
    (2, "السيولة",          "أشهر التغطية السائلة",       "1.2 شهر",        6,  ">6=0 / 3-6=3 / 1-3=6 / <1=10"),
    (3, "صندوق الطوارئ",     "أشهر التغطية",              "1 شهر",          6,  "6+=0 / 3-6=3 / 1-3=6 / 0=10"),
    (4, "تنوع الدخل",        "عدد مصادر الدخل",            "1 + بدلات",     6,  "3+=0 / 2=3 / 1+بدلات=6 / 1=10"),
    (5, "المصروفات المتغيرة", "نسبتها من الدخل",           "23%",            3,  "<20=0 / 20-30=3 / 30-40=6 / >40=10"),
    (6, "التزامات قادمة",    "أحداث مالية كبرى",          "تمويل عقاري",     6,  "لا=0 / صغير=3 / متوسط=6 / كبير=10"),
    (7, "الاستثمار",         "نسبة الاستثمار من الدخل",    "7%",             6,  ">15=0 / 10-15=3 / 5-10=6 / <5=10"),
    (8, "وضوح الأهداف",      "عدد أهداف SMART",          "5",              0,  "5+=0 / 3-4=3 / 1-2=6 / 0=10"),
    (9, "التأمين",           "تغطية صحية + حياة",         "صحي فقط",        4,  "الاثنان=0 / واحد=4 / لا شيء=10"),
    (10, "قرارات معلقة",     "قرارات كبرى",                "عقار+ابتعاث",     10, "لا=0 / واحد=4 / عدة=10"),
]
for r, row in enumerate(risk_rows, start=3):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)
style_data(ws, 3, 12, 6)

ws.cell(row=13, column=4, value="المجموع")
ws.cell(row=13, column=5, value="=SUM(E3:E12)")
ws.cell(row=14, column=4, value="التصنيف")
ws.cell(row=14, column=5, value='=IF(E13<=30,"🟢 منخفض",IF(E13<=60,"🟡 متوسط",IF(E13<=80,"🟠 مرتفع","🔴 حرج")))')
ws.cell(row=15, column=4, value="الإجراء الموصى")
ws.cell(row=15, column=5, value='=IF(E13<=30,"استمر وركز على الاستثمار",IF(E13<=60,"عالج 2-3 معايير قبل أي قرار كبير",IF(E13<=80,"أوقف التمويل وابنِ الطوارئ","إعادة هيكلة فورية")))')

for r in range(13, 16):
    style_total(ws, r, 6)

set_widths(ws, [6, 18, 24, 16, 12, 32])


# ════════════════════════════════════════════════════════════
# 13. SCEN – مقارنة السيناريوهات
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("SCEN")
ws.sheet_view.rightToLeft = True

ws["A1"] = "🔀 مقارنة السيناريوهات المالية"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:G1")

headers = ["المؤشر", "الوضع الحالي", "شراء عقار الآن", "بناء بعد 3 سنوات",
           "تقليل الديون أولاً", "استثمار بدل السداد", "نقل لمدينة أقل تكلفة"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 7)

scen_rows = [
    ("الدخل المتوقع",       23000, 23000, 23000, 23000, 23000, 18000),
    ("الالتزامات الشهرية",   7350, 11770,  7350,  7350,  7350,  7350),
    ("المصروفات",          11200, 11200, 11200, 10500, 11200,  8500),
    ("الفائض الشهري",       None,  None,  None,  None,  None,  None),
    ("السيولة بعد سنة",     60000,  7000, 75000, 30000, 50000, 80000),
    ("صافي الثروة بعد 5س",  250000,480000,420000,320000,410000,290000),
    ("درجة المخاطر",          53,    78,    48,    40,    55,    45),
]
for r, row in enumerate(scen_rows, start=3):
    for c, val in enumerate(row, 1):
        if val is not None:
            ws.cell(row=r, column=c, value=val)

# الفائض = الدخل - الالتزامات - المصروفات (الصف 6)
for c in range(2, 8):
    col = get_column_letter(c)
    ws.cell(row=6, column=c, value=f"={col}3-{col}4-{col}5")

# الدرجة المرجحة
ws.cell(row=10, column=1, value="الدرجة /100")
ws.cell(row=10, column=1).font = TOTAL_FONT
for c in range(2, 8):
    col = get_column_letter(c)
    ws.cell(row=10, column=c,
            value=f"=({col}7/MAX($B$7:$G$7)*25)+({col}8/MAX($B$8:$G$8)*30)+((100-{col}9)/100*25)+({col}6/MAX($B$6:$G$6)*20)")
    ws.cell(row=10, column=c).number_format = "0.0"

ws.cell(row=11, column=1, value="القرار الأمثل")
ws.cell(row=11, column=1).font = TOTAL_FONT
for c in range(2, 8):
    col = get_column_letter(c)
    ws.cell(row=11, column=c, value=f'=IF({col}10=MAX($B$10:$G$10),"✅ الأفضل","")')

style_data(ws, 3, 9, 7)
style_total(ws, 10, 7)
style_total(ws, 11, 7)

set_widths(ws, [22, 14, 16, 16, 16, 16, 18])


# ════════════════════════════════════════════════════════════
# 14. EXEC – الملخص التنفيذي
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("EXEC")
ws.sheet_view.rightToLeft = True

ws["A1"] = "📋 الملخص التنفيذي الشهري"
ws["A1"].font = TITLE_FONT
ws.merge_cells("A1:C1")

headers = ["البند", "القيمة", "المصدر"]
for i, h in enumerate(headers, 1):
    ws.cell(row=2, column=i, value=h)
style_header(ws, 2, 3)

exec_rows = [
    ("الشهر",                     '=TEXT(TODAY(),"yyyy-mm")',  "تلقائي"),
    ("الدخل الشهري",               "=DASH!B4",                  "DASH"),
    ("إجمالي المصروفات",           "=DASH!B5",                  "DASH"),
    ("الأقساط",                   "=DASH!B6",                  "DASH"),
    ("الفائض/العجز",              "=DASH!B7",                  "DASH"),
    ("نسبة الالتزامات DTI",        "=DASH!B8",                  "DASH"),
    ("معدل الادخار",               "=DASH!B9",                  "DASH"),
    ("تغطية الطوارئ (شهر)",         "=DASH!B10",                 "DASH"),
    ("صافي الثروة",                "=DASH!B11",                 "DASH"),
    ("درجة المخاطر",               "=DASH!B12",                 "RISK"),
]
for r, row in enumerate(exec_rows, start=3):
    for c, val in enumerate(row, 1):
        ws.cell(row=r, column=c, value=val)
style_data(ws, 3, 12, 3)

ws.cell(row=8, column=2).number_format = "0.00%"
ws.cell(row=9, column=2).number_format = "0.00%"

ws.cell(row=14, column=1, value="✅ أهم 3 إنجازات الشهر")
ws.cell(row=14, column=1).font = Font(bold=True, color="008000")
for i in range(15, 18):
    ws.cell(row=i, column=1, value=f"{i-14}.")
    ws.cell(row=i, column=2, value="(املأ يدوياً)")

ws.cell(row=19, column=1, value="⚠️ أهم 3 انحرافات")
ws.cell(row=19, column=1).font = Font(bold=True, color="C00000")
for i in range(20, 23):
    ws.cell(row=i, column=1, value=f"{i-19}.")
    ws.cell(row=i, column=2, value="(املأ يدوياً)")

ws.cell(row=24, column=1, value="🎯 قرار الشهر القادم (واحد فقط)")
ws.cell(row=24, column=1).font = Font(bold=True, color="1F4E78")
ws.merge_cells("A24:C24")
ws.cell(row=25, column=1, value="□ ___________________________________")
ws.merge_cells("A25:C25")

set_widths(ws, [28, 24, 14])


# ════════════════════════════════════════════════════════════
# 15. README – صفحة تعليمات
# ════════════════════════════════════════════════════════════

ws = wb.create_sheet("README", 0)  # في البداية
ws.sheet_view.rightToLeft = True

ws["A1"] = "📚 نظام الإدارة المالية الشخصية للأسرة السعودية"
ws["A1"].font = Font(size=18, bold=True, color="1F4E78")
ws.merge_cells("A1:E1")

ws["A2"] = "Family CFO System – SAR Edition"
ws["A2"].font = Font(size=12, italic=True, color="666666")
ws.merge_cells("A2:E2")

readme_content = [
    ("",""),
    ("🎯 الفلسفة:", "نظام قرار لا نظام تسجيل"),
    ("","الأمان قبل العائد - السيولة قبل الأصول - الوضوح قبل الالتزام"),
    ("",""),
    ("📑 التبويبات:",""),
    ("DASH",  "لوحة التحكم - تعرض كل المؤشرات في صفحة واحدة"),
    ("INC",   "الدخل - كل مصادر الدخل الصافي"),
    ("FIX",   "المصروفات الثابتة - إيجار، فواتير، تعليم"),
    ("VAR",   "المصروفات المتغيرة - سجل يومي بتصنيف ذكي"),
    ("DEBT",  "الالتزامات والديون - مع فحص أمان التمويل الجديد"),
    ("HOME",  "السكن والعقار - مقارنة 6 خيارات سكن"),
    ("EMRG",  "صندوق الطوارئ - تتبع البناء والاستهلاك"),
    ("INV",   "الاستثمارات - محفظة وتوزيع أصول"),
    ("GOAL",  "الأهداف المالية - مع فحص الواقعية"),
    ("CASH",  "التدفق النقدي - متوقع مقابل فعلي"),
    ("NW",    "صافي الثروة - أصول وخصوم"),
    ("RISK",  "تحليل المخاطر - درجة /100"),
    ("SCEN",  "مقارنة السيناريوهات - 6 خيارات"),
    ("EXEC",  "الملخص التنفيذي - للطباعة شهرياً"),
    ("",""),
    ("⏰ الاستخدام الشهري:", "45 دقيقة شهرياً تكفي"),
    ("يوم 1",   "تحديث INC, FIX, DEBT (15 دقيقة)"),
    ("يومياً",  "تسجيل في VAR (دقيقة واحدة)"),
    ("يوم 15", "فحص نصفي في CASH (10 دقائق)"),
    ("يوم 28", "تحديث INV, EMRG, GOAL (30 دقيقة)"),
    ("يوم 30", "تعبئة EXEC وقرار الشهر القادم (20 دقيقة)"),
    ("",""),
    ("⚠️ ملاحظات:", ""),
    ("•", "جميع المبالغ بالريال السعودي (SAR)"),
    ("•", "الأوراق RTL (من اليمين لليسار) تلقائياً"),
    ("•", "المعادلات حية - عدّل الأرقام تتحدث المؤشرات"),
    ("•", "ابدأ بـ DASH واتبع التنبيهات قبل أي قرار كبير"),
    ("",""),
    ("📞 القاعدة الذهبية:", "قرار كبير = سيناريوهان على الأقل قبل التوقيع"),
]

for i, (a, b) in enumerate(readme_content, start=3):
    ws.cell(row=i, column=1, value=a)
    if a.startswith("📑") or a.startswith("⏰") or a.startswith("⚠️") or a.startswith("📞") or a.startswith("🎯"):
        ws.cell(row=i, column=1).font = Font(bold=True, size=12, color="1F4E78")
    elif a in ["DASH","INC","FIX","VAR","DEBT","HOME","EMRG","INV","GOAL","CASH","NW","RISK","SCEN","EXEC"]:
        ws.cell(row=i, column=1).font = Font(bold=True, color="1F4E78")
    ws.cell(row=i, column=2, value=b)
    ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=5)

set_widths(ws, [22, 30, 15, 15, 15])


# ════════════════════════════════════════════════════════════
# حفظ
# ════════════════════════════════════════════════════════════

OUTPUT = "/home/user/9mxm/finance-system/FamilyCFO_SAR.xlsx"
wb.save(OUTPUT)
print(f"✅ تم إنشاء الملف: {OUTPUT}")
print(f"   عدد التبويبات: {len(wb.sheetnames)}")
print(f"   التبويبات: {', '.join(wb.sheetnames)}")
