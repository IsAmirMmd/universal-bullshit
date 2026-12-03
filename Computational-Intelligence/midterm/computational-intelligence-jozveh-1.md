# جزوات درس هوش محاسباتی — بخش ۱: مقدمه و مبانی ریاضی (جلسه ۱ و ۲)

---

# جلسه اول: مقدمه‌ای بر هوش محاسباتی

## هوش چیست؟

- بسیاری از چیزها درباره هوش ناشناخته است و بسیاری از آن‌ها فراتر از درک بشر باقی خواهد ماند.
- مؤلفه‌های مرتبط با هوش: جمع‌آوری اطلاعات، استدلال، خلاقیت، مهارت، تجربه، آگاهی، شهود، احساس.
- هوش را می‌توان ترکیبی از چند توانایی دانست: توانایی درک، داشتن ظرفیت استدلال و خلاقیت، کسب مهارت، کسب آگاهی، بهره‌گیری از تجربه، احساسات و شهود.
- چیستی هوش مدت‌ها مورد توجه دانشمندان ریاضیات و منطق، روان‌پزشکی و علوم اعصاب و علوم کامپیوتر بوده است. تلاش‌های آنان با وجود تنوع ظاهری، به یک هدف واحد یعنی «مدل‌سازی هوش» منجر شده است.
- **مدل‌سازی**: مجموعه اقداماتی که طی آن یک پدیده طبیعی یا انتزاعی به صورت مصنوعی با استفاده از ریاضیات، الگوریتم و کامپیوتر ساخته می‌شود.
- موجود هوشمند، در عین وجود عدم قطعیت، ابزارهای لازم برای جمع‌آوری دانش، تجزیه و تحلیل آن و تصمیم‌گیری را دارد.

## مدل‌سازی هوش

در مدل‌سازی هوش سیستم‌هایی طراحی می‌شوند که تا حد امکان ویژگی‌های موجود هوشمند را داشته باشند و بتوانند تصمیم‌گیری خودکار انجام دهند. مثلاً همان‌طور که انسان توانایی استدلال دارد و در طول زمان تجربه کسب می‌کند، یک سیستم هوشمند نیز باید چنین خصوصیاتی داشته باشد. محققان رفتار و ویژگی‌های موجودات هوشمند را بررسی می‌کنند تا با شناخت عمیق‌تر، مدل‌سازی ساختارها، الگوها، ویژگی‌ها و رفتارهای آن ممکن شود.

## تاریخچه هوش محاسباتی

| سال | رویداد |
|---|---|
| ۱۹۴۳ | وارن مک‌کالک و والتر پیتس: نورون مصنوعی |
| ۱۹۵۰ | آلن تورینگ: آزمون تورینگ |
| ۱۹۵۷ | فرانک روزنبلات: پیاده‌سازی پرسپترون روی کامپیوتر IBM-704 |
| ۱۹۶۵ | لطفی‌زاده: منطق فازی و سیستم‌های فازی |
| ۱۹۷۵ | جان هالند: الگوریتم ژنتیک |

- تلاش برای شناخت و مدل‌سازی هوش عمدتاً از دهه چهارم قرن بیستم آغاز شده و ادامه دارد.
- دهه ۱۹۶۰: تلاش‌های خوش‌بینانه در این زمینه.
- دهه ۱۹۷۰ («زمستان هوش مصنوعی»): به دلیل محدودیت‌های الگوریتمی و اجرایی، سرعت پیشرفت کاهش یافت.
- ۱۹۹۰ تا ۲۰۱۰: با ظهور فناوری‌های کلان‌داده و الگوریتم‌های نوین، رشد سریع‌تر شد.
- دو دهه اخیر: رشد سخت‌افزار و الگوریتم‌ها امکان عملیاتی شدن بسیاری از ایده‌ها و ابزارهای کاربردی نوین هوش مصنوعی را فراهم کرد.

## روش‌های مدل‌سازی هوش

