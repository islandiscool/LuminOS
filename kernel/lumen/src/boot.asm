; Lumen boot stub: Multiboot 1 header, stack, jump to C.
MBALIGN equ 1<<0
MEMINFO equ 1<<1
MAGIC   equ 0x1BADB002
FLAGS   equ MBALIGN|MEMINFO
section .multiboot
align 4
dd MAGIC, FLAGS, -(MAGIC+FLAGS)
section .bss
align 16
stack_bottom: resb 32768
stack_top:
section .text
global _start
extern kmain
_start:
    cli
    mov esp, stack_top
    push ebx            ; multiboot info
    push eax            ; magic
    call kmain
.hang: hlt
    jmp .hang

; ---- interrupt stubs ----
extern isr_handler
%macro IRQ 1
global irq%1
irq%1:
    pusha
    push dword %1
    call isr_handler
    add esp, 4
    popa
    iret
%endmacro
IRQ 0
IRQ 1
global idt_load
idt_load:
    mov eax, [esp+4]
    lidt [eax]
    ret
global gdt_flush
gdt_flush:
    mov eax, [esp+4]
    lgdt [eax]
    mov ax, 0x10
    mov ds, ax
    mov es, ax
    mov fs, ax
    mov gs, ax
    mov ss, ax
    jmp 0x08:.f
.f: ret
