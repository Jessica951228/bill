import tkinter as tk
from gui_interface import AccountingApp

def main():
    """主程式入口"""
    print("🚀 啟動記帳本應用程式...")
    
    # 建立主視窗
    root = tk.Tk()
    
    # 建立應用程式
    app = AccountingApp(root)
    
    # 啟動程式
    root.mainloop()
    
    print("👋 記帳本應用程式已關閉")

if __name__ == "__main__":
    main()