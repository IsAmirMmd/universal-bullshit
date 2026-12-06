;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

    ;; Registers AX, BX, CX, DX
    ;;
    ;; 16 bit registers
    ;; AX = AH | AL

    mov ax, 1234h
    mov ah, 12h
    mov al, 56h
    mov bx, 10
    mov cx, 3
    mov dx, 0

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

    mov al, 10                  ; decimal
    mov bl, 0Ah                 ; hex
    mov cl, 00001010b           ; binary

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

    ;; mov DEST, SRC
    ;; add DEST, SRC
    ;; sub DEST, SRC
    ;; inc DEST
    ;; dec DEST
    mov ax, 5
    mov bx, 3
    add ax, bx           ; AX = 8
    inc ax               ; AX = 9
    dec ax               ; AX = 8
    sub ax, bx           ; AX = 5

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

    ;; CF = 1 -> result had carry
    ;; ZF = 1 -> result = 0
    mov al, 0FFh
    add al, 1            ; result will have carry -> CF = 1

    mov al, 2
    sub al, 2            ; result is 0 -> ZF = 1

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

    mov al, 0FBh

    mov al, 5
    neg al

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

    mov ax, 5
    mov bx, 3
    cmp ax, bx
    jg ax_is_greater

    mov cx, 0
    jmp end_if

ax_is_greater:
    mov cx, 1

end_if:
    ;; some operation...

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

    mov dx, 0
    jmp after_jump

    mov dx, 99       ; won't run (no effect)

after_jump:
    mov dx, 1

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

    ;; loop:

    mov bx, 0
    mov cx, 3

count_loop:
    inc bx
    loop count_loop

    hlt