الهام‌بخش همه روش‌ها «موجود هوشمند» (انسان، حیوان یا طبیعت) است، به دلیل توانمندی‌های بالای آن‌ها در حل مسئله، تفکر، رویکردهای اکتشافی و تطبیقی و تصمیم‌گیری‌های بهینه. سه دسته اصلی:

1. **مدل‌سازی ساختاری و فیزیکی: شبکه‌های عصبی.** شبیه‌سازی فیزیکی، ساختاری و مفهومی مغز انسان و حیوان.
2. **مدل‌سازی پدیده و رفتار هوشمند: الگوریتم‌های تکاملی (کلونی مورچه، ژنتیک).** تمرکز بر همانندسازی یک رفتار جمعی هوشمندانه؛ مثلاً الگوریتم کلونی مورچه رفتار جمع‌آوری غذا توسط مورچه‌ها را برای حل مسائل بهینه‌سازی شبیه‌سازی می‌کند.
3. **مدل‌سازی شیوه درک جملات در انسان: سیستم‌های فازی.** از الگوی درک انسانی زبان برای ساخت سیستم تصمیم‌گیر مبتنی بر دانش زبان طبیعی استفاده می‌کنند.

### الگوریتم ژنتیک

ریشه در نظریه‌های تکامل داروین و لامارک دارد: برخی موجودات زنده طی میلیون‌ها سال از نظر ساختاری، ژنتیکی و رفتاری تغییر کرده‌اند تا با محیط سازگار شوند و بقا یابند. موجوداتی که ویژگی‌های متناسب با محیط دارند و سازگاری بالاتری نسبت به چالش‌های محیط دارند، بقا می‌یابند و نسلشان ادامه پیدا می‌کند؛ یعنی موجودات بقایافته ویژگی‌های بهینه‌ای برای «حل مسئله بقا» دارند. الگوریتم ژنتیک از این فرایند الهام گرفته و برای مسائل بهینه‌سازی گسترده‌ای که راه‌حل بسته و مشخص ندارند به کار می‌رود.

## نام‌گذاری

در ادبیات جهانی برای طبقه‌بندی دانش این حوزه نام‌های پذیرفته‌شده‌ای وجود دارد: هوش محاسباتی، هوش مصنوعی، یادگیری ماشین، محاسبات نرم.

## چارچوب‌های مختلف مسئله مدل‌سازی

### ۱. بهینه‌سازی

یافتن نقاط بهینه یک تابع هدف مطلوب. رابطه (مدل) $f(x)$ داده شده است و می‌پرسیم تابع به ازای چه مقادیری از ورودی بیشینه می‌شود؟ در این مسائل **خروجی و مدل معلوم و ورودی مجهول** است ($x\ ?\to f(x)\to y$). برخی مسائل بهینه‌سازی گسسته را می‌توان به صورت مسئله جستجو بررسی کرد.

- مثال: حل مکعب روبیک؛ یک روال مرحله‌به‌مرحله پیشنهاد شود که روبیک را کامل کند، در حالی که تعداد مراحل کمینه باشد.
- مثال (زمان‌بندی نیروی کار): ۵۰ کارمند در ۱۰ پست شغلی؛ هر کارمند (۱) در یکی از ۱۰ پست تخصص دارد، (۲) سطح مهارتی عددی بین ۰ تا ۱۰۰ دارد و (۳) توانایی کار روزانه مشخصی (حداکثر ساعات کار روزانه) دارد. اطلاعات شیفت‌ها مشخص می‌کند در هر روز هفته از هر پست شغلی چه تعداد نیرو و با چه سطح مهارتی لازم است. چه چینشی از کارمندان در شیفت‌ها انتخاب شود که سطح مهارتی خواسته‌شده و پوشش کامل شیفت‌ها محقق شود و محدودیت ساعات کاری هر کارمند نیز رعایت شود؟

### ۲. طراحی یا شناسایی مدل (یادگیری با مربی، Supervised learning)

