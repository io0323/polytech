# H8/36064 用のビルド（H8 用の gcc を使う）
# make                 プロトタイプ（src）をビルド
# make FROM=exercise   メンバーのソースをビルド
# startup.S は最後に並べる（古い gcc では、先頭にあるとエラーになる）
# make CROSS=…         gcc の名前が違うとき。例：make CROSS=h8300-hms-
CROSS  = h8300-elf-
FROM   = src
CFLAGS = -mh -mn -O1 -std=gnu89 -ffreestanding -Wall -I../include
MODS   = pin output button song player app lamp main
OUT    = morse_$(FROM)
LIBS   = -lgcc
ifeq ($(CROSS),h8300-hms-)
LIBS   =
endif

all: $(OUT).mot $(OUT).bin
	$(CROSS)size $(OUT).elf

$(OUT).elf: startup.S h8_36064.ld $(MODS:%=../$(FROM)/%.c) $(wildcard ../include/*.h)
	$(CROSS)gcc $(CFLAGS) -nostdlib -T h8_36064.ld -o $@ $(MODS:%=../$(FROM)/%.c) startup.S $(LIBS)
$(OUT).mot: $(OUT).elf
	$(CROSS)objcopy -O srec $< $@
$(OUT).bin: $(OUT).elf
	$(CROSS)objcopy -O binary $< $@

clean:
	rm -f *.elf *.mot *.bin
.PHONY: all clean
