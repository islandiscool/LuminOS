/* Lumen: a tiny, original x86 kernel. Boots from any Multiboot loader.
 * Does: serial + VGA console, GDT, IDT, PIC, PIT timer, PS/2 keyboard,
 * physical memory map, page-frame allocator, and a small shell.
 * It is a research kernel, not a replacement for Linux in LuminOS. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef unsigned long long u64;

static inline void outb(u16 p,u8 v){__asm__ volatile("outb %0,%1"::"a"(v),"Nd"(p));}
static inline u8 inb(u16 p){u8 v;__asm__ volatile("inb %1,%0":"=a"(v):"Nd"(p));return v;}

/* ---- console ---- */
static volatile u16 *vga=(u16*)0xB8000; static int cx,cy;
static void serial_init(void){outb(0x3F9,0);outb(0x3FB,0x80);outb(0x3F8,1);outb(0x3F9,0);outb(0x3FB,3);outb(0x3FA,0xC7);outb(0x3FC,3);}
static void putc(char c){
  while(!(inb(0x3FD)&0x20)){} outb(0x3F8,c);
  if(c=='\n'){cx=0;cy++;}
  else if(c=='\b'){if(cx)cx--; vga[cy*80+cx]=0x0F20;}
  else {vga[cy*80+cx]=(u16)(0x0F00|(u8)c); if(++cx==80){cx=0;cy++;}}
  if(cy==25){for(int i=0;i<80*24;i++)vga[i]=vga[i+80];for(int i=0;i<80;i++)vga[24*80+i]=0x0F20;cy=24;}
}
static void puts(const char*s){while(*s)putc(*s++);}
static void putu(u32 n,int base){char b[34];int i=0;if(!n)b[i++]='0';while(n){b[i++]="0123456789abcdef"[n%base];n/=base;}while(i)putc(b[--i]);}

/* ---- GDT ---- */
struct gde{u16 lo;u16 bl;u8 bm;u8 acc;u8 gr;u8 bh;}__attribute__((packed));
struct dtp{u16 lim;u32 base;}__attribute__((packed));
static struct gde gdt[3]; static struct dtp gdp;
extern void gdt_flush(u32);
static void gset(int i,u8 acc,u8 gr){gdt[i]=(struct gde){0xFFFF,0,0,acc,gr,0};}
static void gdt_init(void){gset(1,0x9A,0xCF);gset(2,0x92,0xCF);gdp.lim=sizeof gdt-1;gdp.base=(u32)gdt;gdt_flush((u32)&gdp);}

/* ---- IDT + PIC ---- */
struct ide{u16 lo;u16 sel;u8 z;u8 fl;u16 hi;}__attribute__((packed));
static struct ide idt[256]; static struct dtp idp;
extern void idt_load(u32); extern void irq0(void); extern void irq1(void);
static void iset(int n,void(*h)(void)){u32 a=(u32)h;idt[n]=(struct ide){a&0xFFFF,0x08,0,0x8E,a>>16};}
static void pic_init(void){
  outb(0x20,0x11);outb(0xA0,0x11);outb(0x21,32);outb(0xA1,40);outb(0x21,4);outb(0xA1,2);
  outb(0x21,1);outb(0xA1,1);outb(0x21,0xFC);outb(0xA1,0xFF);}
static void pit_init(u32 hz){u32 d=1193182/hz;outb(0x43,0x36);outb(0x40,d&0xFF);outb(0x40,d>>8);}

static volatile u32 ticks;
static char line[80]; static int ll; static volatile int ready;
static const char map[128]={0,27,'1','2','3','4','5','6','7','8','9','0','-','=','\b','\t','q','w','e','r','t','y','u','i','o','p','[',']','\n',0,'a','s','d','f','g','h','j','k','l',';','\'','`',0,'\\','z','x','c','v','b','n','m',',','.','/',0,'*',0,' '};
void isr_handler(u32 n){
  if(n==0)ticks++;
  else if(n==1){u8 sc=inb(0x60);if(!(sc&0x80)&&sc<128&&map[sc]){char c=map[sc];
    if(c=='\n'){putc('\n');line[ll]=0;ready=1;}
    else if(c=='\b'){if(ll){ll--;putc('\b');}}
    else if(ll<78){line[ll++]=c;putc(c);}}}
  outb(0x20,0x20);}

