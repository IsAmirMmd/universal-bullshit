# گزارش درس طراحی زبان‌های برنامه‌نویسی: زبان Racket

> تاریخ مشاهده‌ی داده‌های وابسته به زمان: ۱۸ دسامبر ۲۰۲۶ (۲۷ آذر ۱۴۰۵). هر عددی که در این گزارش به محبوبیت یا نسخه‌ی زبان مربوط است، در همین تاریخ بررسی شده یا صراحتاً با عبارت «بررسی شود» علامت خورده است.

---

## ۱. معرفی کلی زبان

زبان Racket زبانی چندمنظوره از خانواده‌ی Lisp و نوادگان مستقیم Scheme است، اما هدف اعلام‌شده‌ی خودش از یک «زبان» معمولی فراتر می‌رود: طراحان آن را بستری برای ساختن زبان‌های برنامه‌نویسی تازه معرفی می‌کنند (Felleisen و همکاران، ۲۰۱۸). به همین دلیل در متون رسمی Racket را «زبانِ ساخت زبان» (language-oriented programming) می‌نامند. زبان پیش‌فرض (`#lang racket`) فقط یکی از ده‌ها زبانی است که روی همین بستر ساخته شده‌اند.

| ویژگی | مقدار |
|---|---|
| نام | Racket (تا ۲۰۱۰: PLT Scheme) |
| طراحان اصلی | ماتیاس فِلایزن، رابرت بروس فیندلر، متیو فلت، شریرام کریشنامورتی |
| سازمان پشتیبان | گروه PLT و بنیاد Racket (Racket Foundation) |
| آغاز پروژه | میانه‌ی دهه‌ی ۱۹۹۰ |
| تغییر نام به Racket | ۲۰۱۰ (نسخه‌ی ۵٫۰) |
| آخرین نسخه‌ی پایدار | ۹٫۳ (انتشار ۱۳ اوت ۲۰۲۶) |
| پارادایم‌ها | تابعی، دستوری، شی‌گرا (کلاس‌محور)، ماژولار، ماکرو-محور |
| پیاده‌سازی پیش‌فرض | Racket CS (روی Chez Scheme) |

دو نکته درباره‌ی ردیف‌های جدول لازم است. نخست، در صورت مسئله سال معرفی ۱۹۹۴ آمده است، اما منابع رسمی و ویکی‌پدیا نخستین انتشار را ۱۹۹۵ می‌دانند و خود طراحان از «میانه‌ی دهه‌ی نود» سخن می‌گویند. من در گزارش از عبارت «۱۹۹۵» استفاده می‌کنم و اختلاف را در پیوست توضیح داده‌ام. دوم، نسخه‌ی ۸٫۱۴ که در راهنمای تکلیف آمده بود دیگر آخرین نسخه نیست. مجموعه‌ی نسخه‌های ۹ از نوامبر ۲۰۲۵ آغاز شد (۹٫۰ در ۲۲ نوامبر ۲۰۲۵، ۹٫۱ در ۲۳ فوریه ۲۰۲۶، ۹٫۲ در ۲۷ مه ۲۰۲۶) و آخرین نسخه‌ی پایدار در تاریخ مشاهده ۹٫۳ است.

درباره‌ی نوع پیاده‌سازی، عبارت «مفسر + JIT به bytecode» برای Racket امروزی دقیق نیست. Racket BC (پیاده‌سازی قدیمی) واقعاً bytecode و JIT داشت. اما Racket CS که از نسخه‌ی ۸٫۰ (۲۰۲۱) پیش‌فرض شد، هر ماژول را با کامپایلر Chez Scheme به کد ماشین ترجمه می‌کند و فقط در حالت‌های خاص (مثل `eval` پویا یا ماژول‌های بسیار بزرگ) به مفسر می‌افتد (Flatt و همکاران، ۲۰۱۹). یعنی Racket امروز یک زبان کامپایل‌شده با فاز اجرای پویا است، نه صرفاً مفسر.

---

## ۲. وب‌سایت و منابع

- وب‌سایت رسمی: <https://racket-lang.org>
- مستندات: <https://docs.racket-lang.org> که شامل «راهنما» (Racket Guide، آموزشی) و «مرجع» (Racket Reference، دقیق و کامل) است. این دو سند نقش‌های متفاوتی دارند: راهنما برای یادگیری مفهوم است و مرجع برای مشخص‌کردن معنای دقیق هر فرم.
- مدیر بسته: دستور `raco pkg install <نام>` و مخزن <https://pkgs.racket-lang.org>. خود این مخزن با Racket نوشته شده است.
- مخزن سورس: <https://github.com/racket/racket>
- منابع آموزشی: کتاب «How to Design Programs» (HtDP، فلایزن و همکاران، انتشارات MIT) که برنامه‌نویسی را با «دستور طراحی» (design recipe) آموزش می‌دهد؛ «Realm of Racket» (انتشارات No Starch، ۲۰۱۳) که با ساخت بازی پیش می‌رود؛ و «Beautiful Racket» نوشته‌ی متیو باترِیک برای ساخت زبان‌های کوچک.

---

## ۳. تاریخچه و خانواده‌ی زبان

### ۳٫۱. از PLT Scheme تا Racket

گروه PLT در سال ۱۹۹۵ حول فلایزن شکل گرفت و هدفش آموزش برنامه‌نویسی بود. پیاده‌سازی نخست، MzScheme، مفسری برای Scheme بود و محیط آموزشی همراهش DrScheme نام داشت. مشکل این بود که دانشجوی مبتدی با زبان کامل Scheme روبه‌رو می‌شد و پیام‌های خطا برای او بی‌معنا بودند. راه‌حل گروه این بود که زبان را به «سطح‌ها»ی آموزشی تقسیم کنند (Beginning Student، Intermediate Student و ...). همین نیاز آموزشی بذر ایده‌ی «چند زبان در یک سیستم» بود که بعدها `#lang` شد.

در ۲۰۱۰ نام زبان به Racket و نام محیط به DrRacket تغییر کرد. دلیل رسمی این بود که پروژه از Scheme (طبق استانداردهای RnRS) فاصله گرفته بود و ادامه‌ی استفاده از «Scheme» در نام، انتظارهای نادرستی می‌ساخت. تفاوت‌های بنیادی: ماژول‌ها و ماکروهای پیشرفته، ساختارهای تغییرناپذیر پیش‌فرض، سیستم کلاس، قرارداد و زبان‌های سفارشی.

### ۳٫۲. تأثیرپذیری و تأثیرگذاری

- **تأثیرگرفته از:** Scheme و Lisp (نحو و ماکرو)، Eiffel (ایده‌ی طراحی بر مبنای قرارداد که به سیستم Contracts انجامید)، و Java/CLOS و Smalltalk (در طراحی سیستم کلاس). مورد Java در `racket/class` کمتر مستقیم است و در ایده‌ی `interface` دیده می‌شود.
- **تأثیرگذار بر:** Typed Racket (نخستین سیستم نوع تدریجی در مقیاس صنعتی روی زبانی با ماکرو)، پروژه‌ی Rhombus (نحو غیرپرانتزی روی همان زیرساخت)، Pyret (زبان آموزشی کریشنامورتی)، پژوهش‌های «نوع تدریجی» (gradual typing) و «ساخت زبان با ماکرو» در زبان‌هایی مثل Scala و Rust (در سطح ایده، نه کد). ادعای «تأثیر Racket بر ماکروهای Clojure» که در صورت مسئله آمده، منبع قابل استنادی ندارد؛ Clojure ماکروهایش را از Common Lisp گرفته و ماکروی hygienic ندارد. آن را در گزارش نیاورده‌ام.

### ۳٫۳. نسخه‌های مهم

| سال | رویداد |
|---|---|
| ۱۹۹۵ | آغاز PLT Scheme و DrScheme |
| ۲۰۰۲ | مقاله‌ی Contracts برای توابع مرتبه‌بالا (Findler و Felleisen) |
| ۲۰۰۸ | Typed Scheme (بعدها Typed Racket) و ماژول‌های نسخه‌ی ۴ |
| ۲۰۱۰ | تغییر نام به Racket 5.0 و DrRacket |
| ۲۰۱۶ | مدل «مجموعه‌های دامنه» (sets of scopes) برای ماکرو توسط فلت |
| ۲۰۱۸ | نسخه‌ی آزمایشی Racket CS (پشت Chez Scheme) |
| ۲۰۲۱ | Racket 8.0 و پیش‌فرض‌شدن Racket CS |
| ۲۰۲۵ تا ۲۰۲۶ | نسخه‌های ۹٫۰ تا ۹٫۳ |

صورت مسئله مدعی بود DrRacket در ۲۰۰۴ معرفی شد. دقیق‌تر این است که DrScheme از دهه‌ی نود وجود داشت و در ۲۰۱۰ به DrRacket تغییر نام داد.

### ۳٫۴. `#lang` به‌عنوان تغییر طراحی

سامانه‌ی `#lang` را فقط یک خط اول فایل ندانیم. تا پیش از آن، «زبان یک برنامه» ویژگی پیاده‌ساز بود. با `#lang` زبان به‌صورت صریح، در خود فایل و از طریق ماژول مشخص می‌شود. یعنی هر فایل `.rkt` بیان می‌کند با کدام reader و کدام expander خوانده شود. این تصمیم تغییر کوچکی در نحو و تغییر بزرگی در مدل است: «زبان» یک کتابخانه‌ی معمولی می‌شود که کسی می‌تواند بنویسد و منتشر کند. تفصیل این ویژگی در بخش ۳۱ آمده است.

---

## ۴. اهداف طراحی

۱. **خوانایی و یکنواختی نحو.** نحو S-expression (عبارت‌های پرانتزی) هر برنامه را به یک ساختار درختی بدون ابهام تبدیل می‌کند. هزینه‌ی این انتخاب شروع منحنی یادگیری است، اما سود آن برای ماکروها بزرگ است: برنامه‌ای که خودش داده‌ی ساخت‌یافته است را می‌توان با برنامه دیگری تبدیل کرد (homoiconicity).

۲. **قابلیت حمل.** ماژول‌های کامپایل‌شده‌ی Racket روی Windows، macOS و Linux و چند معماری اجرا می‌شوند و بسته‌بندی (`raco exe`, `raco distribute`) برنامه را با runtime توزیع می‌کند. در Racket BC بخشی از این قابلیت از bytecode می‌آمد؛ در Racket CS از backendهای Chez برای هر معماری.

۳. **توسعه‌پذیری.** ماکروها و `#lang` به کاربر اجازه می‌دهند ساختارهای زبانی تازه تعریف کند، بدون دستکاری کامپایلر. بخش بزرگی از خود زبان (مثلاً `for`، `match` و `class`) به همین شکل، به‌عنوان کتابخانه، ساخته شده است.

۴. **آموزش.** HtDP، سطوح آموزشی زبان، `big-bang` و `2htdp/image` برای تدریس طراحی برنامه ساخته شد. پروژه‌ی Bootstrap نیز بر پایه‌ی آن‌ها جبر را در مدرسه آموزش می‌دهد.

۵. **امنیت و تفکیک.** سه ساز و کار وجود دارد: `custodian` برای مدیریت و آزادسازی منابع (تردها، پورت‌ها) به‌صورت گروهی؛ `sandbox` برای اجرای کد غیرقابل اعتماد با محدودیت حافظه و زمان؛ و Contracts برای مرزبندی ماژول‌ها. باید دقت کرد که sandbox در Racket مرز امنیتی سطح سیستم‌عامل نیست و برای کد کاملاً خصمانه کافی نیست.

