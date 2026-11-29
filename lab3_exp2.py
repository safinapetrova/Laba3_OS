import numpy as np
import time

N = 8192
REPEATS = 3

print(f"Размер матрицы: {N} x {N}")
print(f"Объём памяти: {N * N * 4 / (1024*1024):.0f} МБ")
print(f"Расстояние между элементами в строке: 4 байта")
print(f"Расстояние между элементами в столбце: {N * 4} байт ({N * 4 / 1024:.0f} КБ)")
print(f"Элементов в одной странице (4 КБ): {4096 // 4}")
print()

print("Создание и заполнение матрицы...")
a = np.arange(N * N, dtype=np.int32).reshape(N, N)
print(f"Матрица создана. Сумма всех элементов (проверка): {a.sum()}")
print()

print("--- Обход по строкам ---")
row_times = []
for rep in range(REPEATS):
    t0 = time.perf_counter()
    s = 0
    for i in range(N):
        s += a[i, :].sum()
    t1 = time.perf_counter()
    row_times.append((t1 - t0) * 1000)
    print(f"  Повтор {rep + 1}: {row_times[-1]:.2f} мс, сумма = {s}")

row_avg = sum(row_times) / len(row_times)
print(f"  Среднее время по строкам: {row_avg:.2f} мс")
print()

print("--- Обход по столбцам ---")
col_times = []
for rep in range(REPEATS):
    t0 = time.perf_counter()
    s = 0
    for j in range(N):
        s += a[:, j].sum()
    t1 = time.perf_counter()
    col_times.append((t1 - t0) * 1000)
    print(f"  Повтор {rep + 1}: {col_times[-1]:.2f} мс, сумма = {s}")

col_avg = sum(col_times) / len(col_times)
print(f"  Среднее время по столбцам: {col_avg:.2f} мс")
print()

print("=" * 50)
print(f"Среднее по строкам:   {row_avg:.2f} мс")
print(f"Среднее по столбцам:  {col_avg:.2f} мс")
print(f"Во сколько раз медленнее: {col_avg / row_avg:.2f}x")
