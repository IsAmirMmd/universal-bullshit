# -*- coding: utf-8 -*-
"""Builds ../8086-midterm-notes.html  (run: python -X utf8 build_asm_notes.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from asmlib import page
import sec_theory as T, sec_ref as R, sec_code as C, sec_hw1 as H

TITLE = "جزوه‌ی میان‌ترم ریزپردازنده 8086: تحلیل کد، مکمل‌ها و مرجع دستورها"
HERO = ('<header class="hero"><h1>%s</h1><p>تحلیل خط‌به‌خط کدهای اسمبلی، روش‌های مکمل 1 و 2 و n، '
        'و ساخت عدد باینری علامت‌دار؛ بر پایه‌ی PDFهای درس و فایل <code style="background:rgba(255,255,255,.2);'
        'color:#fff;border-color:transparent">8086_basics.asm</code></p>'
        '<div class="chips"><span>معماری 8086</span><span>مکمل‌ها</span><span>مرجع دستورها</span>'
        '<span>تحلیل کد</span><span>حل تمرین</span></div></header>') % TITLE

sections = [
    ("arch", "معماری و ثبات‌های 8086", T.arch()),
    ("flags", "ثبات پرچم‌ها", T.flags()),
    ("numbers", "مبناها، واحدها و ثابت‌ها", T.numbers()),
    ("compl", "مکمل 1، مکمل 2، مکمل n و عدد علامت‌دار", T.complements()),
    ("ref", "مرجع دستورهای 8086", R.instructions()),
    ("basics", "تحلیل فایل <bdi dir=\"ltr\">8086_basics.asm</bdi>", C.basics()),
    ("classhw", "تحلیل کد تمرین اسمبلی (بخش اول)", C.class_hw()),
    ("hw1", "تمرین hw1: هفت قطعه‌کد و پاسخ‌ها", H.hw1()),
    ("book", "مثال‌های کتاب: پرش، حلقه و پورت", C.textbook()),
    ("jumps", "مثال‌های جزوه‌ی پرش‌ها (<bdi dir=\"ltr\">8086_Jumps</bdi>)", C.jumps_pdf()),
    ("ex", "حل تمرین برنامه‌نویسی (سؤال 3 تا 6)", C.exercises()),
    ("cheat", "روش تحلیل و برگه‌ی تقلب", C.cheat()),
]
out = os.path.join(os.path.dirname(__file__), "..", "8086-midterm-notes.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(page(TITLE, sections, HERO))
print("wrote", os.path.abspath(out), os.path.getsize(out) // 1024, "KB")
