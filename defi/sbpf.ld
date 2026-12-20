PHDRS {
 rodata PT_LOAD FLAGS(4);
 text PT_LOAD FLAGS(1);
}
SECTIONS {
 . = 0;
 .rodata : { QUAD(0); *(.rodata*) *(.data.rel.ro*) . = ALIGN(8); } :rodata
 . = 0x100000000;
 .text : { *(.text*) } :text
 /DISCARD/ : { *(.eh_frame*) *(.dynamic*) *(.dynsym*) *(.dynstr*) *(.rel.*) *(.gnu.hash*) *(.hash*) *(.comment*) }
}