---

## ۵. حوزه‌های کاربرد

اکوسیستم Racket کوچک است و برای برخی حوزه‌ها نمونه‌ی صنعتی قابل‌استنادی پیدا نکردم. در جدول زیر هر جا چنین شد، صریحاً نوشته‌ام.

| حوزه | وضعیت | نمونه‌ی واقعی |
|---|---|---|
| توسعه‌ی وب | قابل استفاده | `web-server` استاندارد Racket؛ سرور بسته‌های pkgs.racket-lang.org؛ ابزار انتشار Pollen که کتاب «Practical Typography» با آن ساخته شده است |
| برنامه‌نویسی سیستمی | محدود | DrRacket، `raco` و سامانه‌ی ساخت مستندات Scribble همه با Racket نوشته شده‌اند؛ `ffi/unsafe` برای فراخوانی C |
| موبایل | ضعیف | پشتیبانی رسمی ندارد. دسترسی از راه‌های جامعه‌محور است. بررسی شود |
| علم داده | متوسط | کتابخانه‌های `math`، `plot` و بسته‌ی `data-frame` |
| هوش مصنوعی | پژوهشی | Rosette (دانشگاه واشنگتن) برای ترکیب برنامه و راستی‌آزمایی؛ بخش بزرگی از کارهای مفسر مبتنی بر ماکرو |
| سیستم‌های نهفته | بسیار محدود | Racket بر زمان‌اجرای سنگین (GC، thread) استوار است. نزدیک‌ترین کاربرد: Serval و Jitterbug (راستی‌آزمایی JITهای eBPF و مانیتورهای سیستم‌عامل) که با Rosette نوشته شده‌اند |
| بازی‌سازی | آموزشی | `2htdp/universe` و `racket/draw`؛ بازی‌های کتاب Realm of Racket |
| سیستم‌های توزیع‌شده | موجود | کتابخانه‌ی `racket/place/distributed` برای اجرا روی چند گره |
| ابر (Cloud) | محدود | تصویر رسمی Docker با نام `racket/racket` برای اجرا در کانتینر؛ نمونه‌ی صنعتی مهمی نیافتم |
| بلاک‌چین | نمونه‌ی شاخص ندارد | پروژه‌های جامعه‌محور پراکنده‌اند. بررسی شود |

نتیجه: Racket در زبان‌شناسی محاسباتی، آموزش و پژوهش (ساخت زبان، راستی‌آزمایی، نوع تدریجی) قوی است و در بازار عمومی توسعه‌ی نرم‌افزار حضور اندکی دارد.

---

## ۶. محبوبیت و وضعیت

- **شاخص TIOBE:** نتوانستم صفحه‌ی شاخص را بخوانم و جست‌وجوی وب هم رتبه‌ی دقیق Racket را نشان نداد. در گزارش دسامبر ۲۰۲۶ ده زبان برتر Python، C، Java، C++، C#، JavaScript، R، SQL، Rust و PHP بودند و Racket نبود. رتبه‌ی دقیق: **بررسی شود** (<https://www.tiobe.com/tiobe-index/>). حدس ۴۵ تا ۶۰ در صورت مسئله را بدون راستی‌آزمایی نمی‌پذیرم.
- **مخزن GitHub:** مخزن `racket/racket` در ۱۸ دسامبر ۲۰۲۶ دارای ۵٬۲۴۳ ستاره و ۷۱۲ fork بود (خروجی API گیت‌هاب). عدد ۱۰ هزار ستاره که در صورت مسئله آمده بود صحیح نیست. آخرین push همان روز ثبت شده، یعنی توسعه فعال است.
- **پرسش‌وپاسخ Stack Overflow:** برچسب `[racket]` وجود دارد و پرسش‌های جدید با شتاب کم مطرح می‌شوند. تعداد دقیق پرسش‌ها: بررسی شود.
- **جامعه:** هسته‌ی کاربران را اعضای پژوهشی (دانشگاه Northeastern، Indiana، Utah و Brown) و مدرسان HtDP تشکیل می‌دهند. ارتباط روزمره از طریق Discourse رسمی، Discord و فهرست‌های پستی انجام می‌شود. کنفرانس سالانه‌ی RacketCon و رویداد «Racket School» نیز برگزار می‌شود.

محبوبیت پایین، به‌خودی‌خود ضعف فنی نیست. Racket از ابتدا برای نیازهای آموزش و پژوهش طراحی شد و بازار انبوه را هدف نگرفت.

---

## ۷. قوانین نام‌گذاری

### ۷٫۱. قواعد فنی

شناسه (identifier) در Racket بسیار آزاد است: تقریباً هر دنباله‌ای از نویسه‌ها که شبیه عدد نباشد و شامل نویسه‌های جداکننده نباشد. نویسه‌هایی که نمی‌توانند در شناسه بیایند عبارت‌اند از فاصله، پرانتزها و آکولادها و کروشه‌ها، `"`، `,`، `'`، `` ` ``، `;` و `|` و `\` و `#` در آغاز. بنابراین `list->vector`، `set-box!`، `a+b` و `<=?` شناسه‌های معتبرند.

زبان به حروف حساس است: `'Abc` و `'abc` دو نماد متفاوت‌اند. Unicode پشتیبانی می‌شود و حتی `λ` و `π` شناسه‌اند.

### ۷٫۲. کلمه‌ی رزروشده: وجود ندارد

برخلاف زبان‌هایی مثل Java، در Racket کلمه‌ی رزروشده‌ی واقعی وجود ندارد. `define`، `lambda`، `if`، `cond`، `match`، `struct` و `class` فقط شناسه‌هایی هستند که در `#lang racket` به فرم‌های نحوی (syntactic forms) متصل شده‌اند. می‌توان آن‌ها را سایه‌زد (shadow) کرد و حتی در `#lang` دیگری معنایشان را عوض کرد. این رفتار نتیجه‌ی مستقیم هدف توسعه‌پذیری است: اگر `if` کلمه‌ی رزروشده بود، زبان‌های سفارشی نمی‌توانستند رفتارش را تغییر دهند.

### ۷٫۳. قراردادها

| الگو | معنی | مثال |
|---|---|---|
| kebab-case | نام‌های چندکلمه‌ای | `string-append`, `hash-ref` |
| پسوند `?` | گزاره (predicate) | `null?`, `even?` |
| پسوند `!` | تغییر حالت (mutation) | `set-box!`, `vector-set!` |
| `->` | تبدیل نوع | `string->number`, `list->vector` |
| `/` | یک فرم تخصصی از فرم کلی‌تر | `for/list`, `let/ec`, `define/contract` |
| `*` | نسخه‌ی متفاوت یا ترتیبی | `let*`, `for*` |
| `%` پایانی | کلاس | `animal%` |
| `<%>` | رابط | `shape<%>` |
| `/c` | قرارداد | `listof`, `or/c`, `string-len/c` |

```racket
#lang racket

(define π 3.14159)                       ; Unicode مجاز است
(define (positive-even? n)               ; kebab-case + گزاره
  (and (positive? n) (even? n)))
(define counter (box 0))
(set-box! counter 5)                     ; پسوند ! یعنی تغییر
(define (string->shout s) (string-append (string-upcase s) "!"))
(string->shout "racket")                 ; => "RACKET!"
(eq? 'Abc 'abc)                          ; => #f  (حساس به حروف)
(define |hello world| 42)                ; شناسه با فاصله، به کمک | |
|hello world|                            ; => 42
```

---

## ۸. Binding

### ۸٫۱. Static (lexical) binding

در Racket پیش‌فرض، هر متغیر به اتصالی در نزدیک‌ترین محدوده‌ی نحوی پیرامونش گره می‌خورد. تعیین این‌که هر شناسه به کدام اتصال اشاره می‌کند در زمان کامپایل (در فاز expansion) انجام می‌شود، نه در زمان اجرا. فرم‌های `let`، `lambda` و `define` همگی چنین اتصالی می‌سازند.

```racket
(define x 10)
(define (show) x)                        ; x به x سطح ماژول گره خورده
(let ([x 99]) (show))                    ; => 10  (نه 99؛ binding ایستا)
```

### ۸٫۲. Dynamic binding با `parameterize`

اتصال پویا در Racket صریح و محدود است: فقط از طریق «پارامتر» (parameter) ساخته‌شده با `make-parameter`. مقدار پارامتر از طریق مجموعه‌ی علامت‌های پیوستار (continuation marks) نگهداری می‌شود، پس به رفتار thread و استثنا نیز درست پاسخ می‌دهد.

```racket
(define current-user (make-parameter "guest"))
(define (greet) (string-append "hi " (current-user)))

(greet)                                         ; => "hi guest"
(parameterize ([current-user "ali"]) (greet))   ; => "hi ali"
(greet)                                         ; => "hi guest"
```

### ۸٫۳. صریح یا ضمنی

اتصال متغیر در Racket صریح است: هر شناسه باید با `define`، `let`، پارامتر تابع و مانند آن معرفی شود. فقط ماکروها اتصال ضمنی می‌سازند (مثل `it` در anaphoric macroها)، و hygiene آن‌ها را به‌صورت پیش‌فرض ممنوع می‌کند مگر بخواهید `datum->syntax` به‌کار ببرید.

### ۸٫۴. زمان binding

| نوع | زمان تعیین |
|---|---|
| lexical (`let`, `lambda`) | کامپایل (expansion) |
| متغیر سطح ماژول | کامپایل برای مرجع، اجرا برای مقدار |
| `parameterize` | اجرا |

---

## ۹. سیستم نوع‌دهی

**Static یا Dynamic.** Racket پیش‌فرض dynamic است: نوع به مقدار تعلق دارد و هنگام اجرا بررسی می‌شود. سیستم Typed Racket (`#lang typed/racket`) لایه‌ی نوع ایستا را اضافه می‌کند که سازگار با کد بدون نوع است (نوع تدریجی).

**Strong یا Weak.** قوی است. Racket هیچ تبدیل ضمنی بین نوع‌های نامرتبط انجام نمی‌دهد.

```racket
#lang racket
(+ 1 "2")
;; خطای اجرا: +: contract violation
;;   expected: number?
;;   given: "2"
(string-append "a" 1)    ; خطای قرارداد، نه تبدیل ضمنی
```

**Explicit یا Implicit.** در Racket عادی هیچ حاشیه‌نویسی نوع لازم نیست. در Typed Racket توابع سطح بالا حاشیه‌نویسی می‌خواهند و متغیرهای محلی استنتاج می‌شوند.

```racket
#lang typed/racket

(: add (-> Integer Integer Integer))
(define (add a b) (+ a b))

(define n 10)                  ; نوع استنتاج‌شده: یک زیرنوع Integer
(define xs (list 1 2 3))       ; (Listof Positive-Byte)

;; چندریختی پارامتری
(: first-or (All (A) (-> (Listof A) A A)))
(define (first-or lst default)
  (if (null? lst) default (car lst)))

;; نوع اجتماعی (union) و تغییر نوع با گزاره (occurrence typing)
(: describe (-> (U Integer String) String))
(define (describe v)
  (if (string? v)
      (string-append "str:" v)        ; اینجا v از نوع String است
      (number->string v)))            ; اینجا v از نوع Integer است
```