ورودی و خروجی بخش معلوم مسئله است؛ هدف طراحی سیستمی است که رابطه ورودی و خروجی را مدل کند. **مدل بخش مجهول** است و طراحی آن یعنی کشف نحوه ارتباط ورودی و خروجی. مثال: مدلی که متن را به صوت تبدیل کند (متن $\to$ مدل؟ $\to$ صوت).

### ۳. شبیه‌سازی

ورودی و مدل معلوم و **خروجی مجهول** است. مثال: مجموعه‌ای از تصاویر پوشش گیاهی (ورودی) جمع‌آوری شده است؛ هدف طراحی مدلی است که فقط با تکیه بر تفاوت ویژگی‌های انواع پوشش گیاهی، دسته‌های آن‌ها را شناسایی کند؛ یعنی **خوشه‌بندی (Clustering)** انواع پوشش گیاهی در داده ورودی.

| چارچوب | ورودی | مدل | خروجی |
|---|---|---|---|
| بهینه‌سازی | مجهول | معلوم | معلوم |
| طراحی مدل (یادگیری با مربی) | معلوم | مجهول | معلوم |
| شبیه‌سازی (مثلاً خوشه‌بندی) | معلوم | معلوم | مجهول |

## محاسبات نرم و سخت

| | محاسبات سخت (Hard Computing) | محاسبات نرم (Soft Computing) |
|---|---|---|
| ویژگی‌ها | مسئله معین؛ بدون عدم قطعیت؛ بدون نویز؛ سولوشن دقیق و بهینه؛ داده‌های کامل؛ روش‌های سنتی حل مسئله و اکتشافات علمی | وجود عدم قطعیت؛ داده‌های نویزی؛ داده‌های ناقص؛ مسائل بسیار پیچیده؛ حل مسئله با روش‌هایی که انسان استفاده می‌کند (استفاده از تجربه)؛ استفاده از استدلال تقریبی |
| مثال | حل دستگاه معادلات خطی؛ انواع الگوریتم‌های مرتب‌سازی؛ الگوریتم‌های جستجو؛ پردازش کوئری در پایگاه داده؛ الگوریتم‌های گرافی مانند کوتاه‌ترین مسیر؛ الگوریتم درهم‌سازی (Hash) | پیش‌بینی کلمه بعدی در جمله؛ کشف ناهنجاری؛ پیش‌بینی سری زمانی؛ کشف الگوهای رفتاری؛ تشخیص بیماری‌ها؛ پیش‌بینی خشکسالی؛ ترجمه متن؛ پیش‌بینی بورس |

## هوش محاسباتی / محاسبات نرم

هوش مصنوعی (Artificial Intelligence) شامل دو شاخه محاسبات سخت (Hard Computing) و محاسبات نرم / هوش محاسباتی (Soft Computing / Computational Intelligence) است. محاسبات نرم سه شاخه اصلی دارد:

- **شبکه‌های عصبی مصنوعی:** طیف بسیار زیادی از مسائل (General purpose، همه‌منظوره).
- **روش‌های فازی:** مسائلی که حالت‌ها و مرزها و مقادیر به طور زبانی در اختیار باشند (کاربرد اغلب در مسائل خاص‌منظوره).
- **الگوریتم‌های تکاملی:** بهینه‌سازی و حل مسئله ملهم از تکامل بیولوژیکی (کاربرد در مسائل خاص، problem specific).

---

# جلسه دوم: مبانی و تعاریف ریاضیاتی و جبر خطی

## ترانهاده (Transpose)

بردار ستونی و ترانهاده آن (بردار سطری):

$$\mathbf{x}=\begin{bmatrix}x_1\\x_2\\\vdots\\x_n\end{bmatrix}\in\mathbb{R}^n,\qquad \mathbf{x}^T=[x_1\ x_2\ \cdots\ x_n]\in\mathbb{R}^{1\times n}$$

