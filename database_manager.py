#python main.py
import sqlite3
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name="accounts.db"):
        """
        初始化資料庫管理器
        db_name: 資料庫檔案名稱
        """
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """建立資料庫表格"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # 建立記帳記錄表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                type TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_record(self, record_type, category, amount, description=""):
        """
        新增記帳記錄
        record_type: 'income' 或 'expense'
        category: 分類（如：食物、交通）
        amount: 金額
        description: 備註
        """
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        date = datetime.now().strftime("%Y-%m-%d")
        
        cursor.execute('''
            INSERT INTO records (date, type, category, amount, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (date, record_type, category, amount, description))
        
        conn.commit()
        conn.close()
    
    def get_all_records(self):
        """取得所有記錄"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM records ORDER BY date DESC')
        records = cursor.fetchall()
        
        conn.close()
        return records
    
    def get_balance(self):
        """計算總餘額"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # 計算總收入
        cursor.execute('SELECT SUM(amount) FROM records WHERE type = "income"')
        income = cursor.fetchone()[0] or 0
        
        # 計算總支出
        cursor.execute('SELECT SUM(amount) FROM records WHERE type = "expense"')
        expense = cursor.fetchone()[0] or 0
        
        conn.close()
        return income - expense
    
    def get_category_summary(self, record_type):
        """取得分類統計"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT category, SUM(amount) 
            FROM records 
            WHERE type = ? 
            GROUP BY category
        ''', (record_type,))
        
        result = cursor.fetchall()
        conn.close()
        return result
    
    def delete_record(self, record_id):
        """刪除指定記錄"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM records WHERE id = ?', (record_id,))
        
        conn.commit()
        conn.close()
    
    def clear_all_records(self):
        """清空所有記錄"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM records')
        
        conn.commit()
        conn.close()