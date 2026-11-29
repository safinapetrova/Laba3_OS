import mmap
import time

PAGESIZE = mmap.PAGESIZE
BLOCK_SIZE = 256 << 20

def read_proc_status():
    with open("/proc/self/status", "r") as f:
        for line in f:
            if line.startswith("VmSize:"):
                vmsize_kb = int(line.split()[1])
            elif line.startswith("VmRSS:"):
                vmrss_kb = int(line.split()[1])
    return vmsize_kb / 1024, vmrss_kb / 1024

def read_minor_faults():
    with open("/proc/self/stat", "r") as f:
        text = f.read()
    tail = text[text.rfind(")") + 2:].split()
    return int(tail[7])

def print_mem(label, prev_faults):
    vmsize, rss = read_proc_status()
    faults = read_minor_faults()
    delta = faults - prev_faults
    print(f"{label:30s} VmSize={vmsize:8.2f} МиБ  RSS={rss:8.2f} МиБ  "
          f"minor_faults={faults:10d}  (прирост={delta})")
    return faults

print(f"Размер страницы: {PAGESIZE} байт")
print(f"Размер блока:    {BLOCK_SIZE} байт ({BLOCK_SIZE // (1024*1024)} МиБ)")
print(f"Число страниц:   {BLOCK_SIZE // PAGESIZE}")
print()

print("--- Начало ---")
faults = read_minor_faults()
faults = print_mem("Начало", faults)

block = mmap.mmap(-1, BLOCK_SIZE,
                  flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS,
                  prot=mmap.PROT_READ | mmap.PROT_WRITE)
print("\n--- После выделения (mmap) ---")
faults = print_mem("После выделения", faults)

print("\n--- Первое чтение ---")
t0 = time.perf_counter()
checksum = 0
for i in range(0, BLOCK_SIZE, PAGESIZE):
    checksum += block[i]
t1 = time.perf_counter()
print(f"Контрольная сумма чтения: {checksum}")
print(f"Время чтения: {(t1 - t0) * 1000:.2f} мс")
faults = print_mem("После первого чтения", faults)

print("\n--- Первая запись (значение 1) ---")
t0 = time.perf_counter()
for i in range(0, BLOCK_SIZE, PAGESIZE):
    block[i] = 1
t1 = time.perf_counter()
print(f"Время записи: {(t1 - t0) * 1000:.2f} мс")
faults = print_mem("После первой записи", faults)

print("\n--- Повторная запись (значение 2) ---")
t0 = time.perf_counter()
for i in range(0, BLOCK_SIZE, PAGESIZE):
    block[i] = 2
t1 = time.perf_counter()
print(f"Время записи: {(t1 - t0) * 1000:.2f} мс")
faults = print_mem("После повторной записи", faults)

check_positions = [0, PAGESIZE, 2 * PAGESIZE, BLOCK_SIZE - PAGESIZE]
print("\nПроверка записанных значений:")
for pos in check_positions:
    print(f"  блок[{pos}] = {block[pos]}")
assert all(block[pos] == 2 for pos in check_positions), "запись не дошла до памяти"
print("  Все проверенные позиции содержат 2")

block.close()
print("\n--- После освобождения ---")
print_mem("После освобождения", faults)