- اگر $A\in\mathbb{R}^{m\times n}$ و $\mathbf{x}\in\mathbb{R}^n$ باشد: $(A\mathbf{x})^T=\mathbf{x}^TA^T$ ، که $A\mathbf{x}\in\mathbb{R}^m$ و $(A\mathbf{x})^T\in\mathbb{R}^{1\times m}$ است.
- اگر $A\in\mathbb{R}^{m\times n}$ و $B\in\mathbb{R}^{n\times p}$: داریم $(A^T)_{ij}=A_{ji}$ برای $1\le i\le n,\ 1\le j\le m$ و
$$(AB)^T=B^TA^T$$

## ضرب داخلی دو بردار

برای $\mathbf{w},\mathbf{x}\in\mathbb{R}^n$:

$$\mathbf{w}\cdot\mathbf{x}=\mathbf{w}^T\mathbf{x}=\sum_{i=1}^{n}w_ix_i=[w_1,\dots,w_n]\begin{bmatrix}x_1\\\vdots\\x_n\end{bmatrix}$$

## متعامد بودن دو بردار

وقتی ضرب داخلی دو بردار صفر باشد، دو بردار بر هم عمودند:

$$\mathbf{x}\perp\mathbf{y}\iff\mathbf{x}^T\mathbf{y}=0$$

## نُرم اقلیدسی ($\ell_2$)

برای $\mathbf{x}\in\mathbb{R}^n$:

$$\|\mathbf{x}\|_2=(\mathbf{x}^T\mathbf{x})^{1/2}=\Big(\sum_{i=1}^{n}x_i^2\Big)^{1/2}=\sqrt{x_1^2+x_2^2+\cdots+x_n^2}$$

## تعریف نُرم بردار

تابع $f:\mathbb{R}^n\to\mathbb{R}$ یک نُرم است اگر:

1. برای هر $\mathbf{x}\in\mathbb{R}^n$ داشته باشیم $f(\mathbf{x})\ge 0$.
2. $f(\mathbf{x})=0$ تنها اگر $\mathbf{x}=\mathbf{0}$.
3. همگن باشد؛ یعنی برای هر $a\in\mathbb{R}$ و $\mathbf{x}\in\mathbb{R}^n$: $f(a\mathbf{x})=|a|f(\mathbf{x})$.
4. نامساوی مثلثی برقرار باشد: برای هر $\mathbf{x},\mathbf{y}\in\mathbb{R}^n$: $f(\mathbf{x}+\mathbf{y})\le f(\mathbf{x})+f(\mathbf{y})$.

- نُرم بردار $\mathbf{x}$ را با $\|\mathbf{x}\|$ نشان می‌دهیم.
- فاصله دو بردار $\mathbf{x}$ و $\mathbf{y}$ برابر $\|\mathbf{x}-\mathbf{y}\|$ است.
- نُرم اقلیدسی $f(\mathbf{x})=\|\mathbf{x}\|_2$ این خواص را دارد:
$$\|\alpha\mathbf{x}\|_2=|\alpha|\,\|\mathbf{x}\|_2,\ \ \forall\alpha\in\mathbb{R},\qquad \|\mathbf{x}+\mathbf{y}\|_2\le\|\mathbf{x}\|_2+\|\mathbf{y}\|_2$$

## انواع نُرم بردار

- نُرم یک ($\ell_1$): $\ \|\mathbf{x}\|_1=\sum_{i=1}^{n}|x_i|$
- نُرم بی‌نهایت ($\ell_\infty$): $\ \|\mathbf{x}\|_\infty=\max_{1\le i\le n}|x_i|$
- نُرم $p$ ($\ell_p$): $\ \|\mathbf{x}\|_p=\Big(\sum_{i=1}^{n}|x_i|^p\Big)^{1/p},\quad p\ge1$

## نامساوی کوشی-شوارتس و زاویه بین دو بردار

برای $\mathbf{w},\mathbf{x}\in\mathbb{R}^n$:

$$|\mathbf{w}^T\mathbf{x}|\le\|\mathbf{w}\|_2\|\mathbf{x}\|_2$$

زاویه بین دو بردار:

