import numpy as np
import pandas as pd
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText

class BondPricingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Оценка облигаций со стохастической процентной ставкой")
        self.root.geometry("1200x800")
        
        # Переменные для ввода данных
        self.n = tk.IntVar(value=10)
        self.T = tk.IntVar(value=10)
        self.r0 = tk.DoubleVar(value=5.0)
        self.sigma = tk.DoubleVar(value=10.0)
        self.t_expiry = tk.IntVar(value=4)
        self.k_expiry = tk.IntVar(value=5)
        self.E1 = tk.DoubleVar(value=70.0)
        self.E2 = tk.DoubleVar(value=80.0)
        
        self.create_widgets()
        
    def create_widgets(self):
        # Создаем фрейм для ввода параметров
        input_frame = ttk.LabelFrame(self.root, text="Входные параметры", padding="10")
        input_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)
        
        # Параметры модели
        row = 0
        ttk.Label(input_frame, text="Количество периодов (n):").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.n, width=15).grid(row=row, column=1, pady=5)
        
        row += 1
        ttk.Label(input_frame, text="Временной горизонт (T, лет):").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.T, width=15).grid(row=row, column=1, pady=5)
        
        row += 1
        ttk.Label(input_frame, text="Начальная ставка (r0, %):").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.r0, width=15).grid(row=row, column=1, pady=5)
        
        row += 1
        ttk.Label(input_frame, text="Волатильность (сигма, %):").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.sigma, width=15).grid(row=row, column=1, pady=5)
        
        row += 1
        ttk.Label(input_frame, text="Период экспирации форварда (t):").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.t_expiry, width=15).grid(row=row, column=1, pady=5)
        
        row += 1
        ttk.Label(input_frame, text="Период экспирации фьючерса (k):").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.k_expiry, width=15).grid(row=row, column=1, pady=5)
        
        row += 1
        ttk.Label(input_frame, text="Страйк 1 (E1, %):").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.E1, width=15).grid(row=row, column=1, pady=5)
        
        row += 1
        ttk.Label(input_frame, text="Страйк 2 (E2, %):").grid(row=row, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.E2, width=15).grid(row=row, column=1, pady=5)
        
        # Кнопка расчета
        row += 1
        ttk.Button(input_frame, text="Выполнить расчет", command=self.calculate).grid(row=row, column=0, columnspan=2, pady=20)
        
        # Фрейм для результатов
        results_frame = ttk.LabelFrame(self.root, text="Результаты расчета", padding="10")
        results_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)
        
        # Текстовое поле для вывода результатов
        self.results_text = ScrolledText(results_frame, wrap=tk.WORD, width=80, height=45, font=("Courier", 9))
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Настройка весов для растягивания
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        
    def calculate(self):
        try:
            # Получаем значения из полей ввода
            n = self.n.get()
            T = self.T.get()
            r0 = self.r0.get() / 100  # переводим в десятичную
            sigma = self.sigma.get() / 100  # переводим в десятичную
            t_expiry = self.t_expiry.get()
            k_expiry = self.k_expiry.get()
            E1 = self.E1.get()
            E2 = self.E2.get()
            
            # Проверка корректности ввода
            if t_expiry >= k_expiry:
                messagebox.showwarning("Предупреждение", 
                                       "Период экспирации форварда (t) должен быть меньше периода экспирации фьючерса (k)")
                return
            
            if k_expiry > n:
                messagebox.showwarning("Предупреждение", 
                                       "Период экспирации фьючерса (k) не может превышать общее количество периодов (n)")
                return
            
            # Выполняем расчет
            results = self.perform_calculation(n, T, r0, sigma, t_expiry, k_expiry, E1, E2)
            
            # Выводим результаты
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, results)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка при расчете:\n{str(e)}")
    
    def perform_calculation(self, n, T, r0, sigma, t_expiry, k_expiry, E1, E2):
        # Расчет параметров модели
        dt = T / n
        u = np.exp(sigma * np.sqrt(dt))
        d = 1 / u
        p = (np.exp(r0 * dt) - d) / (u - d)
        q = 1 - p
        
        # 1. Построение матрицы процентных ставок
        rates = np.zeros((n + 1, n + 1))
        for i in range(n + 1):
            for j in range(i + 1):
                rates[i, j] = r0 * (u ** j) * (d ** (i - j))
        
        # 2. Построение матрицы ZCB
        ZCB = np.zeros((n + 1, n + 1))
        for j in range(n + 1):
            ZCB[n, j] = 100
        
        for i in range(n - 1, -1, -1):
            for j in range(i + 1):
                expected_price = p * ZCB[i + 1, j + 1] + q * ZCB[i + 1, j]
                ZCB[i, j] = expected_price / (1 + rates[i, j])
        
        # 3. Цена форварда
        forward_prices = ZCB[t_expiry, :t_expiry + 1]
        
        # 4. Цена фьючерса
        futures = np.zeros((n + 1, n + 1))
        for j in range(k_expiry + 1):
            futures[k_expiry, j] = ZCB[k_expiry, j]
        
        for i in range(k_expiry - 1, -1, -1):
            for j in range(i + 1):
                futures[i, j] = p * futures[i + 1, j + 1] + q * futures[i + 1, j]
        
        # 5. Цена американского опциона
        def american_call_on_futures(futures_prices, strike, expiry_period):
            option = np.zeros((expiry_period + 1, expiry_period + 1))
            
            for j in range(expiry_period + 1):
                option[expiry_period, j] = max(futures_prices[expiry_period, j] - strike, 0)
            
            for i in range(expiry_period - 1, -1, -1):
                for j in range(i + 1):
                    continuation = p * option[i + 1, j + 1] + q * option[i + 1, j]
                    exercise = futures_prices[i, j] - strike
                    option[i, j] = max(continuation, exercise)
            
            return option[0, 0]
        
        price70 = american_call_on_futures(futures, E1, k_expiry)
        price80 = american_call_on_futures(futures, E2, k_expiry)
        
        # Формирование строки результатов
        results = []
        results.append("=" * 80)
        results.append("РЕЗУЛЬТАТЫ РАСЧЕТА")
        results.append("=" * 80)
        results.append("")
        
        results.append("ПАРАМЕТРЫ МОДЕЛИ:")
        results.append(f"  Количество периодов (n): {n}")
        results.append(f"  Временной горизонт (T): {T} лет")
        results.append(f"  Начальная ставка (r0): {r0*100:.2f}%")
        results.append(f"  Волатильность (σ): {sigma*100:.2f}%")
        results.append(f"  u = {u:.6f}")
        results.append(f"  d = {d:.6f}")
        results.append(f"  p = {p:.6f} (вероятность повышения)")
        results.append(f"  q = {q:.6f} (вероятность понижения)")
        results.append("")
        
        results.append("=" * 80)
        results.append("1. МАТРИЦА ПРОЦЕНТНЫХ СТАВОК (первые 10 периодов):")
        results.append("=" * 80)
        rates_df = pd.DataFrame(rates[:10, :10]).round(10)
        results.append(rates_df.to_string())
        results.append("")
        
        results.append("=" * 80)
        results.append("2. МАТРИЦА ЦЕН ZCB10 (первые 6 периодов):")
        results.append("=" * 80)
        zcb_df = pd.DataFrame(ZCB[:6, :6]).round(2)
        results.append(zcb_df.to_string())
        results.append("")
        results.append(f"Цена ZCB10 в момент 0: {ZCB[0, 0]:.2f}%")
        results.append("")
        
        results.append("=" * 80)
        results.append(f"3. ЦЕНА ФОРВАРДА НА ZCB10 (исполнение в момент t={t_expiry})")
        results.append("=" * 80)
        results.append(f"Цены форварда в момент t={t_expiry}:")
        for j in range(t_expiry + 1):
            results.append(f"  Узел ({t_expiry}, {j}): {forward_prices[j]:.2f}%")
        results.append(f"\nСредняя форвардная цена: {np.mean(forward_prices):.2f}%")
        results.append("")
        
        results.append("=" * 80)
        results.append(f"4. ЦЕНА ФЬЮЧЕРСА НА ZCB10 (исполнение в момент k={k_expiry})")
        results.append("=" * 80)
        results.append(f"Цена фьючерса в момент 0: {futures[0, 0]:.2f}%")
        results.append("")
        results.append(f"Матрица фьючерсных цен (первые {k_expiry+1} периодов):")
        futures_df = pd.DataFrame(futures[:k_expiry+1, :k_expiry+1]).round(2)
        results.append(futures_df.to_string())
        results.append("")
        
        results.append("=" * 80)
        results.append("5. ЦЕНА АМЕРИКАНСКОГО ОПЦИОНА КОЛЛ НА ФЬЮЧЕРС")
        results.append("=" * 80)
        results.append(f"Цена американского опциона колл со страйком {E1}%: {price70:.4f}%")
        results.append(f"Цена американского опциона колл со страйком {E2}%: {price80:.4f}%")
        results.append("")
        
        results.append("=" * 80)
        results.append("СРАВНИТЕЛЬНЫЙ АНАЛИЗ")
        results.append("=" * 80)
        results.append(f"Форвардная цена (t={t_expiry}): {forward_prices[0]:.2f}%")
        results.append(f"Фьючерсная цена (k={k_expiry}): {futures[0, 0]:.2f}%")
        
        return "\n".join(results)

def main():
    root = tk.Tk()
    app = BondPricingApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()