/* ---- memory ---- */
struct mbi{u32 flags,mem_lower,mem_upper,boot_dev,cmdline,mods_count,mods_addr,sym[4],mmap_length,mmap_addr;};
struct mme{u32 size;u64 addr;u64 len;u32 type;}__attribute__((packed));
extern char _end;
#define MAXF 32768
static u8 frames[MAXF/8]; static u32 nframes, free_frames;
static void fset(u32 i,int v){if(v)frames[i/8]|=1<<(i%8);else frames[i/8]&=~(1<<(i%8));}
static int fget(u32 i){return frames[i/8]>>(i%8)&1;}
static void mem_init(struct mbi*m){
  for(u32 i=0;i<MAXF/8;i++)frames[i]=0xFF;
  if(!(m->flags&64)){puts("no memory map\n");return;}
  struct mme*e=(struct mme*)m->mmap_addr;
  for(;(u32)e<m->mmap_addr+m->mmap_length;e=(struct mme*)((u32)e+e->size+4)){
    puts("  region ");putu((u32)e->addr,16);puts(" len ");putu((u32)e->len/1024,10);puts("K ");puts(e->type==1?"usable\n":"reserved\n");
    if(e->type==1&&e->addr<0xFFFFFFFFull)
      for(u64 a=e->addr;a+4096<=e->addr+e->len&&a/4096<MAXF;a+=4096){fset(a/4096,0);}}
  u32 kend=((u32)&_end+4095)/4096+16; /* kernel + 64K slack */
  for(u32 i=0;i<kend;i++)fset(i,1);
  for(u32 i=0;i<MAXF;i++){if(!fget(i))free_frames++;} nframes=MAXF;}
static u32 frame_alloc(void){for(u32 i=0;i<MAXF;i++)if(!fget(i)){fset(i,1);free_frames--;return i*4096;}return 0;}

/* ---- shell ---- */
static int eq(const char*a,const char*b){while(*a&&*a==*b){a++;b++;}return *a==*b;}
static void prompt(void){puts("lumen> ");}
static void run(void){
  if(eq(line,"help"))puts("help ticks mem alloc uname clear halt\n");
  else if(eq(line,"ticks")){putu(ticks,10);puts(" ticks (100 Hz)\n");}
  else if(eq(line,"mem")){putu(free_frames*4,10);puts(" KiB free\n");}
  else if(eq(line,"alloc")){u32 f=frame_alloc();puts("frame at ");putu(f,16);putc('\n');}
  else if(eq(line,"uname"))puts("Lumen 0.1 i386 (own kernel, not Linux)\n");
  else if(eq(line,"clear")){for(int i=0;i<80*25;i++)vga[i]=0x0F20;cx=cy=0;}
  else if(eq(line,"halt")){puts("bye\n");outb(0x604,0x00);outb(0x605,0x20);for(;;)__asm__("hlt");}
  else if(line[0])puts("unknown command\n");
  ll=0;ready=0;prompt();}

void kmain(u32 magic,struct mbi*m){
  serial_init();
  for(int i=0;i<80*25;i++)vga[i]=0x0F20;
  puts("Lumen 0.1 - an original kernel\n");
  if(magic!=0x2BADB002){puts("not booted by a Multiboot loader\n");for(;;)__asm__("hlt");}
  gdt_init();
  idp.lim=sizeof idt-1;idp.base=(u32)idt;iset(32,irq0);iset(33,irq1);idt_load((u32)&idp);
  pic_init();pit_init(100);
  puts("memory map:\n");mem_init(m);
  puts("free: ");putu(free_frames*4,10);puts(" KiB\n");
  __asm__ volatile("sti");
  u32 t=ticks;while(ticks<t+10)__asm__("hlt");
  puts("timer ok: ");putu(ticks,10);puts(" ticks\n");
  puts("type help\n");prompt();
  for(;;){__asm__("hlt");if(ready)run();}
}