$$\theta=\cos^{-1}\!\left(\frac{\mathbf{w}^T\mathbf{x}}{\|\mathbf{w}\|_2\|\mathbf{x}\|_2}\right)$$

## رد ماتریس (trace)

مجموع عناصر روی قطر اصلی ماتریس:

$$\mathrm{tr}(A)=a_{11}+a_{22}+\cdots+a_{nn}=\sum_{i=1}^{n}a_{ii}$$

## نُرم بردار نسبت به ماتریس (Quadratic norm)

نُرم تبدیل‌یافته بردار $\mathbf{x}$: برای $\mathbf{x}\in\mathbb{R}^n$ و $A\in\mathbb{R}^{n\times n}$ با $A\succ0$:

$$\|\mathbf{x}\|_A^2=\mathbf{x}^TA\mathbf{x}=(L\mathbf{x})^T(L\mathbf{x})=\|L\mathbf{x}\|_2^2$$

- ماتریس متقارن $A$ مثبت معین است اگر به ازای هر $\mathbf{x}\in\mathbb{R}^n$ رابطه زیر برقرار باشد:
$$\mathbf{x}^TA\mathbf{x}>0,\qquad\forall\mathbf{x}\in\mathbb{R}^n\setminus\{\mathbf{0}\}$$
- تعریف معادل: تمام مقادیر ویژه ماتریس مثبت باشند.

## تابع چند متغیره

تابع $f:\mathbb{R}^n\to\mathbb{R}^m$ نگاشتی از فضای $n$ بعدی به فضای $m$ بعدی است و بردار $\mathbf{x}\in\mathbb{R}^n$ را به بردار $f(\mathbf{x})\in\mathbb{R}^m$ می‌نگارد.

- مثال: $f(\mathbf{x})=A\mathbf{x}$ که در آن $A$ ماتریسی $m\times n$ و $\mathbf{x}$ برداری $n\times1$ است.
- پیوستگی: تابع پیوسته است در صورتی که هرگاه توالی $\mathbf{x}_1,\mathbf{x}_2,\dots$ به $\mathbf{x}$ میل کند، توالی $f(\mathbf{x}_1),f(\mathbf{x}_2),\dots$ به $f(\mathbf{x})$ میل کند. تابع پیوسته است اگر در تمام نقاط پیوسته باشد.

## ماتریس ژاکوبین

برای $f:\mathbb{R}^n\to\mathbb{R}^m$ با $f(\mathbf{x})=[f_1(\mathbf{x}),\dots,f_m(\mathbf{x})]^T$ و $\mathbf{x}=[x_1,\dots,x_n]^T$:

$$J=\frac{\partial f}{\partial\mathbf{x}}=\begin{bmatrix}\frac{\partial f_1}{\partial x_1}&\frac{\partial f_1}{\partial x_2}&\cdots&\frac{\partial f_1}{\partial x_n}\\\frac{\partial f_2}{\partial x_1}&\frac{\partial f_2}{\partial x_2}&\cdots&\frac{\partial f_2}{\partial x_n}\\\vdots&\vdots&\ddots&\vdots\\\frac{\partial f_m}{\partial x_1}&\frac{\partial f_m}{\partial x_2}&\cdots&\frac{\partial f_m}{\partial x_n}\end{bmatrix}\in\mathbb{R}^{m\times n}$$

$$J_{ij}=\frac{\partial f_i}{\partial x_j},\qquad 1\le i\le m,\ 1\le j\le n$$

## بردار گرادیان

برای تابع اسکالر $f:\mathbb{R}^n\to\mathbb{R}$ با $f(\mathbf{x})=f(x_1,\dots,x_n)$:

$$\nabla f(\mathbf{x})=\begin{bmatrix}\frac{\partial f}{\partial x_1}\\\vdots\\\frac{\partial f}{\partial x_n}\end{bmatrix}\in\mathbb{R}^n,\qquad(\nabla f(\mathbf{x}))_i=\frac{\partial f}{\partial x_i},\ i=1,\dots,n$$

