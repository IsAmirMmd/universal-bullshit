پروژه اول سیستم‌عامل: اجراکننده ساده دستورات خط فرمان (Simple Command Executor)

نام و نام خانوادگی: ........................
شماره دانشجویی: 40130112106

فایل‌ها: cmd_executor.c ، Makefile ، README.txt

۱) نحوه کامپایل
    make
(برای پاک کردن فایل‌های ساخته‌شده: make clean)

۲) نحوه اجرا
    ./cmd_executor
دستورهای داخلی: exit (خروج) و pwd (نمایش مسیر جاری با getcwd، بدون fork).
هر دستور دیگر با fork() + execvp() + wait() اجرا می‌شود.

۳) سه مثال از اجرا

--- مثال ۱: دستورهای داخلی و خارجی ---
$ ./cmd_executor
cmd> pwd
/home/student/os_lab
cmd> ls
cmd_executor.c  cmd_executor  Makefile  README.txt
cmd> exit
$

--- مثال ۲: دستور خارجی با آرگومان ---
$ ./cmd_executor
cmd> echo hello world
hello world
cmd> whoami
student
cmd> exit
$

--- مثال ۳: دستور ناموجود و خط خالی ---
$ ./cmd_executor
cmd> blah
command not found: blah
cmd>
cmd>
cmd> exit
$