ویژگی متمایز Typed Racket «occurrence typing» است: بررسی `string?` در شاخه‌ی `if` نوع `v` را خودکار تنگ می‌کند. این مدل را طراحان برای تطبیق سیستم نوع با الگوهای واقعی برنامه‌نویسی Scheme (که با گزاره‌ها شاخه می‌زنند) ساختند. استنتاج در Typed Racket محلی است؛ یعنی از تعریف‌های سطح بالا نوع «کامل» استخراج نمی‌شود و حاشیه‌نویسی لازم است. این برخلاف استنتاج سراسری Hindley-Milner در OCaml یا Haskell است.

---

## ۱۰. Scope

Scope ایستا (lexical) پیش‌فرض است و scope پویا فقط از راه پارامترها وجود دارد (بخش ۸).

| سطح | فرم |
|---|---|
| محلی/بلوک | `let`, `let*`, `letrec`, `let-values` |
| سراسری (سطح ماژول) | `define` در بدنه‌ی ماژول |
| ماژول | `module`, `#lang` |
| تابع | پارامترهای `lambda` |

```racket
(define x 10)

(let ([x 1] [y x])        ; y در همین let به x بیرونی نگاه می‌کند
  (list x y))             ; => '(1 10)

(let* ([x 1] [y x])       ; let* ترتیبی است
  (list x y))             ; => '(1 1)

(letrec ([ev? (λ (n) (if (zero? n) #t (od? (sub1 n))))]
         [od? (λ (n) (if (zero? n) #f (ev? (sub1 n))))])
  (ev? 10))               ; => #t  (بازگشت متقابل فقط با letrec)
```

**سایه‌زنی (shadowing).** هر اتصال داخلی نام یک اتصال بیرونی را می‌پوشاند و فقط در محدوده‌ی خودش اثر دارد. مثال قبل `x` را درون `let` سایه زد، ولی `x` بیرونی دست‌نخورده ماند.

**طول عمر.** اتصال لغوی در Racket با طول عمر متغیر یکی نیست. متغیر تا زمانی که چیزی (مثل closure) به آن اشاره می‌کند زنده می‌ماند، حتی اگر بلوک تعریف‌کننده‌اش تمام شده باشد. این پایه‌ی closure (بخش ۲۴) است.

**ماژول.** بدنه‌ی هر ماژول یک محدوده‌ی جداست. تعریف‌ها فقط با `provide` بیرون می‌روند.

---

## ۱۱. رشته‌ها

رشته‌ها دنباله‌ای از «نویسه‌های Unicode» (scalar value) هستند، نه بایت. طول `"سلام"` برابر ۴ است. رشته‌های لفظی تغییرناپذیرند؛ رشته‌های ساخته‌شده با `make-string` یا `string-copy` تغییرپذیرند.

```racket
#lang racket

(define name "Sara")
(define age 30)

;; درون‌یابی: format با ~a (نمایش) و ~s (نوشتن با گیومه)
(format "Hello, ~a! You are ~a." name age)    ; => "Hello, Sara! You are 30."
(format "~s" "hi")                            ; => "\"hi\""

;; عملیات پایه
(string-append "ab" "cd")                     ; => "abcd"
(substring "racket" 0 4)                      ; => "rack"
(string-upcase "abc")                         ; => "ABC"
(string-length "سلام")                        ; => 4
(string-split "a,b,c" ",")                    ; => '("a" "b" "c")
(string-join '("a" "b" "c") "-")              ; => "a-b-c"
(string-replace "banana" "an" "AN")           ; => "bANANa"
(string-contains? "racket" "ack")             ; => #t

;; Unicode
(char->integer #\λ)                           ; => 955
(string-normalize-nfc "é")              ; ترکیب e و تاکیدی، یک نویسه
```

در Racket درون‌یابی رشته‌ی داخلی وجود ندارد (چیزی شبیه f-string در Python). `format` تابعی معمولی با زبان قالب جداگانه است. اگر درون‌یابی نحوی لازم باشد، `#lang at-exp` با نشانه‌ی `@` یا کتابخانه‌ی `scribble/text` آن را فراهم می‌کند. این نیز نمونه‌ای از همان فلسفه است: درون‌یابی «ویژگی زبان» نیست و با `#lang` اضافه می‌شود.

---

## ۱۲. Enumeration

Racket نوع `enum` ندارد. کتابخانه‌ی `racket/enum` در مستندات اصلی نیافتم و وجودش بررسی شود؛ آنچه پیدا کردم کتابخانه‌ی `data/enumerate` است که کار دیگری می‌کند (شمارش ساختارهای داده برای تولید آزمون). معادل‌های رایج سه‌تا هستند.

**۱. نماد (symbol):** مقادیر بسیار سبک و مقایسه‌شونده با `eq?` در زمان ثابت.

```racket
(define colors '(red green blue))

(define (color->hex c)
  (match c
    ['red   "#f00"]
    ['green "#0f0"]
    ['blue  "#00f"]))

(color->hex 'green)                          ; => "#0f0"

;; ترتیب عددی (ordinal)
(for ([c (in-list colors)] [i (in-naturals)])
  (printf "~a = ~a\n" c i))
```

**۲. قرارداد برای محدودکردن مقادیر:**

```racket
(define color/c (or/c 'red 'green 'blue))
(define/contract (paint c) (-> color/c string?)
  (symbol->string c))
(paint 'red)       ; => "red"
(paint 'pink)      ; خطای قرارداد، با blame روی فراخواننده
```

**۳. نوع اجتماعی در Typed Racket:** `(define-type Color (U 'red 'green 'blue))` که مقادیر مجاز را در زمان کامپایل محدود می‌کند.

ضعف معادل نمادی: کامپایلر در Racket معمولی کامل‌بودن `match` را بررسی نمی‌کند و افزودن مقدار تازه به enum بدون هشدار شاخه‌ی ازدست‌رفته می‌سازد. Typed Racket این خطر را کم می‌کند.

---

## ۱۳. آرایه‌ها و Collections

```racket
#lang racket
(require racket/set math/array)
```

**List** (لیست پیوندی تغییرناپذیر). دسترسی به عنصر `n`ام از مرتبه‌ی O(n) است.

```racket
(define xs (list 1 2 3))
(cons 0 xs)                  ; => '(0 1 2 3)  (xs تغییر نمی‌کند)
(map add1 xs)                ; => '(2 3 4)
(list-ref xs 2)              ; => 3
```

**Vector** (آرایه‌ی با اندازه‌ی ثابت و دسترسی O(1)). تغییرپذیر.

```racket
(define v (vector 10 20 30))
(vector-ref v 1)             ; => 20
(vector-set! v 1 99)
v                            ; => '#(10 99 30)
(make-vector 3 0)            ; => '#(0 0 0)
```

**Hash** (جدول درهم‌ریخته). هر دو نسخه‌ی تغییرناپذیر (پیش‌فرض با `hash`) و تغییرپذیر (`make-hash`) وجود دارد.

```racket
(define h (hash 'a 1 'b 2))           ; تغییرناپذیر
(hash-ref h 'a)                       ; => 1
(hash-ref h 'z 0)                     ; => 0 (مقدار پیش‌فرض)
(define h2 (hash-set h 'c 3))         ; نسخه‌ی جدید؛ h همان است

(define m (make-hash))                ; تغییرپذیر
(hash-set! m "x" 10)
(hash-ref m "x")                      ; => 10
```

**Set**

```racket
(define s (set 1 2 3))
(set-member? s 2)                     ; => #t
(set-add s 4)                         ; مجموعه‌ی جدید
(set-union s (set 3 4))               ; => (set 1 2 3 4)
```

**Struct** (رکورد ساده‌ی نام‌دار)

```racket
(struct point (x y) #:transparent)
(define p (point 1 2))
(point-x p)                           ; => 1
(equal? p (point 1 2))                ; => #t  (به‌کمک #:transparent)
```

**Array** (چندبعدی). از کتابخانه‌ی `math/array` (در توزیع کامل، نه توزیع کمینه).

```racket
(define a (array #[#[1 2] #[3 4]]))
(array-ref a #(1 0))                  ; => 3
(array-shape a)                       ; => '#(2 2)
```

---

## ۱۴. Memory Model و Pointer/Reference

### ۱۴٫۱. ارجاع و مقدار

Racket اشاره‌گر خام ندارد. هر مقدار «مرجع» به یک شیء روی heap است، مگر اعداد کوچک (fixnum)، نویسه‌ها و مقادیر بولی که مستقیم نمایش داده می‌شوند. تفاوت اصلی در تغییرپذیری (mutability) است نه ارجاع.

```racket
(define v1 (vector 1 2))
(define v2 v1)                        ; هر دو به یک شیء اشاره می‌کنند
(vector-set! v2 0 99)
v1                                    ; => '#(99 2)
(eq? v1 v2)                           ; => #t   (یک شیء)
(equal? (vector 1 2) (vector 1 2))    ; => #t   (محتوا یکی)
(eq? (vector 1 2) (vector 1 2))       ; => #f   (دو شیء)

(define b (box 1))                    ; box: «سلول» تغییرپذیر صریح
(set-box! b 2)
(unbox b)                             ; => 2
```

سه ملاک تساوی داریم: `eq?` (هویت)، `eqv?` (هویت به‌علاوه‌ی تساوی عددی) و `equal?` (ساختاری).

### ۱۴٫۲. مدیریت حافظه

حافظه با Garbage Collector خودکار مدیریت می‌شود. این‌که کدام GC به‌کار می‌رود به پیاده‌سازی بستگی دارد:

- **Racket CS (پیش‌فرض):** GC نسلی (generational) و کپی‌کننده‌ی Chez Scheme.
- **Racket BC:** GC دقیق (precise) خودساز با نام «3m». Boehm GC فقط در نوع قدیمی‌تر و کنار گذاشته‌شده‌ی «CGC» بود. بنابراین ادعای «Boehm GC» در صورت مسئله برای Racket امروز صحیح نیست.

GC نسلی بر پایه‌ی «فرضیه‌ی نسلی» کار می‌کند: بیشتر اشیا زود می‌میرند، پس جمع‌آوری مکرر در نسل جوان ارزان‌تر از جمع‌آوری کل heap است. برای نظارت دستی می‌توان `(collect-garbage)` و `(current-memory-use)` را صدا زد.

مدیریت منابع غیرحافظه‌ای (فایل، پورت، thread) با `custodian` انجام می‌شود: وقتی custodian بسته شود، همه‌ی منابعی که زیر نظرش ساخته شده‌اند آزاد می‌شوند.

---

## ۱۵. عملگرها

در Racket «عملگر» وجود ندارد. `+` و `<` توابعی معمولی‌اند که به‌صورت پیشوندی فراخوانی می‌شوند، پس تقدم و شرکت‌پذیری معنا ندارد: ترتیب ارزیابی با پرانتزها صریح است.

```racket
(+ 1 2 3)                    ; => 6      (n-ary)
(- 10 3 2)                   ; => 5
(/ 1 3)                      ; => 1/3    (کسر دقیق، نه 0.333)
(exact->inexact (/ 1 3))     ; => 0.3333333333333333
(expt 2 100)                 ; => 1267650600228229401496703205376 (bignum)
(quotient 17 5)              ; => 3
(remainder 17 5)             ; => 2
(modulo -7 3)                ; => 2

;; مقایسه، زنجیره‌ای
(< 1 2 3 4)                  ; => #t
(= 1 1.0)                    ; => #t
(equal? "a" "a")             ; => #t

;; منطقی، short-circuit
(and #f (error "never"))     ; => #f   (شاخه‌ی دوم ارزیابی نمی‌شود)
(or 5 (error "never"))       ; => 5
(not #t)                     ; => #f

;; بیتی
(bitwise-and 12 10)          ; => 8
(bitwise-ior 12 10)          ; => 14
(bitwise-xor 12 10)          ; => 6
(arithmetic-shift 1 4)       ; => 16
```