## مثال: گرادیان تابع درجه دوم (Quadratic function)

تعمیم چندبعدی $\frac12ax^2+bx+c$:

$$f(\mathbf{x})=\frac12\mathbf{x}^TA\mathbf{x}+\mathbf{b}^T\mathbf{x}+c,\qquad\mathbf{x}\in\mathbb{R}^n,\ A\in\mathbb{R}^{n\times n},\ A=A^T,\ \mathbf{b}\in\mathbb{R}^n,\ c\in\mathbb{R}$$

هدف: محاسبه $\nabla f(\mathbf{x})$. گرادیان را برای سه جمله جداگانه حساب می‌کنیم.

**جمله ثابت $c$:** همه مشتقات جزئی صفر است:
$$\frac{\partial c}{\partial x_1}=\frac{\partial c}{\partial x_2}=\cdots=\frac{\partial c}{\partial x_n}=0\ \Rightarrow\ \nabla c=\mathbf{0}\in\mathbb{R}^n$$

**جمله خطی $\mathbf{b}^T\mathbf{x}$:** چون $\mathbf{b}^T\mathbf{x}=\sum_{i=1}^{n}b_ix_i=b_1x_1+\cdots+b_nx_n$، پس
$$\frac{\partial}{\partial x_1}(b_1x_1+\cdots+b_nx_n)=b_1,\ \ \dots,\ \ \frac{\partial}{\partial x_n}(\cdots)=b_n$$
$$\nabla(\mathbf{b}^T\mathbf{x})=\begin{bmatrix}b_1\\\vdots\\b_n\end{bmatrix}=\mathbf{b}$$

**جمله درجه دوم $\frac12\mathbf{x}^TA\mathbf{x}$:** ابعاد: $1\times n$ ، $n\times n$ ، $n\times1$ و بسط آن:
$$\frac12\mathbf{x}^TA\mathbf{x}=\frac12\sum_{i=1}^{n}\sum_{j=1}^{n}A_{ij}x_ix_j$$
مشتق نسبت به $x_k$ ($k=1,\dots,n$):
$$\frac{\partial}{\partial x_k}\Big(\frac12\sum_{i}\sum_{j}A_{ij}x_ix_j\Big)=\frac12\Big(\sum_{j=1}^{n}A_{kj}x_j+\sum_{i=1}^{n}A_{ik}x_i\Big)$$
چون $A$ متقارن است، $\sum_iA_{ik}x_i=\sum_jA_{kj}x_j$ و در نتیجه
$$\frac{\partial}{\partial x_k}=\frac12\Big(2\sum_{j=1}^{n}A_{kj}x_j\Big)=\sum_{j=1}^{n}A_{kj}x_j$$
$$\nabla\Big(\frac12\mathbf{x}^TA\mathbf{x}\Big)=\begin{bmatrix}\sum_jA_{1j}x_j\\\sum_jA_{2j}x_j\\\vdots\\\sum_jA_{nj}x_j\end{bmatrix}=A\mathbf{x}$$

**نتیجه نهایی:**
$$\nabla f(\mathbf{x})=A\mathbf{x}+\mathbf{b},\qquad\frac{\partial f}{\partial x_k}=\sum_{j=1}^{n}A_{kj}x_j+b_k,\ k=1,\dots,n$$

مقایسه با حالت تک‌متغیره: $g(x)=\frac12ax^2+bx+c\Rightarrow g'(x)=ax+b$.

## ماتریس هسین (Hessian)

برای $f:\mathbb{R}^n\to\mathbb{R}$ ، ماتریس هسین (مشتقات مرتبه دوم) برابر است با:

