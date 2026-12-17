CFLAGS=-m32 -ffreestanding -fno-pic -fno-stack-protector -O2 -Wall -nostdlib -fno-builtin
all: lumen.elf
build/boot.o: src/boot.asm
	@mkdir -p build; nasm -f elf32 $< -o $@
build/kernel.o: src/kernel.c
	@mkdir -p build; gcc $(CFLAGS) -c $< -o $@
lumen.elf: build/boot.o build/kernel.o linker.ld
	ld -m elf_i386 -T linker.ld -nostdlib -z noexecstack build/boot.o build/kernel.o -o lumen.elf
run: lumen.elf
	qemu-system-i386 -kernel lumen.elf -serial stdio -display none
test: lumen.elf
	./test.sh
clean:; rm -rf build lumen.elf
