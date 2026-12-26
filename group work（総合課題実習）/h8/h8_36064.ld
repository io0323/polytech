/* h8_36064.ld : H8/36064 のメモリの割り当て
 *   ROM 32K バイト  H'0000〜H'7FFF
 *   RAM  1K バイト  H'FB80〜H'FF7F（H'F780〜H'FB7F は書き換え用に空けておく） */
OUTPUT_ARCH(h8300hn)
ENTRY(_start)
MEMORY
{
    vect : ORIGIN = 0x0000, LENGTH = 0x0042
    rom  : ORIGIN = 0x0100, LENGTH = 0x7f00
    ram  : ORIGIN = 0xfb80, LENGTH = 0x0400
}
SECTIONS
{
    .vectors : { KEEP(*(.vectors)) } > vect
    .text : { *(.text) *(.text.*) *(.rodata) *(.rodata.*) . = ALIGN(2); } > rom
    __data_load = LOADADDR(.data);
    .data : { __data_start = .; *(.data) *(.data.*) . = ALIGN(2); __data_end = .; } > ram AT > rom
    .bss : { __bss_start = .; *(.bss) *(.bss.*) *(COMMON) . = ALIGN(2); __bss_end = .; } > ram
}
