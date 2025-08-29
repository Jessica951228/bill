import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from database_manager import DatabaseManager

class AccountingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("我的記帳本 💰")
        self.root.geometry("800x600")
        
        # 建立資料庫管理器
        self.db = DatabaseManager()
        
        # 建立界面
        self.create_widgets()
        
        # 更新顯示
        self.refresh_data()
    
    def create_widgets(self):
        """建立所有界面元件"""
        
        # 主標題
        title = tk.Label(self.root, text="💰 我的記帳本", 
                        font=("Arial", 20, "bold"))
        title.pack(pady=10)
        
        # 餘額顯示
        self.balance_frame = tk.Frame(self.root)
        self.balance_frame.pack(pady=10)
        
        self.balance_label = tk.Label(self.balance_frame, 
                                    text="目前餘額: $0", 
                                    font=("Arial", 16),
                                    fg="blue")
        self.balance_label.pack()
        
        # 新增記錄區域
        self.create_input_section()
        
        # 記錄顯示區域
        self.create_records_section()
        
        # 按鈕區域
        self.create_buttons()
    
    def create_input_section(self):
        """建立輸入區域"""
        input_frame = tk.LabelFrame(self.root, text="新增記錄", 
                                  font=("Arial", 12, "bold"))
        input_frame.pack(pady=10, padx=20, fill="x")
        
        # 第一行：類型和分類
        row1 = tk.Frame(input_frame)
        row1.pack(pady=5, fill="x")
        
        tk.Label(row1, text="類型:").pack(side="left")
        self.type_var = tk.StringVar(value="expense")
        tk.Radiobutton(row1, text="支出", variable=self.type_var, 
                      value="expense").pack(side="left", padx=10)
        tk.Radiobutton(row1, text="收入", variable=self.type_var, 
                      value="income").pack(side="left")
        
        tk.Label(row1, text="分類:").pack(side="left", padx=(20,5))
        self.category_var = tk.StringVar()
        category_combo = ttk.Combobox(row1, textvariable=self.category_var)
        category_combo['values'] = ('食物', '交通', '娛樂', '購物', '醫療', 
                                   '薪水', '獎金', '其他')
        category_combo.pack(side="left", padx=5)
        
        # 第二行：金額和備註
        row2 = tk.Frame(input_frame)
        row2.pack(pady=5, fill="x")
        
        tk.Label(row2, text="金額:").pack(side="left")
        self.amount_var = tk.StringVar()
        tk.Entry(row2, textvariable=self.amount_var, width=10).pack(side="left", padx=5)
        
        tk.Label(row2, text="備註:").pack(side="left", padx=(20,5))
        self.description_var = tk.StringVar()
        tk.Entry(row2, textvariable=self.description_var, width=30).pack(side="left", padx=5)
        
        # 新增按鈕
        tk.Button(input_frame, text="新增記錄", 
                 command=self.add_record,
                 bg="lightcoral").pack(pady=10)
    
    def create_records_section(self):
        """建立記錄顯示區域"""
        records_frame = tk.LabelFrame(self.root, text="最近記錄", 
                                    font=("Arial", 12, "bold"))
        records_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # 建立表格
        columns = ("日期", "類型", "分類", "金額", "備註")
        self.tree = ttk.Treeview(records_frame, columns=columns, show="headings")
        
        # 設定欄位標題和寬度
        for col in columns:
            self.tree.heading(col, text=col)
        
        # 調整欄位寬度
        self.tree.column("日期", width=100)
        self.tree.column("類型", width=60)
        self.tree.column("分類", width=80)
        self.tree.column("金額", width=100)
        self.tree.column("備註", width=150)
        
        # 加入滾動條
        scrollbar = ttk.Scrollbar(records_frame, orient="vertical", 
                                command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 右鍵選單
        self.create_context_menu()
    
    def create_buttons(self):
        """建立功能按鈕"""
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="📊 支出分析", 
                 command=self.show_expense_chart,
                 bg="lightblue").pack(side="left", padx=5)
        
        tk.Button(button_frame, text="📈 收入分析", 
                 command=self.show_income_chart,
                 bg="lightgreen").pack(side="left", padx=5)
        
        tk.Button(button_frame, text="🗑️ 刪除選中記錄", 
                 command=self.delete_selected_record,
                 bg="lightcoral").pack(side="left", padx=5)
        
        tk.Button(button_frame, text="🧹 清空所有記錄", 
                 command=self.clear_all_records,
                 bg="orange").pack(side="left", padx=5)
        
        tk.Button(button_frame, text="🔄 重新整理", 
                 command=self.refresh_data,
                 bg="lightyellow").pack(side="left", padx=5)
    
    def create_context_menu(self):
        """建立右鍵選單"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="刪除此記錄", command=self.delete_selected_record)
        
        # 綁定右鍵事件
        self.tree.bind("<Button-3>", self.show_context_menu)  # Windows/Linux
        self.tree.bind("<Button-2>", self.show_context_menu)  # Mac
    
    def show_context_menu(self, event):
        """顯示右鍵選單"""
        # 選中點擊的項目
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)
    
    def delete_selected_record(self):
        """刪除選中的記錄"""
        selected_items = self.tree.selection()
        
        if not selected_items:
            messagebox.showwarning("提醒", "請先選擇要刪除的記錄！")
            return
        
        # 確認刪除
        result = messagebox.askyesno("確認刪除", 
                                   f"確定要刪除選中的 {len(selected_items)} 筆記錄嗎？\n\n此操作無法復原！")
        
        if result:
            try:
                # 取得記錄 ID 並刪除
                for item in selected_items:
                    values = self.tree.item(item)['values']
                    # 從資料庫中找到對應的記錄 ID
                    records = self.db.get_all_records()
                    for record in records:
                        # 比對日期、類型、分類、金額
                        type_text = "收入" if record[2] == "income" else "支出"
                        if (record[1] == values[0] and  # 日期
                            type_text == values[1] and   # 類型
                            record[3] == values[2] and   # 分類
                            f"${record[4]:,.0f}" == values[3]):  # 金額
                            self.db.delete_record(record[0])
                            break
                
                self.refresh_data()
                messagebox.showinfo("成功", "記錄已刪除！")
                
            except Exception as e:
                messagebox.showerror("錯誤", f"刪除失敗：{str(e)}")
    
    def clear_all_records(self):
        """清空所有記錄"""
        # 二次確認
        result = messagebox.askyesno("⚠️ 危險操作", 
                                   "確定要清空所有記錄嗎？\n\n這將刪除所有的收入和支出記錄！\n此操作無法復原！")
        
        if result:
            # 再次確認
            final_confirm = messagebox.askyesno("最後確認", 
                                              "真的確定要清空所有記錄嗎？\n\n請再次確認，此操作無法復原！")
            
            if final_confirm:
                try:
                    self.db.clear_all_records()
                    self.refresh_data()
                    messagebox.showinfo("完成", "所有記錄已清空！")
                except Exception as e:
                    messagebox.showerror("錯誤", f"清空失敗：{str(e)}")
    
    def add_record(self):
        """新增記錄"""
        try:
            # 檢查輸入
            if not self.category_var.get():
                messagebox.showerror("錯誤", "請選擇分類！")
                return
            
            if not self.amount_var.get():
                messagebox.showerror("錯誤", "請輸入金額！")
                return
            
            amount = float(self.amount_var.get())
            if amount <= 0:
                messagebox.showerror("錯誤", "金額必須大於 0！")
                return
            
            # 新增到資料庫
            self.db.add_record(
                self.type_var.get(),
                self.category_var.get(),
                amount,
                self.description_var.get()
            )
            
            # 清空輸入欄位
            self.amount_var.set("")
            self.description_var.set("")
            
            # 重新整理顯示
            self.refresh_data()
            
            messagebox.showinfo("成功", "記錄已新增！")
            
        except ValueError:
            messagebox.showerror("錯誤", "金額格式不正確！")
        except Exception as e:
            messagebox.showerror("錯誤", f"發生錯誤：{str(e)}")
    
    def refresh_data(self):
        """重新整理資料顯示"""
        # 更新餘額
        balance = self.db.get_balance()
        color = "green" if balance >= 0 else "red"
        self.balance_label.config(text=f"目前餘額: ${balance:,.0f}", fg=color)
        
        # 更新記錄表格
        # 清空現有資料
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 載入新資料
        records = self.db.get_all_records()
        for record in records[:20]:  # 只顯示最新 20 筆
            # record 格式: (id, date, type, category, amount, description)
            type_text = "收入" if record[2] == "income" else "支出"
            self.tree.insert("", "end", values=(
                record[1],  # 日期
                type_text,  # 類型
                record[3],  # 分類
                f"${record[4]:,.0f}",  # 金額
                record[5]   # 備註
            ))
    
    def show_expense_chart(self):
        """顯示支出分析圖表"""
        # 取得支出分類資料
        expense_data = self.db.get_category_summary("expense")
        
        if not expense_data:
            messagebox.showinfo("提示", "還沒有支出記錄！")
            return
        
        # 建立圖表視窗
        chart_window = tk.Toplevel(self.root)
        chart_window.title("支出分析")
        chart_window.geometry("800x600")
        
        # 準備資料
        categories = [item[0] for item in expense_data]
        amounts = [item[1] for item in expense_data]
        
        # 設定中文字體
        plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'Arial Unicode MS', 'SimHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 建立圓餅圖
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 使用更多顏色
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57', '#FF9FF3', '#54A0FF']
        
        wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%', 
                                         startangle=90, colors=colors[:len(categories)])
        
        # 設定字體大小
        for text in texts:
            text.set_fontsize(12)
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(10)
            autotext.set_weight('bold')
        
        ax.set_title("支出分類分析", fontsize=16, fontweight='bold', pad=20)
        
        # 加入金額資訊
        total = sum(amounts)
        info_text = f"總支出: ${total:,.0f}"
        ax.text(0, -1.3, info_text, ha='center', fontsize=12, 
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray"))
        
        plt.tight_layout()
        
        # 嵌入到 tkinter 視窗
        canvas = FigureCanvasTkAgg(fig, chart_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
    
    def show_income_chart(self):
        """顯示收入分析圖表"""
        # 取得收入分類資料
        income_data = self.db.get_category_summary("income")
        
        if not income_data:
            messagebox.showinfo("提示", "還沒有收入記錄！")
            return
        
        # 建立圖表視窗
        chart_window = tk.Toplevel(self.root)
        chart_window.title("收入分析")
        chart_window.geometry("800x600")
        
        # 準備資料
        categories = [item[0] for item in income_data]
        amounts = [item[1] for item in income_data]
        
        # 設定中文字體
        plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'Arial Unicode MS', 'SimHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 建立圓餅圖
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 使用綠色系顏色
        colors = ['#2ECC71', '#27AE60', '#58D68D', '#82E0AA', '#A9DFBF', '#D5F4E6']
        
        wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%', 
                                         startangle=90, colors=colors[:len(categories)])
        
        # 設定字體大小
        for text in texts:
            text.set_fontsize(12)
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(10)
            autotext.set_weight('bold')
        
        ax.set_title("收入分類分析", fontsize=16, fontweight='bold', pad=20)
        
        # 加入金額資訊
        total = sum(amounts)
        info_text = f"總收入: ${total:,.0f}"
        ax.text(0, -1.3, info_text, ha='center', fontsize=12, 
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray"))
        
        plt.tight_layout()
        
        # 嵌入到 tkinter 視窗
        canvas = FigureCanvasTkAgg(fig, chart_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)