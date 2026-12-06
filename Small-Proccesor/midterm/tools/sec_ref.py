# -*- coding: utf-8 -*-
from asmlib import table, box, calc


def instructions():
    b = []
    b.append("""<p>قاعده‌ی کلی: عملوند چپ مقصد (<code>dest</code>) و عملوند راست مبدأ (<code>src</code>) است. دو عملوند
هم‌زمان نمی‌توانند حافظه باشند، و اندازه‌ی هر دو عملوند باید برابر باشد (<code>MOV AX, BL</code> غلط است).</p>""")

    b.append("<h3>انتقال داده</h3>")
    b.append(table(["دستور", "عمل", "پرچم‌ها"], [
        ["<code>MOV dest, src</code>", "کپی src در dest (src عوض نمی‌شود). حافظه به حافظه ندارد؛ مقدار فوری را مستقیم در ثبات قطعه نمی‌شود ریخت؛ دو ثبات قطعه هم‌زمان نمی‌آیند.", "بدون تغییر"],
        ["<code>XCHG a, b</code>", "جابه‌جایی محتوای دو عملوند (هر دو عوض می‌شوند).", "بدون تغییر"],
        ["<code>LEA reg, mem</code>", "آدرس مؤثر (offset) محل حافظه را در ثبات می‌ریزد، نه محتوای آن را. <code>LEA SI,[BX+DI]</code> یعنی SI=BX+DI.", "بدون تغییر"],
        ["<code>CBW</code>", "بسط علامت AL به AX.", "بدون تغییر"],
        ["<code>CWD</code>", "بسط علامت AX به DX:AX.", "بدون تغییر"],
        ["<code>PUSH / POP</code>", "گذاشتن / برداشتن یک کلمه از پشته (SP دو واحد کم / زیاد می‌شود).", "بدون تغییر (POPF: بارگذاری)"],
        ["<code>IN / OUT</code>", "<code>IN AL, port</code> خواندن از پورت؛ <code>OUT port, AL</code> نوشتن در پورت. آدرس پورت یا عدد فوری 8 بیتی است یا در <code>DX</code>.", "بدون تغییر"]]))

    b.append("<h3>جمع و تفریق</h3>")
    b.append(table(["دستور", "عمل", "نکته"], [
        ["<code>ADD d, s</code>", "d = d + s", "همه‌ی پرچم‌ها (CF OF SF ZF AF PF)"],
        ["<code>ADC d, s</code>", "d = d + s + CF", "برای جمع چندکلمه‌ای؛ اگر CF=0 مانند ADD است"],
        ["<code>INC d</code>", "d = d + 1", "CF را عوض <b>نمی‌کند</b>؛ کوتاه‌تر و معمولاً سریع‌تر از ADD"],
        ["<code>SUB d, s</code>", "d = d − s", "تفریق خاصیت جابه‌جایی ندارد؛ CF=1 یعنی قرض (d &lt; s بدون علامت)"],
        ["<code>SBB d, s</code>", "d = d − s − CF", "تفریق چندکلمه‌ای"],
        ["<code>DEC d</code>", "d = d − 1", "CF را عوض نمی‌کند"],
        ["<code>NEG d</code>", "d = 0 − d (مکمل 2)", "علامت را عوض می‌کند؛ CF=0 فقط اگر d صفر بوده"],
        ["<code>CMP d, s</code>", "فقط پرچم‌ها را مطابق d − s می‌سازد، نتیجه ذخیره نمی‌شود", "پایه‌ی همه‌ی پرش‌های شرطی"]]))
    b.append(box("note", "عملوند دوم <code>CMP/ADD/SUB</code> می‌تواند ثبات، حافظه یا عدد فوری باشد، ولی هر دو عملوند هم‌زمان حافظه نباشند."))

    b.append("<h3>ضرب و تقسیم</h3>")
    b.append(table(["دستور", "عملوند", "عمل", "پرچم‌ها"], [
        ["<code>MUL src</code>", "8 بیتی", "<code>AX = AL × src</code> (بدون علامت)", "CF=OF=1 اگر AH ≠ 0؛ بقیه نامعین"],
        ["<code>MUL src</code>", "16 بیتی", "<code>DX:AX = AX × src</code>", "CF=OF=1 اگر DX ≠ 0"],
        ["<code>IMUL src</code>", "8 / 16 بیتی", "مثل MUL ولی علامت‌دار", "CF=OF=1 اگر نیمه‌ی بالا «بسط علامت» نیمه‌ی پایین نباشد"],
        ["<code>DIV src</code>", "8 بیتی", "<code>AL = AX ÷ src</code> ، <code>AH = باقی‌مانده</code>", "همه نامعین"],
        ["<code>DIV src</code>", "16 بیتی", "<code>AX = DX:AX ÷ src</code> ، <code>DX = باقی‌مانده</code>", "همه نامعین"],
        ["<code>IDIV src</code>", "8 / 16 بیتی", "مثل DIV ولی علامت‌دار؛ پیش‌تر <code>CBW</code> / <code>CWD</code> لازم است", "همه نامعین"]]))
    b.append(box("warn", """عملوند ضرب و تقسیم <b>نمی‌تواند عدد فوری</b> باشد (ابتدا در ثبات بریزید). تقسیم بر صفر یا خارج‌قسمتی که در مقصد
جا نشود، خطای <i>Divide error</i> می‌دهد. برای <code>DIV</code> 16 بیتی بدون علامت باید <code>DX = 0</code> شود."""))
    b.append(table(["عمل", "کد"], [
        ["بایت × بایت (علامت‌دار)", "<code>mov AL,byte1 / imul byte2</code> → AX"],
        ["کلمه × کلمه (علامت‌دار)", "<code>mov AX,word1 / imul word2</code> → DX:AX"],
        ["کلمه ÷ بایت (علامت‌دار)", "<code>mov AX,word1 / idiv byte1</code> → AL، AH"],
        ["بایت ÷ بایت (علامت‌دار)", "<code>mov AL,byte1 / cbw / idiv byte2</code>"],
        ["کلمه ÷ کلمه (علامت‌دار)", "<code>mov AX,word1 / cwd / idiv word2</code> → AX، DX"]]))

    b.append("<h3>دستورهای منطقی (بیت‌به‌بیت)</h3>")
    b.append(table(["دستور", "عمل", "نتیجه‌ی هر بیت", "کاربرد"], [
        ["<code>AND d, s</code>", "d = d AND s", "1 فقط اگر هر دو بیت 1 باشند", "صفر کردن بیت‌ها (ماسک)، باقی‌مانده بر 2^n (<code>AND AX,7</code> = باقی‌مانده بر 8)"],
        ["<code>OR d, s</code>", "d = d OR s", "0 فقط اگر هر دو بیت 0 باشند", "یک کردن بیت‌ها"],
        ["<code>XOR d, s</code>", "d = d XOR s", "1 اگر دو بیت متفاوت باشند", "معکوس کردن بیت‌ها؛ <code>XOR AX,AX</code> ثبات را صفر می‌کند (کوتاه‌تر از <code>MOV AX,0</code>)"],
        ["<code>NOT d</code>", "d = مکمل 1 d", "معکوس هر بیت", "بدون اثر روی پرچم‌ها"],
        ["<code>TEST a, b</code>", "پرچم‌های a AND b را می‌سازد، ذخیره نمی‌کند", "—", "بررسی بیت‌ها؛ <code>TEST AL,1</code>: اگر ZF=1 بیت 0 صفر بوده"]]))
    b.append("""<h4>ماسک: دستکاری بیت‌های مشخص</h4>
<ul>
<li><b>صفر کردن</b> بیت‌ها با <code>AND</code>: در ماسک، بیت‌هایی که می‌خواهیم صفر شوند 0 و بقیه 1. (<code>AND AX,0FFDFh</code> بیت 5 را صفر می‌کند.)</li>
<li><b>یک کردن</b> بیت‌ها با <code>OR</code>: بیت‌هایی که می‌خواهیم 1 شوند در ماسک 1 و بقیه 0. (<code>OR AX,8</code> بیت 3 را یک می‌کند.)</li>
<li><b>معکوس کردن</b> بیت‌ها با <code>XOR</code>: بیت‌های هدف در ماسک 1 و بقیه 0.</li>
</ul>""")

    b.append("<h3>شیفت و چرخش</h3>")
    b.append(table(["دستور", "عمل", "ورودی جدید", "CF"], [
        ["<code>SHL / SAL d, n</code>", "شیفت منطقی/حسابی به چپ (ضرب در 2^n)", "0 از راست", "آخرین بیت خروجی از چپ"],
        ["<code>SHR d, n</code>", "شیفت منطقی به راست (تقسیم بدون علامت بر 2^n)", "0 از چپ", "آخرین بیت خروجی از راست"],
        ["<code>SAR d, n</code>", "شیفت حسابی به راست (تقسیم علامت‌دار)", "کپی بیت علامت", "آخرین بیت خروجی از راست"],
        ["<code>ROL d, n</code>", "چرخش به چپ", "بیت خارج‌شده از چپ وارد راست می‌شود", "آخرین بیت پرارزش"],
        ["<code>ROR d, n</code>", "چرخش به راست", "بیت خارج‌شده از راست وارد چپ می‌شود", "کم‌ارزش‌ترین بیت"],
        ["<code>RCL d, n</code>", "چرخش به چپ از طریق CF", "CF از راست وارد می‌شود", "بیت خارج‌شده"],
        ["<code>RCR d, n</code>", "چرخش به راست از طریق CF", "CF از چپ وارد می‌شود", "بیت خارج‌شده"]]))
    b.append(box("warn", """تعداد شیفت/چرخش یا <code>1</code> است یا ثبات <code>CL</code>؛ نوشتن عددی بزرگ‌تر از 1 مستقیم در دستور
در 8086 مجاز نیست. پس برای چند شیفت: <code>mov CL,3</code> سپس <code>shl AX,CL</code>."""))

    b.append("<h3>پرش‌ها</h3>")
    b.append("""<p><code>JMP label</code> پرش بدون شرط است (<code>IP</code> را عوض می‌کند). پرش شرطی فقط به برچسب‌های «کوتاه»
(Short: بین −128 و +127 بایت) می‌پرد. برای پرش دورتر باید معکوسِ شرط را همراه با <code>JMP</code> به کار برد.
معمولاً ابتدا <code>CMP A, B</code> اجرا می‌شود و بلافاصله یک پرش شرطی می‌آید.</p>""")
    b.append("<h4>پرش‌های مقایسه‌ای: بدون علامت (Unsigned)</h4>")
    b.append(table(["پرش", "هم‌ارز", "شرط پرچم", "معنی (A با B در <code>CMP A,B</code>)"], [
        ["<code>JE</code>", "<code>JZ</code>", "ZF = 1", "برابر"],
        ["<code>JNE</code>", "<code>JNZ</code>", "ZF = 0", "نابرابر"],
        ["<code>JA</code>", "<code>JNBE</code>", "CF = 0 و ZF = 0", "A &gt; B"],
        ["<code>JAE</code>", "<code>JNB / JNC</code>", "CF = 0", "A ≥ B"],
        ["<code>JB</code>", "<code>JNAE / JC</code>", "CF = 1", "A &lt; B"],
        ["<code>JBE</code>", "<code>JNA</code>", "CF = 1 یا ZF = 1", "A ≤ B"]]))
    b.append("<h4>پرش‌های مقایسه‌ای: علامت‌دار (Signed)</h4>")
    b.append(table(["پرش", "هم‌ارز", "شرط پرچم", "معنی"], [
        ["<code>JE</code>", "<code>JZ</code>", "ZF = 1", "برابر"],
        ["<code>JNE</code>", "<code>JNZ</code>", "ZF = 0", "نابرابر"],
        ["<code>JG</code>", "<code>JNLE</code>", "ZF = 0 و SF = OF", "A &gt; B"],
        ["<code>JGE</code>", "<code>JNL</code>", "SF = OF", "A ≥ B"],
        ["<code>JL</code>", "<code>JNGE</code>", "SF ≠ OF", "A &lt; B"],
        ["<code>JLE</code>", "<code>JNG</code>", "ZF = 1 یا SF ≠ OF", "A ≤ B"]]))
    b.append("<h4>پرش بر اساس یک پرچم</h4>")
    b.append(table(["پرش", "شرط", "پرش", "شرط"], [
        ["<code>JC</code>", "CF = 1", "<code>JNC</code>", "CF = 0"],
        ["<code>JZ</code>", "ZF = 1", "<code>JNZ</code>", "ZF = 0"],
        ["<code>JS</code>", "SF = 1", "<code>JNS</code>", "SF = 0"],
        ["<code>JO</code>", "OF = 1", "<code>JNO</code>", "OF = 0"],
        ["<code>JP / JPE</code>", "PF = 1", "<code>JNP / JPO</code>", "PF = 0"]]))
    b.append(box("tip", """<b>قاعده‌ی طلایی:</b> برای مقایسه‌ی بدون علامت از <code>A/B</code> (Above/Below) و برای علامت‌دار از
<code>G/L</code> (Greater/Less) استفاده کنید؛ <code>JE/JNE</code> برای هر دو یکی است و فقط <code>ZF</code> را می‌بیند.
یک <code>CMP</code> پرچم‌های هر دو تفسیر را می‌سازد."""))

    b.append("<h4>حلقه‌ها و پرش مبتنی بر CX</h4>")
    b.append(table(["دستور", "عمل"], [
        ["<code>LOOP label</code>", "<code>CX = CX − 1</code> ؛ اگر <code>CX ≠ 0</code> به label بپر. (پرچم‌ها عوض نمی‌شوند.)"],
        ["<code>LOOPE / LOOPZ</code>", "<code>CX = CX − 1</code> ؛ اگر <code>CX ≠ 0</code> و <code>ZF = 1</code> بپر."],
        ["<code>LOOPNE / LOOPNZ</code>", "<code>CX = CX − 1</code> ؛ اگر <code>CX ≠ 0</code> و <code>ZF = 0</code> بپر."],
        ["<code>JCXZ label</code>", "اگر <code>CX = 0</code> بپر. (برای جلوگیری از اجرای 65536 باره‌ی حلقه وقتی CX از اول صفر است.)"]]))
    b.append(box("warn", """<code>LOOP</code> اول <code>CX</code> را کم می‌کند و بعد بررسی می‌کند. پس اگر <code>CX = 0</code> وارد حلقه شویم،
کم‌شدن آن به <code>FFFFh</code> می‌رسد و حلقه <b>65536 بار</b> اجرا می‌شود؛ برای این حالت از <code>JCXZ</code> کمک بگیرید."""))

    b.append("<h3>دستورهای کنترل پرچم و پردازنده</h3>")
    b.append(table(["دستور", "عمل", "دستور", "عمل"], [
        ["<code>CLC</code>", "CF = 0", "<code>STC</code>", "CF = 1"],
        ["<code>CMC</code>", "CF = NOT CF", "<code>CLD / STD</code>", "DF = 0 / DF = 1"],
        ["<code>CLI / STI</code>", "IF = 0 / IF = 1", "<code>HLT</code>", "توقف پردازنده تا وقفه یا ریست"],
        ["<code>NOP</code>", "بدون عمل", "<code>RET</code>", "بازگشت از زیربرنامه (IP از پشته)"]]))
    return "".join(b)