`and` و `or` نه تابع، بلکه فرم نحوی‌اند، چون یک تابع همه‌ی آرگومان‌هایش را پیش از فراخوانی ارزیابی می‌کند و نمی‌تواند short-circuit باشد. انتساب نیز عملگر نیست و فرم `set!` است (بخش ۱۶).

نبود تقدم حذف کامل یک دسته خطا است: عبارت `1 + 2 * 3` در C با قاعده‌ی تقدم حل می‌شود، اما در Racket فقط `(+ 1 (* 2 3))` معنی دارد. هزینه‌ی آن خوانایی ریاضیاتی کمتر است. پروژه‌ی Rhombus دقیقاً برای رفع همین نقطه‌ضعف نحو infix را روی همان زیرساخت می‌سازد.

---

## ۱۶. عبارات و انتساب

در Racket عملاً هر فرمی «عبارت» است و مقدار تولید می‌کند. دستور (statement) به‌معنای جدا از عبارت تقریباً وجود ندارد. حتی `if` مقدار بر می‌گرداند:

```racket
(define label (if (> 5 3) "big" "small"))     ; if خودش مقدار است

(define result
  (let ([a 2] [b 3])
    (* a b)))                                  ; let هم مقدار برمی‌گرداند
```

**اتصال با `let` و `define`** مقدار جدید می‌سازد و مقدار قبلی را تغییر نمی‌دهد. **تغییر** فقط با `set!` است:

```racket
(define x 1)
(set! x (add1 x))
x                                              ; => 2
```

فرم `set!` مقدار `#<void>` برمی‌گرداند و قرارداد نام‌گذاری `!` توجه خواننده را به آن جلب می‌کند. در Racket idiomatic، `set!` کم‌کاربرد است و ترجیح بر بازگشت، `for/fold` و ساختارهای تغییرناپذیر است.

فرم‌های `when` و `unless` شاخه‌ی دوم ندارند و برای اثرهای جانبی‌اند. `begin` چند عبارت را ترتیبی اجرا و مقدار آخری را برمی‌گرداند.

---

## ۱۷. ساختارهای کنترلی

```racket
#lang racket

;; if: همیشه دو شاخه دارد
(if (> 3 2) 'yes 'no)

;; cond: زنجیره‌ی شرط، با else
(define (sign n)
  (cond [(< n 0) 'negative]
        [(= n 0) 'zero]
        [else    'positive]))

;; case: مقایسه با equal? روی ثابت‌ها
(define (day-type d)
  (case d
    [(sat sun) 'weekend]
    [(mon tue wed thu fri) 'weekday]
    [else 'unknown]))

;; match: تطبیق الگو
(define (describe lst)
  (match lst
    ['()          "empty"]
    [(list a)     (format "one: ~a" a)]
    [(list a b ...) (format "head ~a, rest ~a" a b)]))

(describe '())            ; => "empty"
(describe '(1))           ; => "one: 1"
(describe '(1 2 3))       ; => "head 1, rest (2 3)"

(struct point (x y))
(match (point 3 4)
  [(point x y) #:when (> x 0) (+ x y)]     ; الگوی ساختار با شرط محافظ
  [_ 0])                                    ; => 7
```

`match` ابزار اصلی ساختارشکنی داده است. این فرم به‌صورت ماکرو پیاده شده و به کد شاخه‌بندی بهینه‌ی ساده‌تر گسترش پیدا می‌کند. در Racket هیچ دستور `switch` جداگانه یا `break` وجود ندارد، چون هر فرم مقدار خودش را برمی‌گرداند و شاخه‌ها «فرو نمی‌ریزند».

---

## ۱۸. حلقه‌ها

فرم `for` و خانواده‌اش «ترکیب‌های ترتیبی» (sequence comprehension) هستند. آنچه تکرار می‌شود یک «sequence» است که با تابع‌های `in-range`، `in-list`، `in-vector`، `in-hash`، `in-string` و مانند آن ساخته می‌شود. صراحت نوع sequence به کامپایلر اجازه می‌دهد حلقه را سریع و بدون تخصیص ببندد.

```racket
#lang racket

(for ([i (in-range 3)]) (displayln i))                 ; 0 1 2

(for/list ([x (in-list '(1 2 3))]) (* x x))            ; => '(1 4 9)

(for/hash ([k '(a b)] [v '(1 2)]) (values k v))        ; => '#hash((a . 1) (b . 2))

(for/sum ([i (in-range 1 101)]) i)                     ; => 5050

(for/fold ([acc 1]) ([i (in-range 1 6)]) (* acc i))    ; => 120  (فاکتوریل)

;; حلقه‌ی تودرتو و فیلتر
(for*/list ([x 3] [y 3] #:when (< x y)) (cons x y))    ; => '((0 . 1) (0 . 2) (1 . 2))

;; do: شکل کلاسیک
(do ([i 0 (add1 i)]) ((= i 3)) (displayln i))

;; بازگشت با named let (حلقه‌ی بازگشتی دمی)
(let loop ([i 0])
  (when (< i 3)
    (displayln i)
    (loop (add1 i))))
```

نکته‌ی طراحی مهم: Racket بهینه‌سازی «فراخوانی دمی» (tail call) را تضمین می‌کند. پس `loop` در `named let` برای ده میلیون تکرار هم سرریز پشته نمی‌دهد. بنابراین بازگشت دمی در Racket معادل حلقه است و بنیادی‌ترین ابزار تکرار به شمار می‌رود، و `for` روی همین ایده سوار شده است.

---

## ۱۹. توابع و متدها

```racket
#lang racket

;; تابع نام‌دار
(define (square x) (* x x))

;; تابع بی‌نام
(define sq (lambda (x) (* x x)))
(define sq2 (λ (x) (* x x)))             ; λ مترادف lambda

;; first-class: توابع مقدارند
(map (λ (x) (* 2 x)) '(1 2 3))           ; => '(2 4 6)

(define (compose2 f g) (λ (x) (f (g x))))
((compose2 add1 square) 5)               ; => 26

;; تابع به‌عنوان مقدار در ساختار داده
(define ops (hash '+ + '* *))
((hash-ref ops '*) 3 4)                  ; => 12
```

**متد.** در Racket «متد» مفهومی وابسته به کلاس یا ژنریک است، نه یک نوع تابع جداگانه. در `racket/class` متد با `define/public` تعریف و با `send` فراخوانی می‌شود (بخش ۲۷)؛ در `racket/generic` با `define-generics` (بخش ۲۲). تابع معمولی از دید نحو تفاوتی با متد ندارد و `send` صرفاً نام متد را در جدول کلاس جست‌وجو می‌کند.

---

## ۲۰. ارسال پارامتر

**Pass by value.** Racket همیشه «ارسال با مقدار» است، اما مقدارِ یک ساختار تغییرپذیر خودش یک ارجاع است (call by sharing). بنابراین تغییر داخلی بیرون دیده می‌شود، ولی جایگزینی متغیر محلی نه.

```racket
(define (rebind! x) (set! x 100))        ; فقط نسخه‌ی محلی را عوض می‌کند
(define n 1)
(rebind! n)
n                                        ; => 1

(define (inc-all! v)                     ; تغییر شیء اشتراکی
  (for ([i (in-range (vector-length v))])
    (vector-set! v i (add1 (vector-ref v i)))))
(define vec (vector 1 2 3))
(inc-all! vec)
vec                                      ; => '#(2 3 4)
```

**پارامتر اختیاری، نام‌دار و باقی‌مانده:**

```racket
(define (greet name [greeting "Hello"] #:punct [p "!"])
  (string-append greeting ", " name p))

(greet "Ali")                            ; => "Hello, Ali!"
(greet "Ali" "Hi")                       ; => "Hi, Ali!"
(greet "Ali" "Hi" #:punct "?")           ; => "Hi, Ali?"

;; آرگومان باقی‌مانده (rest)
(define (sum . xs) (apply + xs))
(sum 1 2 3 4)                            ; => 10

;; ترکیب
(define (log-all level . msgs)
  (printf "[~a] ~a\n" level (string-join msgs " ")))
(log-all "INFO" "a" "b")                 ; [INFO] a b

;; آرگومان کلیدواژه‌ای اجباری
(define (connect #:host host #:port [port 80])
  (format "~a:~a" host port))
(connect #:host "x.org")                 ; => "x.org:80"
```

آرگومان‌های کلیدواژه‌ای در Racket نحو سطح زبان‌اند، اما در زمان کامپایل به فراخوانی عادی گسترش می‌یابند، پس هزینه‌ی اجرایی ندارند. ترتیب کلیدواژه‌ها در فراخوانی آزاد است.

---

## ۲۱. مقدار برگشتی

یک تابع می‌تواند «چند مقدار» برگرداند. `values` چند مقدار تولید می‌کند و در سمت دریافت‌کننده با `define-values`، `let-values` یا `call-with-values` گرفته می‌شود. این با برگرداندن tuple تفاوت دارد: چند مقدار یک شیء واحد نیست و پشته‌ی فراخوانی آن را مستقیم می‌گیرد.

```racket
(define (min-max xs)
  (values (apply min xs) (apply max xs)))

(define-values (lo hi) (min-max '(3 1 4 1 5)))
(list lo hi)                             ; => '(1 5)

(let-values ([(q r) (quotient/remainder 17 5)])
  (list q r))                            ; => '(3 2)

(call-with-values (λ () (min-max '(2 7))) list)   ; => '(2 7)
```

تلاش برای دریافت تعداد نادرست مقدار (مثلاً `(define x (min-max '(1 2)))`) خطای زمان اجرا می‌دهد. این برخلاف بازگشت tuple در Python است که به‌صورت یک شیء قابل نگهداری و بازگشایی دلخواه است.

---

## ۲۲. Generic Programming

### ۲٫۱. `racket/generic`

این کتابخانه رابط‌های ژنریک (شبیه type class یا protocol) می‌سازد. نوع داده‌ی هر کس می‌تواند به‌صورت جداگانه آن را پیاده کند.

```racket
#lang racket
(require racket/generic)

(define-generics shape
  (area shape)
  (describe shape))

(struct circle (r)
  #:methods gen:shape
  [(define (area s) (* pi (circle-r s) (circle-r s)))
   (define (describe s) "circle")])

(struct rect (w h)
  #:methods gen:shape
  [(define (area s) (* (rect-w s) (rect-h s)))
   (define (describe s) "rect")])

(for ([s (list (circle 1) (rect 2 3))])
  (printf "~a: ~a\n" (describe s) (area s)))
```

### ۲٫۲. Typed Racket و `All`

چندریختی پارامتری (parametric polymorphism) با `All` بیان می‌شود:

```racket
#lang typed/racket
(: swap (All (A B) (-> (Pairof A B) (Pairof B A))))
(define (swap p) (cons (cdr p) (car p)))
```

### ۲٫۳. Contracts چندریخت

قرارداد `parametric->/c` تضمین می‌کند تابعی که ادعا می‌کند برای همه‌ی نوع‌ها کار می‌کند، به مقدار آرگومان وابسته نمی‌شود (parametricity):

```racket
#lang racket
(define/contract (my-id x)
  (parametric->/c (A) (-> A A))
  x)
(my-id 5)    ; => 5
```

