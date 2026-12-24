import numpy as np

# Генератор случайных чисел с фиксированным seed
rng = np.random.default_rng(42)


# 1. Одномерный массив из 15 случайных целых чисел от 1 до 100

array = rng.integers(1, 101, size=15)

print("1. Массив:")
print(array)

print("Форма массива:", array.shape)
print("Тип данных:", array.dtype)
print("Количество элементов:", array.size)


# 2. Значения больше 50 с помощью булевой индексации

values_over_50 = array[array > 50]

count_over_50 = values_over_50.size
share_over_50 = count_over_50 / array.size

print("\n2. Значения больше 50:")
print(values_over_50)

print("Количество значений больше 50:", count_over_50)
print("Доля от общего количества:", share_over_50)
print("Доля в процентах:", share_over_50 * 100, "%")


# 3. Время ответа оператора поддержки

response_seconds = rng.integers(30, 301, size=10)

# Перевод секунд в минуты одной строкой, без цикла
response_minutes = response_seconds / 60

print("\n3. Время ответа в секундах:")
print(response_seconds)

print("Время ответа в минутах:")
print(response_minutes)

print("Среднее время:", response_minutes.mean(), "мин.")
print("Минимальное время:", response_minutes.min(), "мин.")
print("Максимальное время:", response_minutes.max(), "мин.")


# 4. Матрица 4×3: 4 студента и 3 оценки

grades = rng.integers(1, 6, size=(4, 3))

print("\n4. Матрица оценок:")
print(grades)

# Средняя оценка каждого студента
student_average = grades.mean(axis=1)

# Средняя оценка по каждому предмету
subject_average = grades.mean(axis=0)

print("Средняя оценка каждого студента:")
print(student_average)

print("Средняя оценка по каждому предмету:")
print(subject_average)