$$\nabla^2f(\mathbf{x})=\mathbf{H}_f(\mathbf{x})=\begin{bmatrix}\frac{\partial^2f}{\partial x_1^2}&\frac{\partial^2f}{\partial x_1\partial x_2}&\cdots&\frac{\partial^2f}{\partial x_1\partial x_n}\\\frac{\partial^2f}{\partial x_2\partial x_1}&\frac{\partial^2f}{\partial x_2^2}&\cdots&\frac{\partial^2f}{\partial x_2\partial x_n}\\\vdots&\vdots&\ddots&\vdots\\\frac{\partial^2f}{\partial x_n\partial x_1}&\frac{\partial^2f}{\partial x_n\partial x_2}&\cdots&\frac{\partial^2f}{\partial x_n^2}\end{bmatrix}\in\mathbb{R}^{n\times n}$$

$$(\nabla^2f(\mathbf{x}))_{ij}=\frac{\partial^2f}{\partial x_i\partial x_j},\quad i,j=1,\dots,n$$

اگر $f\in C^2$ (مشتقات مرتبه دوم پیوسته) آنگاه $\frac{\partial^2f}{\partial x_i\partial x_j}=\frac{\partial^2f}{\partial x_j\partial x_i}$ و در نتیجه ماتریس هسین متقارن است. (هسین گرادیان، یعنی ژاکوبین بردار گرادیان است.)

## قانون مشتق‌گیری زنجیره‌ای

فرض کنید $f:\mathbb{R}^n\to\mathbb{R}^m$ ، $u:\mathbb{R}^n\to\mathbb{R}^p$ ، $g:\mathbb{R}^p\to\mathbb{R}^m$ و $f(\mathbf{x})=g(u(\mathbf{x}))$. آنگاه (شیوه نمایش برداری-ماتریسی):

$$\frac{\partial f}{\partial\mathbf{x}}=\frac{\partial g}{\partial u}\cdot\frac{\partial u}{\partial\mathbf{x}}$$

با ابعاد $\frac{\partial f}{\partial\mathbf{x}}\in\mathbb{R}^{m\times n}$ ، $\frac{\partial g}{\partial u}\in\mathbb{R}^{m\times p}$ ، $\frac{\partial u}{\partial\mathbf{x}}\in\mathbb{R}^{p\times n}$ ، یعنی حاصل‌ضرب دو ماتریس ژاکوبین. درایه $(i,j)$ حاصل:

$$\Big(\frac{\partial f}{\partial\mathbf{x}}\Big)_{ij}=\sum_{k=1}^{p}\frac{\partial g_i}{\partial u_k}\frac{\partial u_k}{\partial x_j}$$

### حالت اسکالر ($g:\mathbb{R}^p\to\mathbb{R}$)

برای $f(\mathbf{x})=g(u(\mathbf{x}))$ با $\mathbf{x}\in\mathbb{R}^n,\ u\in\mathbb{R}^p,\ g\in\mathbb{R}$:

$$\nabla f(\mathbf{x})=\Big(\frac{\partial u}{\partial\mathbf{x}}\Big)^T\nabla g(u)\in\mathbb{R}^n$$

که $\nabla g(u)=\big[\frac{\partial g}{\partial u_1},\dots,\frac{\partial g}{\partial u_p}\big]^T\in\mathbb{R}^p$ و $\frac{\partial u}{\partial\mathbf{x}}\in\mathbb{R}^{p\times n}$ ژاکوبین $u$ است. به صورت درایه‌ای:

$$(\nabla f(\mathbf{x}))_j=\sum_{k=1}^{p}\frac{\partial u_k}{\partial x_j}\frac{\partial g}{\partial u_k},\qquad j=1,\dots,n$$

### حالت برداری ($g:\mathbb{R}^p\to\mathbb{R}^m$)

$$\frac{\partial f}{\partial\mathbf{x}}=\frac{\partial g}{\partial u}\frac{\partial u}{\partial\mathbf{x}}\in\mathbb{R}^{m\times n}$$

که $\frac{\partial g}{\partial u}\in\mathbb{R}^{m\times p}$ ژاکوبین $g$ نسبت به $u$ و $\frac{\partial u}{\partial\mathbf{x}}\in\mathbb{R}^{p\times n}$ ژاکوبین $u$ نسبت به $\mathbf{x}$ است.