در سه روش بالا، محل بررسی متفاوت است: `racket/generic` در زمان اجرا بر مبنای نوع مقدار می‌فرستد؛ `All` در زمان کامپایل بررسی می‌کند؛ `parametric->/c` در زمان اجرا با پوشاندن مقدارها در پوشش‌های ماسک‌کننده بررسی می‌کند.

---

## ۲۳. Overloading

- **Function overloading (بر مبنای نوع):** ندارد. دوباره `define` کردن یک نام در یک ماژول خطا است. جایگزین‌ها `case-lambda` (بر مبنای تعداد آرگومان) و `match` روی نوع آرگومان هستند.
- **Method overloading:** بله، به‌شکل ارسال چندریخت. `racket/generic` و `racket/class` روی نوع آرگومان نخست یا شیء گیرنده پخش می‌کنند.
- **Operator overloading:** ندارد، چون عملگر وجود ندارد. می‌توان `+` را در ماژول خود به تابع دیگری متصل کرد. برای انواع داده‌ی سفارشی `prop:equal+hash` و `gen:custom-write` رفتار `equal?` و چاپ را تنظیم می‌کنند.

```racket
(define area
  (case-lambda
    [(r)   (* pi r r)]          ; دایره
    [(w h) (* w h)]))           ; مستطیل
(area 1)       ; => 3.141592653589793
(area 2 3)     ; => 6

;; «overloading» به‌کمک ماکرو و الگو
(define-syntax my-max
  (syntax-rules ()
    [(_ a) a]
    [(_ a b ...) (let ([m (my-max b ...)]) (if (> a m) a m))]))
(my-max 3 9 4)                  ; => 9
```

---

## ۲۴. Closure

**مفهوم.** closure ترکیب یک تابع و «محیطی» است که تابع در آن تعریف شده. اگر تابع از متغیرهای بیرونی خودش استفاده کند، آن متغیرها پس از پایان فراخوانی بیرونی نیز زنده می‌مانند. در Racket چون `lambda` مقدار first-class است و scope ایستاست، closure بدون هیچ نحو ویژه‌ای کار می‌کند.

```racket
(define (make-adder n)
  (λ (x) (+ x n)))        ; n آزاد (free variable) است

(define add5 (make-adder 5))
(define add10 (make-adder 10))
(add5 3)                  ; => 8
(add10 3)                 ; => 13
```

هر فراخوانی `make-adder` یک محیط تازه با `n` جدا می‌سازد. `add5` و `add10` دو closure مستقل‌اند.

**حالت تغییرپذیر.** اگر closure متغیر آزاد را با `set!` عوض کند، آن متغیر در محیط مشترک نگه‌داری می‌شود:

```racket
(define (make-counter)
  (let ([n 0])
    (λ () (set! n (add1 n)) n)))

(define c1 (make-counter))
(define c2 (make-counter))
(c1) (c1) (c1)            ; => 1 2 3
(c2)                      ; => 1   (محیط جدا)
```

در پیاده‌سازی، کامپایلر Chez متغیرهای آزادی را که تغییر می‌کنند به «جعبه» (box) تبدیل می‌کند تا چند closure مشترک روی یک سلول کار کنند (assignment conversion). این هزینه‌ی کوچک `set!` را توضیح می‌دهد و دلیل دیگری است که کد idiomatic Racket از `set!` پرهیز می‌کند.

---

## ۲۵. Data Abstraction

Racket چند سطح انتزاع دارد.

**Struct.** رکورد ساده؛ به‌صورت پیش‌فرض «مات» (opaque)، یعنی بیرون از ماژول فقط از طریق دسترسی‌گرهای صادرشده قابل خواندن است. با `#:guard` می‌توان ناوردا (invariant) اعمال کرد.

```racket
(struct account (owner [balance #:mutable])
  #:guard (λ (owner balance name)
            (unless (>= balance 0)
              (error 'account "negative balance"))
            (values owner balance)))

(define a (account "Sara" 100))
(set-account-balance! a 150)
(account "Ali" -5)       ; خطا: account: negative balance
```

**Class و Interface** (`racket/class`)

```racket
(define shape<%> (interface () area))

(define circle%
  (class* object% (shape<%>)
    (init-field r)
    (super-new)
    (define/public (area) (* pi r r))))

(send (new circle% [r 2]) area)       ; => 12.566370614359172
```

**Abstract class.** فرم `abstract` متدی را بدون پیاده‌سازی اعلام می‌کند و زیرکلاس باید آن را override کند.

```racket
(define animal%
  (class object%
    (super-new)
    (abstract speak)
    (define/public (intro) (format "I say ~a" (send this speak)))))

(define dog%
  (class animal%
    (super-new)
    (define/override (speak) "woof")))

(send (new dog%) intro)               ; => "I say woof"
;; (new animal%) → خطا، چون متد abstract پیاده نشده
```

**Mixin.** تابعی از کلاس به کلاس. جای چندارثی را می‌گیرد:

```racket
(define (loud-mixin %)
  (class %
    (super-new)
    (define/override (speak) (string-upcase (super speak)))))

(define loud-dog% (loud-mixin dog%))
(send (new loud-dog%) speak)          ; => "WOOF"
```

**Trait** (`racket/trait`) و **Record**: trait مجموعه‌ی قابل‌ترکیبی از متدهاست؛ اغلب جای mixin می‌نشیند. «Record» در Racket همان struct است. «Protocol» در معنای Swift یا Python مستقیماً وجود ندارد و نقشش را `gen:` و interface بر عهده دارد.

---

## ۲۶. Modularization و Encapsulation

هر فایل `.rkt` یک **ماژول** است. ماژول تعریف‌هایش را با `provide` در معرض می‌گذارد و با `require` از ماژول دیگر می‌گیرد. هر آنچه `provide` نشود، خصوصی است. این سطح «access modifier» در Racket است، نه کلمات `public`/`private` سطح تعریف.

```racket
;; counter.rkt
#lang racket/base
(provide next! reset!)               ; n خصوصی می‌ماند

(define n 0)
(define (next!) (set! n (add1 n)) n)
(define (reset!) (set! n 0))
```

```racket
;; main.rkt
#lang racket
(require "counter.rkt")
(next!)                              ; => 1
(next!)                              ; => 2
;; n   → خطا: unbound identifier (خصوصی است)

;; کنترل واردات
(require (only-in "counter.rkt" next!))              ; فقط next!
(require (prefix-in c: "counter.rkt"))               ; c:next!
(require (except-in "counter.rkt" reset!))           ; همه به‌جز reset!
```

**زیرماژول.** با `module+` می‌توان آزمون و نقطه‌ی ورود را در همان فایل گذاشت:

```racket
(module+ test
  (require rackunit)
  (check-equal? (+ 1 2) 3))
(module+ main
  (displayln "اجرا از خط فرمان"))
```

**بسته (package).** با فایل `info.rkt` و `raco pkg` منتشر می‌شود. **Namespace** مفهومی مربوط به `eval` است: مجموعه‌ی اتصال‌هایی که برای ارزیابی پویا موجودند، مثل `(make-base-namespace)`.

**سطح دسترسی در کلاس:** `public`، `private`، `override`، `augment` و `inherit`. کلمه‌ی `protected` وجود ندارد و نقشش با `inherit` (دسترسی زیرکلاس به متد والد) پوشش داده می‌شود. متد `private` فقط با فراخوانی مستقیم، نه `send`، قابل دسترسی است.

---

## ۲۷. Object-Oriented Programming

Racket شی‌گرای کلاس‌محور (مثل Java) را به‌عنوان کتابخانه‌ی `racket/class` ارائه می‌دهد. وراثت یگانه است، اما mixin و interface چندگانه برای ترکیب رفتار فراهم است. مثال زیر مفاهیم این بخش را یکجا نشان می‌دهد.

```racket
#lang racket
(require racket/class)

;; رابط
(define drawable<%> (interface () draw))

;; کلاس پایه
(define shape%
  (class* object% (drawable<%>)
    (init-field name)
    (super-new)
    (define/public (draw) (format "shape ~a" name))
    (define/public (area) 0)))

;; وراثت و بازنویسی متد
(define circle%
  (class shape%
    (init-field r)
    (super-new [name "circle"])
    (define/override (area) (* pi r r))
    (define/override (draw) (string-append (super draw) " (round)"))))

(define rect%
  (class shape%
    (init-field w h)
    (super-new [name "rect"])
    (define/override (area) (* w h))))

;; چندریختی: یک لیست از اشیای ناهمگن
(define shapes (list (new circle% [r 1]) (new rect% [w 2] [h 3])))
(for ([s shapes])
  (printf "~a: ~a\n" (send s draw) (send s area)))
;; shape circle (round): 3.14159...
;; shape rect: 6

;; ترکیب (composition): شیء داخل شیء
(define scene%
  (class object%
    (super-new)
    (field [items '()])
    (define/public (add! s) (set! items (cons s items)))
    (define/public (total-area)
      (for/sum ([s items]) (send s area)))))

(define sc (new scene%))
(send sc add! (new rect% [w 2] [h 3]))
(send sc add! (new circle% [r 1]))
(send sc total-area)              ; => 9.141592653589793

(is-a? (car shapes) shape%)       ; => #t
(is-a? (car shapes) drawable<%>)  ; => #t
```

انتخاب طراحان: در Racket شی‌گرایی «یکی از ابزارها» است، نه مدل پیش‌فرض. بیشتر کد آن را با struct و تابع می‌نویسند و کلاس برای GUI (کتابخانه‌ی `racket/gui` شی‌گراست) یا مدل‌هایی که واقعاً بر ارث و ارسال پویا تکیه دارند استفاده می‌شود.

---

## ۲۸. Parallelism و Concurrency

نکته‌ای درباره‌ی ابزارها: در صورت مسئله `racket/async` برای «Async/Await» ذکر شده، ولی چنین کتابخانه و نحو async/await در Racket استاندارد وجود ندارد. معادل‌های واقعی در جدول زیرند.

| مفهوم | در Racket |
|---|---|
| همزمانی سبک | `thread` (green thread، توسط runtime زمان‌بندی می‌شود) |
| هماهنگی | `channel`, `semaphore`, `sync` (انتظار روی رویداد) |
| صف ناهمگام | `racket/async-channel` |
| coroutine | `racket/generator` |
| موازی‌سازی واقعی | `place` (فرایند سبک با heap جدا) و `future` (روی چند هسته) |
| async/await | ندارد؛ با thread و channel یا `sync` |

### ۲۸٫۱. Thread و Channel

```racket
#lang racket

(define t (thread (λ () (displayln "in thread"))))
(thread-wait t)

(define ch (make-channel))
(thread (λ ()
          (for ([i 3]) (channel-put ch i))
          (channel-put ch 'done)))

(let loop ()
  (define v (channel-get ch))
  (unless (eq? v 'done)
    (displayln v)
    (loop)))                          ; 0 1 2
```

thread‌های Racket «green thread»اند: runtime آن‌ها را روی یک thread سیستم‌عامل زمان‌بندی می‌کند و بین آن‌ها در نقاط امن جابه‌جا می‌شود. پس همزمانی (concurrency) دارند، اما موازی‌سازی ندارند.

### ۲۸٫۲. Race condition و راه‌حل

جابه‌جایی بین thread‌ها می‌تواند بین خواندن و نوشتن یک متغیر مشترک رخ دهد. افزایش `counter` بدون قفل ناایمن است.

