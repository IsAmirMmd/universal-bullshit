پروژه دوم سیستم‌عامل: چت دوطرفه با لوله نام‌گذاری‌شده (FIFO)

نام و نام خانوادگی: ........................
شماره دانشجویی: 40130112106

فایل‌ها: chat.c ، Makefile ، README.txt

۱) نحوه کامپایل
    make
(برای پاک کردن فایل اجرایی و فایل‌های fifo1 و fifo2: make clean)

۲) نحوه اجرا (با دو ترمینال، در یک پوشه)
    ترمینال ۱:  ./chat alice
    ترمینال ۲:  ./chat bob
ترتیب اجرا مهم نیست. هرکس که fifo1 را بسازد کاربر اول است
(از fifo1 می‌خواند و در fifo2 می‌نویسد) و دیگری برعکس.
پیام‌ها با نام فرستنده نمایش داده می‌شوند و با تایپ quit برنامه بسته می‌شود
(ترد‌ها join می‌شوند، FIFOها بسته و unlink می‌شوند).

۳) دو مثال از تست

--- مثال ۱ ---
ترمینال ۱:                         ترمینال ۲:
$ ./chat alice                     $ ./chat bob
[alice] (Enter your message)       [bob] (Enter your message)
Hello Bob                          [alice] Hello Bob
[bob] Hi Alice                     Hi Alice
How are you?                       [alice] How are you?
[bob] I'm fine thanks              I'm fine thanks
quit                               quit
$                                  $

--- مثال ۲ (خروج با quit) ---
ترمینال ۱:                         ترمینال ۲:
$ ./chat alice                     $ ./chat bob
[alice] (Enter your message)       [bob] (Enter your message)
hi                                 [alice] hi
[bob] hello                        hello
quit                               quit
$                                  $