```racket
(define counter 0)
(define lock (make-semaphore 1))

(define (inc-unsafe!) (set! counter (add1 counter)))   ; ناایمن

(define (inc-safe!)                                    ; ایمن
  (call-with-semaphore lock
    (λ () (set! counter (add1 counter)))))

(define ts (for/list ([_ 10])
             (thread (λ () (for ([_ 1000]) (inc-safe!))))))
(for-each thread-wait ts)
counter                                                ; => 10000
```

### ۲۸٫۳. Coroutine

```racket
(require racket/generator)
(define g
  (generator ()
    (for ([i 3]) (yield i))
    'finished))
(g) (g) (g) (g)           ; 0 1 2 'finished
```

### ۲۸٫۴. Future و Place

```racket
(require racket/future racket/place)

;; future: محاسبه‌ی موازی، مناسب عملیات ساده
(define f (future (λ () (for/sum ([i 1000000]) i))))
(touch f)                                ; => 499999500000

;; place: موازی‌سازی با heap جدا و ارتباط با پیام
(provide main)
(define (main)
  (define p
    (place ch
      (define n (place-channel-get ch))
      (place-channel-put ch (* n n))))
  (place-channel-put p 7)
  (place-channel-get p))                 ; => 49
(module+ main (displayln (main)))
```

برای «حالت مشترک» (shared state) در موازی‌سازی واقعی، Racket عمداً هر place را از دیگران جدا می‌کند و اشتراک را به ارسال پیام (یا `shared-flvector` و `make-shared-bytes`) محدود می‌کند. این مدل از تصادم روی حافظه‌ی مشترک جلوگیری می‌کند، به قیمت کپی‌شدن پیام‌ها.

---

## ۲۹. Functional Programming

```racket
#lang racket

;; مرتبه‌بالا
(map add1 '(1 2 3))                      ; => '(2 3 4)
(filter even? '(1 2 3 4))                ; => '(2 4)
(foldl + 0 '(1 2 3 4))                   ; => 10   (reduce)
(foldr cons '() '(1 2 3))                ; => '(1 2 3)

;; ترکیب و curry
(define inc-then-double (compose (curry * 2) add1))
(inc-then-double 4)                      ; => 10

;; تغییرناپذیری: عملیات نسخه‌ی جدید می‌سازد
(define h (hash 'a 1))
(define h2 (hash-set h 'b 2))
h                                        ; => '#hash((a . 1))
h2                                       ; => '#hash((a . 1) (b . 2))

;; تابع خالص: خروجی فقط به ورودی بستگی دارد
(define (price-with-tax p) (* p 1.09))

;; الگوی تطبیق روی ساختار
(define (tree-sum t)
  (match t
    [(? number? n) n]
    [(list l r) (+ (tree-sum l) (tree-sum r))]))
(tree-sum '((1 2) (3 (4 5))))            ; => 15

;; بازگشت دمی: بدون سرریز پشته
(define (count-up n)
  (let loop ([i 0] [acc 0])
    (if (> i n) acc (loop (add1 i) (+ acc i)))))
(count-up 10000000)                      ; => 50000005000000
```

Racket زبان تابعی «ناب» نیست: تغییرپذیری و اثر جانبی در دسترس است. اما پیش‌فرض‌ها (لیست و hash تغییرناپذیر، بازگشت دمی تضمین‌شده، closure و ماکرو) آن را به تابعی‌نویسی هل می‌دهد. نبود «کنترل اثر» در سطح نوع (مثل `IO` در Haskell) به این معنا است که خلوص صرفاً قرارداد برنامه‌نویس است، نه تضمین کامپایلر.

---

## ۳۰. مدیریت خطا و Exception

**with-handlers.** معادل `try/catch`. هر دسته‌گر یک جفت (گزاره، تابع) است و به ترتیب آزموده می‌شود.

```racket
#lang racket

(with-handlers ([exn:fail:contract:divide-by-zero?
                 (λ (e) 'div-by-zero)]
                [exn:fail?
                 (λ (e) (exn-message e))])
  (/ 1 0))                               ; => 'div-by-zero

(with-handlers ([string? (λ (s) (string-append "caught: " s))])
  (raise "boom"))                        ; raise هر مقداری می‌پذیرد
```

**خطای سفارشی** با ساختن زیرنوع `exn:fail`:

```racket
(struct exn:fail:my-error exn:fail ())
(define (risky)
  (raise (exn:fail:my-error "custom failure" (current-continuation-marks))))
(with-handlers ([exn:fail:my-error? (λ (e) (exn-message e))])
  (risky))                               ; => "custom failure"
```

**پاک‌سازی:** `dynamic-wind` یا `call-with-output-file` که پایانش را تضمین می‌کنند:

```racket
(dynamic-wind
  (λ () (displayln "open"))
  (λ () (error "oops"))
  (λ () (displayln "close")))            ; close حتی با خطا اجرا می‌شود
```

**نوع Result در Typed Racket.** کتابخانه‌ی استاندارد `Result` ندارد، اما با نوع اجتماعی ساخته می‌شود:

```racket
#lang typed/racket
(struct (A) Ok ([value : A]))
(struct (E) Err ([error : E]))
(define-type (Result A E) (U (Ok A) (Err E)))

(: safe-div (-> Real Real (Result Real String)))
(define (safe-div a b)
  (if (zero? b) (Err "division by zero") (Ok (/ a b))))
```

**panic/recover:** ندارد. نزدیک‌ترین معادل خروج از `raise` و پاکسازی با `dynamic-wind` است، و `exn:break` برای وقفه‌ی کاربر.

**تحلیل طراحی.** سه تصمیم دیده می‌شود. اول، `raise` هر مقداری را می‌پذیرد، پس خطا لزوماً `exn` نیست و برنامه‌نویس می‌تواند داده‌ی دلخواه پرتاب کند. هزینه‌ی این انعطاف این است که دسته‌گرها باید گزاره‌ی دقیق بنویسند. دوم، سلسله‌مراتب `exn` برای جداکردن خطای قرارداد، حسابی و I/O است و بررسی روی گزاره است، نه کلاس. سوم، استثنای بررسی‌شده (checked exception) مثل Java وجود ندارد و کامپایلر امضای خطا را تحمیل نمی‌کند. تحمیل آن را به Typed Racket یا قرارداد سپرده‌اند و این با فلسفه‌ی «نوع تدریجی» می‌خواند.

---

## ۳۱. ویژگی‌های شاخص طراحی

### ۳۱٫۱. سامانه‌ی `#lang` (ماژول‌های چندزبانه)

**۱. چیست؟** اعلان خط اول هر فایل که زبان آن را تعیین می‌کند: `#lang racket`، `#lang typed/racket`، `#lang scribble/manual`، `#lang datalog` و مانند آن. پشت صحنه، `#lang x` به ماژول `x/lang/reader` ارجاع می‌دهد، که متن را به نحو (syntax object) می‌خواند، و بعد expander زبان اتصال‌ها و ماکروها را تعیین می‌کند.

مثال: ساخت زبانی که هر ماژولش با یک پیام شروع می‌شود.

```racket
;; shout-lang.rkt
#lang racket
(provide (rename-out [shout-begin #%module-begin])
         (except-out (all-from-out racket) #%module-begin))

(define-syntax-rule (shout-begin body ...)
  (#%module-begin
   (displayln "start")
   body ...))
```

```racket
;; prog.rkt
(module prog "shout-lang.rkt"
  (displayln "hello"))
;; خروجی: start / hello
```

**۲. چرا اضافه شد؟** آموزش. تازه‌کار نباید با زبان کامل روبه‌رو شود و پیام خطایش باید با سطح او تناسب داشته باشد. سطوح آموزشی HtDP (`#lang htdp/bsl`) نخستین مصرف‌کننده‌اند.

**۳. چه مسئله‌ای را حل می‌کند؟** وابستگی متقابل «زبان» به «ابزار». در بیشتر زبان‌ها برای زبان جدید باید تجزیه‌گر، تحلیلگر، پیاده‌ساز و ابزارهای ویرایش جدا نوشت. در Racket فقط reader و expander لازم است و بقیه (ماژول‌ها، سازنده‌ی مستندات، DrRacket، بسته‌بندی) خودکار کار می‌کنند.

**۴. مزیت:** زبان‌های ویژه‌ی دامنه (DSL) با هزینه‌ی کم، بدون بسته‌شدن به یک ابزار. زبان‌ها هم‌زمان در یک برنامه می‌توانند همزیستی کنند؛ هر ماژول زبان خودش را دارد و فراخوانی بین ماژول‌ها عادی است.

**۵. محدودیت و هزینه:** (الف) ابزار و خطایابی باید برای هر زبان جدید درست شوند، و در عمل پیام‌های خطای زبان‌های ساخته‌شده روی ماکرو اغلب به دقت زبان اصلی نیستند. (ب) یادگیری زبان‌های متعدد و مرزهای آن‌ها برای تیم هزینه دارد. (پ) خوانایی برای کسی که زبان را نمی‌شناسد کم است.

**۶. زبان‌های دیگر چگونه حل می‌کنند؟** Java/C# با DSL داخلی (fluent API) و annotation processing؛ Haskell با ماکروهای Template Haskell و quasi-quotation؛ Rust با macro procedural؛ Scala با macro و تعریف‌های implicit. همه‌ی این‌ها درون «یک» نحو میزبان می‌مانند. در Racket نحو نیز قابل تعویض است.

### ۳۱٫۲. ماکروهای Hygienic

**۱. چیست؟** ماکرو تبدیلی در زمان کامپایل است که یک عبارت نحوی را به عبارت دیگری می‌نویسد. «بهداشتی» (hygienic) یعنی نام‌هایی که ماکرو معرفی می‌کند با نام‌های کاربر تصادم نمی‌کنند و نام‌هایی که ماکرو استفاده می‌کند همچنان به اتصال مکان تعریف خود اشاره می‌کنند.

```racket
(define-syntax-rule (swap! a b)
  (let ([tmp a])
    (set! a b)
    (set! b tmp)))

(define tmp 1)
(define other 2)
(swap! tmp other)
(list tmp other)       ; => '(2 1)  (درست)
```

در یک ماکروی غیر بهداشتی (مثل `#define` در C یا `defmacro` در Common Lisp) `tmp` ماکرو و `tmp` کاربر یکی می‌شدند و نتیجه نادرست بود.

برای ماکروی پیچیده‌تر `syntax-parse` الگوها را با گزاره و پیام خطای بهتر کنترل می‌کند.

**۲. چرا اضافه شد؟** اولین ماکروهای Lisp (defmacro) نیازمند احتیاط دستی (`gensym`) بودند و خطاهای ظریفی می‌ساختند. Scheme الگوریتم‌های hygienic (Kohlbecker و دیگران) را ارائه کرد. Racket آن را به مدل «مجموعه‌های دامنه» (Flatt، ۲۰۱۶) ارتقا داد که ماکروهای پیچیده‌ی چندفازی را ممکن می‌کند.

**۳. چه مسئله‌ای را حل می‌کند؟** «ضبط ناخواسته‌ی شناسه» (variable capture)، که ماکرونویسی را در زبان‌های بدون hygiene پرخطر می‌کند.

**۴. مزیت:** ماکرو را می‌توان بدون آگاهی از محیط مصرف‌کننده نوشت و ترکیب ماکروها (ماکرو درون ماکرو) ایمن است. این پایه‌ی ساخت `for`، `match` و `class` به‌عنوان کتابخانه است.

**۵. محدودیت و هزینه:** (الف) زمان کامپایل بیشتر: expander کار زیادی می‌کند. (ب) پیچیدگی مدل فاز: ماکرو و کدی که ماکرو را می‌سازد در «سطح فاز» دیگری اجرا می‌شوند و کاربر باید آن را بفهمد (`for-syntax`، `begin-for-syntax`). (پ) نوشتن ماکروی غیر بهداشتی عمدی (anaphoric) سخت‌تر است و نیاز به `datum->syntax` دارد.

**۶. زبان‌های دیگر:** C با پیش‌پردازنده‌ی متنی (غیر بهداشتی)؛ Rust با `macro_rules!` که تا حدی بهداشتی است (برای متغیر محلی، نه همه‌چیز)؛ Julia با ماکروهای بهداشتی به‌صورت پیش‌فرض؛ Scala 3 با inline و quote؛ Common Lisp با `defmacro` و `gensym` دستی.

### ۳۱٫۳. قراردادها (Contracts)

**۱. چیست؟** مشخصات اجرایی (run-time specification) که روی مرز ماژول یا تابع اعمال می‌شود. قرارداد می‌تواند ساده (`positive?`) یا ترکیبی (`(-> number? (listof string?))`) یا وابسته (`->i`) باشد.

```racket
#lang racket
(provide
 (contract-out
  [safe-sqrt (-> (and/c real? (>=/c 0)) real?)]))

(define (safe-sqrt x) (sqrt x))
;; (safe-sqrt -1) از ماژول دیگر → خطا: برای safe-sqrt «blame» روی فراخواننده

(define/contract (div a b)
  (->i ([a number?] [b (and/c number? (not/c zero?))])
       [result number?])
  (/ a b))
```

**۲. چرا اضافه شد؟** فیندلر و فلایزن (۲۰۰۲) نشان دادند که فرمول‌بندی «طراحی بر مبنای قرارداد» Eiffel برای توابع مرتبه‌بالا کار نمی‌کند: تابعی که تابع می‌گیرد، تابع را همان لحظه نمی‌تواند کاملاً بررسی کند. آن‌ها «پوشش‌دهنده‌ی تابع» (function wrapper) و مفهوم «blame» را ابداع کردند.

**۳. چه مسئله‌ای را حل می‌کند؟** در زبان پویا، خطا اغلب دور از منشأ ظاهر می‌شود: مقدار نادرست از ماژول A رد می‌شود، ماژول B بی‌خطر نگهش می‌دارد و ماژول C سرانجام روی آن می‌شکند. قرارداد خطا را در مرز نخست می‌گیرد و می‌گوید کدام طرف قرارداد را شکسته.

**۴. مزیت:** پیام خطا طرف مقصر را نام می‌برد (positive/negative blame)، که برای عیب‌یابی در سیستم‌های بزرگ بسیار مفید است. قرارداد‌ها با Typed Racket نیز ترکیب می‌شوند: مرز بین کد typed و untyped را قراردادها محافظت می‌کنند.

**۵. محدودیت و هزینه:** (الف) هزینه‌ی زمان اجرا، به‌ویژه قراردادهای مرتبه‌بالا که مقدار را «می‌پوشانند». (ب) در ساختارهای تغییرپذیر و بزرگ، پوشاندن قرارداد پیچیده یا گران است و قرارداد روی هر دسترسی اعمال می‌شود. (پ) بررسی در زمان اجرا است، پس خطایی را که در مسیر اجرا نشده نمی‌گیرد.

**۶. زبان‌های دیگر:** Eiffel قرارداد را در زبان دارد (`require/ensure`) ولی مرتبه‌بالا ندارد؛ Python با `assert` و کتابخانه‌هایی مثل `icontract`؛ Java با `assert` و JML؛ Ada با `Pre`/`Post` (Ada 2012)؛ Clojure با `clojure.spec`. هر کدام در چیزی از Racket کمتر است: blame دقیق مرتبه‌بالا.

---

## ۳۲. مقایسه با Python

### ۳۲٫۱. جدول مقایسه

| موضوع | Racket | Python |
|---|---|---|
| نحو | S-expression یکنواخت؛ ماکرو ممکن | شاخص تورفتگی؛ نحو غنی و ثابت |
| سیستم نوع | پویا و قوی؛ Typed Racket اختیاری | پویا و قوی؛ type hint اختیاری (بدون اجرا) |
| مدیریت حافظه | GC نسلی (Chez) | شمارش مرجع و GC چرخه‌یاب |
| مدیریت خطا | `with-handlers`; `raise` هر مقدار | `try/except`; فقط سلسله‌مراتب `BaseException` |
| شی‌گرایی | `racket/class`، اختیاری | هسته‌ای؛ همه‌چیز شیء |
| برنامه‌نویسی تابعی | بازگشت دمی تضمین‌شده؛ تغییرناپذیر پیش‌فرض | بدون بازگشت دمی؛ lambda تک‌عبارتی |
| همزمانی | green thread، place، future | thread با GIL، `asyncio`، `multiprocessing` |
| کارایی | کد ماشین Chez؛ سریع‌تر برای حلقه‌های عددی | مفسر CPython؛ کتابخانه‌های C برای سرعت |
| ایمنی | قرارداد، sandbox | بدون سازوکار داخلی مشابه |
| خوانایی | یکنواخت، ولی پرانتز | آشنا برای تازه‌کار |
| سهولت توسعه | محدودتر (کتابخانه‌ی کمتر) | بسیار گسترده (PyPI) |

### ۳۲٫۲. نقاط افتراق به‌تفصیل

**Syntax.** Python نحو را برای خوانایی انسانی فشرده ساخته است: تورفتگی، `:` و کلمات کلیدی. Racket همه‌چیز را به درخت پرانتزی ثابت تبدیل می‌کند. نتیجه‌ی آن، قدرت ماکرو است: زیرا ماکرو‌نویس با «داده» کار می‌کند. در Python ابزار مشابه (`ast`) خارج از زبان و خارج از زمان کامپایل است.

**Type System.** هر دو پویا و قوی‌اند، اما فرق اصلی در ضمانت است. `type hint` در Python را مفسر نادیده می‌گیرد و باید `mypy` جدا اجرا شود. Typed Racket نوع‌ها را در زمان کامپایل بررسی می‌کند و آن‌ها را روی مرز با کد بدون نوع با قرارداد زمان اجرا تضمین می‌کند. هزینه‌ی این تضمین فاصله‌ی نوع‌دار و بدون‌نوع است که کند می‌شود.

**Memory Management.** Python شمارش مرجع را برای آزادسازی فوری دارد (و GC فقط برای چرخه). این رفتار قابل پیش‌بینی است (مثلاً بستن فایل) اما با هر عملیات ارجاع هزینه می‌پردازد و GIL از آن لازم شده است. GC نسلی Chez مرتبه‌ی تخصیص ارزان‌تر دارد، اما زمان آزادسازی نامعین است و باید برای منابع غیرحافظه‌ای از custodian استفاده کرد.

**Concurrency.** thread‌های Python برای کد CPU-bound به‌دلیل GIL موازی نمی‌شوند. Racket نیز thread‌هایش موازی نیستند، اما `place` موازی‌سازی واقعی با heap جدا می‌دهد. از نظر ابزار، Python با `asyncio` نحو async/await دارد و Racket ندارد و تکیه‌اش بر `sync` و channel است.

**Performance.** برای حلقه‌های عددی ساده و کد خالص Racket، به‌دلیل کامپایل به کد ماشین، معمولاً از CPython سریع‌تر است. اما در محاسبات علمی واقعی، Python از NumPy و کد C استفاده می‌کند و Racket اکوسیستم معادل کوچک‌تری دارد. به همین دلیل مقایسه‌ی صادقانه به بار کاری بستگی دارد و من عدد benchmark ننوشتم.

**Safety.** Racket قرارداد، `custodian` و `sandbox` را در خود دارد. Python ابزار معادل ندارد؛ `RestrictedPython` و مانند آن بیرونی‌اند.

**Ease of Development.** Python به‌دلیل PyPI، آموزش گسترده، و ابزارهای ML فاصله‌ی عظیمی دارد. Racket در ابزار ساخت زبان و آموزش یگانه است.

### ۳۲٫۳. نظر تحلیلی

مهم‌ترین تفاوت، «چه چیزی قابل برنامه‌ریزی است». در Python برنامه‌نویس درون زبان کار می‌کند و زبان را تغییر نمی‌دهد (به‌جز با ابزارهای سنگین مانند metaclass یا import hook). در Racket خود زبان نیز ماده‌ی برنامه‌نویسی است. تفاوت دوم، فلسفه‌ی نوع است: Python نوع را راهنمایی برای انسان می‌داند، Racket آن را قراردادی قابل‌اجرا بین بخش‌ها. تفاوت سوم، هدف کاربرد است. Python برای گستره‌ی کاربرد (glue code، علم داده) و Racket برای عمق (پژوهش و آموزش) بهینه شده است.

---

## ۳۳. مزایا، محدودیت‌ها و تصمیم‌های طراحی

### ۳۳٫۱. سه مزیت با دلیل فنی

**۱. توسعه‌پذیری نحوی ایمن.** چون نحو یکنواخت (S-expression) است و ماکرو hygienic است، افزودن فرم تازه (مثل `match` یا `class`) بدون تغییر کامپایلر ممکن است و با فرم‌های دیگر تصادم نمی‌کند. کتابخانه‌ی استاندارد از همین ساز و کار استفاده می‌کند، پس ابزار کاربر هم‌سطح ابزار زبان است.

**۲. تضمین فراخوانی دمی و ساختارهای تغییرناپذیر.** هر بازگشت دمی تبدیل به پرش می‌شود، پس حلقه‌ی بازگشتی حافظه‌ی پشته‌ی ثابت می‌خواهد. همراه با ساختارهای تغییرناپذیر پیش‌فرض (list، hash)، برنامه‌های تابعی بزرگ بدون ریسک سرریز و تغییر مخفی نوشته می‌شوند.

**۳. قراردادهای مرتبه‌بالا با blame.** بررسی مرز بین ماژول‌ها و طرف مقصر را تعیین می‌کند. این برای زبان پویای بزرگ مقیاس‌پذیر نگه‌داشتن خطایابی را ممکن می‌کند و پایه‌ی گذار تدریجی به Typed Racket است.

### ۳۳٫۲. سه محدودیت با دلیل فنی

**۱. اکوسیستم کوچک.** تعداد کتابخانه‌ها و مهارت‌های بازار کار نسبت به Python یا JavaScript کم است (بخش ۶). برای حوزه‌هایی مثل یادگیری ماشین، پیاده‌سازی بالغ ندارد.

**۲. زمان‌اجرای سنگین و تأخیر راه‌اندازی.** Racket CS و Racket BC یک runtime کامل (GC، thread، سیستم ماژول) را با برنامه حمل می‌کنند. حتی برنامه‌ی کوچک چند ده مگابایت می‌شود و زمان راه‌اندازی از زبان‌های بدون runtime سنگین‌تر است. این برای سیستم‌های نهفته و ابزارهای خط فرمان کوتاه‌مدت محدودیت است.

**۳. نحو پیشوندی برای ریاضیات.** نبود تقدم عملگر، فرمول‌های ریاضی را کم‌خوانا می‌کند و مبتدیان را می‌ترساند. Rhombus در پاسخ به همین مسئله آغاز شده است.

نبود async/await، کوچک‌بودن جامعه‌ی GUI مدرن و کندی `racket/gui` در مقابل چارچوب‌های وب نیز محدودیت‌های کم‌اهمیت‌ترند.

### ۳۳٫۳. تحلیل تصمیم‌های طراحی

سه تصمیم بنیادین مجموعه‌ی دیگر را تعیین می‌کنند.

اول، «زبان به‌عنوان کتابخانه». این تصمیم به بهای پیچیدگی expander تمام شده است، اما در عوض قدرت بیان زیاد می‌دهد. هر ویژگی که در زبان‌های دیگر عضو زبان است (حلقه، تطبیق الگو، شی‌گرایی) در Racket کتابخانه است.

دوم، «تدریجی بودن». طراحان به‌جای انتخاب میان پویا و ایستا، هر دو را فراهم کردند و مرزشان را با قرارداد محافظت کردند. هزینه‌اش پیچیدگی مرز و کندی‌های احتمالی آن است.

سوم، «اولویت آموزش و پژوهش». این اولویت توضیح می‌دهد چرا مستندات عالی، سطوح آموزشی و ابزار ساخت زبان وجود دارد، اما کتابخانه‌ی صنعتی کم است. این یک بده‌بستان آگاهانه است، نه سهل‌انگاری.

---

## ۳۴. برنامه‌ی نمونه

برنامه‌ی زیر ویژگی‌های اصلی را یکجا نشان می‌دهد. توجه: Typed Racket (بخش ۹) در ماژول جداگانه است، چون `#lang typed/racket` و `#lang racket` را در یک فایل نمی‌توان مخلوط کرد. من این برنامه را روی ماشین اجرا نکردم (طبق درخواست)؛ هر قطعه از مثال‌های مستندات و دانش من از `racket/base` و `racket` ساخته شده و پیش از تحویل باید با `racket sample.rkt` اجرا شود.

```racket
#lang racket
;; sample.rkt  --  نمایش ویژگی‌های اصلی Racket
(require racket/generic racket/class racket/generator)

;; ---------- ۱. متغیرها و انواع ----------
(define pi-approx 3.14159)
(define greeting "Hello")
(define flag #t)
(printf "types: ~a ~a ~a\n"
        (number? pi-approx) (string? greeting) (boolean? flag))

;; ---------- ۲. مجموعه‌ها ----------
(define xs (list 1 2 3 4 5))
(define v (vector 10 20 30))
(define h (hash 'a 1 'b 2))
(define s (set 1 2 3))
(printf "list=~a vec=~a hash-ref=~a set-has-2=~a\n"
        xs v (hash-ref h 'a) (set-member? s 2))

;; ---------- ۳. توابع ----------
(define (square x) (* x x))
(define (greet name [salutation "Hi"] #:punct [p "!"])
  (string-append salutation ", " name p))
(printf "~a | ~a\n" (greet "Ali") (greet "Sara" "Hello" #:punct "?"))
(define-values (lo hi) (values (apply min xs) (apply max xs)))
(printf "min=~a max=~a\n" lo hi)

;; ---------- ۴. Scope ----------
(define x 10)
(printf "let: ~a, let*: ~a\n"
        (let ([x 1] [y x]) (list x y))
        (let* ([x 1] [y x]) (list x y)))
(define current-lang (make-parameter "fa"))
(printf "dynamic: ~a ~a\n"
        (current-lang)
        (parameterize ([current-lang "en"]) (current-lang)))

;; ---------- ۵. کلاس و struct ----------
(struct point (x y) #:transparent)
(define animal%
  (class object%
    (super-new)
    (abstract speak)
    (define/public (intro) (format "I say ~a" (send this speak)))))
(define dog%
  (class animal% (super-new) (define/override (speak) "woof")))
(printf "~a | ~a\n" (point 1 2) (send (new dog%) intro))

;; ---------- ۶. Generic ----------
(define-generics shape
  (area shape))
(struct circle (r)
  #:methods gen:shape [(define (area s) (* pi (circle-r s) (circle-r s)))])
(struct rect (w h)
  #:methods gen:shape [(define (area s) (* (rect-w s) (rect-h s)))])
(printf "areas: ~a ~a\n" (area (circle 1)) (area (rect 2 3)))

;; ---------- ۷. مدیریت خطا ----------
(define (safe-div a b)
  (with-handlers ([exn:fail:contract:divide-by-zero? (λ (e) 'div-by-zero)])
    (/ a b)))
(printf "safe-div: ~a ~a\n" (safe-div 6 3) (safe-div 1 0))

;; ---------- ۸. Closure ----------
(define (make-adder n) (λ (k) (+ k n)))
(define add5 (make-adder 5))
(define (make-counter)
  (let ([n 0]) (λ () (set! n (add1 n)) n)))
(define c (make-counter))
(c) (c)
(printf "closure: ~a counter=~a\n" (add5 10) (c))

;; ---------- ۹. ویژگی‌های تابعی ----------
(printf "fp: ~a ~a ~a\n"
        (map square xs)
        (filter even? xs)
        (foldl + 0 xs))
(printf "match: ~a\n"
        (match '(1 2 3)
          [(list a b ...) (format "head=~a rest=~a" a b)]))
(printf "for: ~a\n" (for/list ([i (in-range 5)] #:when (odd? i)) i))

;; ---------- ۱۰. همزمانی ----------
(define ch (make-channel))
(define producer
  (thread (λ () (for ([i 3]) (channel-put ch (* i i))) (channel-put ch 'done))))
(let loop ()
  (define val (channel-get ch))
  (unless (eq? val 'done)
    (printf "got ~a\n" val)
    (loop)))
(define g (generator () (for ([i 3]) (yield i)) 'end))
(printf "generator: ~a ~a ~a ~a\n" (g) (g) (g) (g))

(define counter 0)
(define lock (make-semaphore 1))
(define ts (for/list ([_ 5])
             (thread (λ () (for ([_ 100])
                             (call-with-semaphore lock
                               (λ () (set! counter (add1 counter)))))))))
(for-each thread-wait ts)
(printf "counter=~a (expected 500)\n" counter)
```

---

## ۳۵. نتیجه‌گیری

Racket را باید با مسئله‌ی طراحی‌اش سنجید، نه با آمار محبوبیت. هدف آن «ساختن زبان» است و سه ابزار برای این هدف طراحی شده‌اند: `#lang` برای این‌که زبان واحد مستقل و قابل‌توزیع باشد، ماکروی hygienic برای افزودن ساختار نحوی امن، و قرارداد برای محافظت از مرز بین ماژول‌ها و بین کد با نوع و بی‌نوع. ویژگی‌های دیگر (تابعی بودن، شی‌گرایی، همزمانی، نوع تدریجی) روی همین پایه به‌صورت کتابخانه ساخته شده‌اند.

در برابر آن، هزینه‌ها روشن‌اند: اکوسیستم کوچک (۵٬۲۴۳ ستاره‌ی GitHub در مقابل صدها هزار برای زبان‌های اصلی)، runtime سنگین، نحو پیشوندی و کمبود ابزار در حوزه‌های جدید مانند ML. اگر نیاز پروژه تولید سریع سرویس وب یا مدل یادگیری ماشین است، Python یا JavaScript گزینه‌ی واقع‌بینانه‌ترند. اگر نیاز، ساخت زبان دامنه‌ی خاص، آموزش مفاهیم زبان یا پژوهش در نوع و راستی‌آزمایی است، Racket بی‌رقیب‌ترین بستر است.

برای درس طراحی زبان‌های برنامه‌نویسی، ارزش Racket این است که تصمیم‌های طراحی را «قابل آزمودن» می‌کند: می‌توان با چند خط ماکرو یک ویژگی پیشنهادی را آزمایش کرد و دید که با بقیه‌ی زبان چگونه تعامل می‌کند. این خود نتیجه‌ی طراحی است که در سایر زبان‌ها فقط پژوهشگران کامپایلر به آن دسترسی دارند.

---

## پیوست: اصلاح داده‌های صورت مسئله و موارد «بررسی شود»

| ادعای صورت مسئله | وضعیت |
|---|---|
| آخرین نسخه ≈ ۸٫۱۴ (۲۰۲۴) | نادرست برای امروز: نسخه‌ی ۹٫۳ (۱۳ اوت ۲۰۲۶) |
| سال ۱۹۹۴ | منابع رسمی ۱۹۹۵ را ذکر می‌کنند |
| DrRacket در ۲۰۰۴ | DrScheme از دهه‌ی نود بود؛ نام DrRacket از ۲۰۱۰ |
| JIT به bytecode | درست برای Racket BC؛ Racket CS کد ماشین تولید می‌کند |
| تأثیر روی Clojure | سند معتبری پیدا نشد؛ حذف شد |
| Boehm GC | برای Racket امروز نادرست؛ Racket CS با GC نسلی Chez، BC با GC دقیق خودساز |
| `racket/async` برای async/await | چنین کتابخانه‌ای وجود ندارد؛ جایگزین‌ها در بخش ۲۸ |
| `racket/enum` | در مستندات اصلی تأیید نشد |
| «Channel (racket/place)» | channel در هسته است؛ `place-channel` برای ارتباط بین place |
| حدود ۱۰ هزار ستاره | واقعی: ۵٬۲۴۳ (۱۸ دسامبر ۲۰۲۶) |
| TIOBE رتبه‌ی ۴۵ تا ۶۰ | تأیید نشد؛ بررسی شود |
| تعداد پرسش‌های Stack Overflow | بررسی شود |
| پشتیبانی موبایل و نمونه‌ی بلاک‌چین | بررسی شود |
| کلمات رزروشده (define، lambda، ...) | چنین مفهومی در Racket نیست؛ فرم‌های نحوی‌اند |
| اجرای کدها | کدها اجرا نشده‌اند (درخواست کاربر)؛ پیش از تحویل با `racket` اجرا شوند |

---

## منابع

۱. Felleisen, M., Findler, R. B., Flatt, M., Krishnamurthi, S., Barzilay, E., McCarthy, J., Tobin-Hochstadt, S. (2018). *A Programmable Programming Language*. Communications of the ACM, 61(3).

۲. Findler, R. B., Felleisen, M. (2002). *Contracts for Higher-Order Functions*. ICFP 2002.

۳. Tobin-Hochstadt, S., Felleisen, M. (2008). *The Design and Implementation of Typed Scheme*. POPL 2008.

۴. Flatt, M. (2016). *Binding as Sets of Scopes*. POPL 2016.

۵. Flatt, M., Derickson, C., Dybvig, R. K., و همکاران (2019). *Rebuilding Racket on Chez Scheme (Experience Report)*. ICFP 2019.

۶. Flatt, M., PLT (2010). *Reference: Racket*. گزارش فنی PLT-TR-2010-1. <https://docs.racket-lang.org/reference/>

۷. *The Racket Guide*. <https://docs.racket-lang.org/guide/>

۸. *Typed Racket Guide*. <https://docs.racket-lang.org/ts-guide/>

۹. Felleisen, M., Findler, R. B., Flatt, M., Krishnamurthi, S. *How to Design Programs*, ویرایش دوم. <https://htdp.org>

۱۰. اعلان نسخه‌ی ۹٫۳: <https://blog.racket-lang.org/2026/08/racket-v9-3.html> (مشاهده در ۱۸ دسامبر ۲۰۲۶)

۱۱. آمار مخزن: GitHub API، `repos/racket/racket` (مشاهده در ۱۸ دسامبر ۲۰۲۶)

۱۲. TIOBE Index: <https://www.tiobe.com/tiobe-index/> (رتبه‌ی Racket: بررسی شود)
