"""スクリーンショット範囲選択ユーティリティ"""
import tkinter as tk
from typing import Optional, Tuple


def select_region() -> Optional[Tuple[int, int, int, int]]:
    """
    マウスで範囲を選択する
    
    Returns:
        選択された範囲 (x, y, width, height) または None（キャンセル時）
    """
    root = tk.Tk()
    root.attributes('-fullscreen', True)
    root.attributes('-alpha', 0.3)
    root.attributes('-topmost', True)
    root.configure(bg='black')
    root.overrideredirect(True)
    
    canvas = tk.Canvas(root, highlightthickness=0, bg='black')
    canvas.pack(fill=tk.BOTH, expand=True)
    
    # 選択範囲の座標
    start_x = start_y = end_x = end_y = 0
    rect_id = None
    is_dragging = False
    result = {'cancelled': False}
    
    def on_button_press(event):
        nonlocal start_x, start_y, is_dragging, rect_id
        start_x = event.x
        start_y = event.y
        is_dragging = True
        if rect_id:
            canvas.delete(rect_id)
    
    def on_button_release(event):
        nonlocal is_dragging
        is_dragging = False
        if rect_id:
            root.quit()
    
    def on_motion(event):
        nonlocal end_x, end_y, rect_id
        if is_dragging:
            end_x = event.x
            end_y = event.y
            
            if rect_id:
                canvas.delete(rect_id)
            
            # 選択範囲を描画
            x1, y1 = min(start_x, end_x), min(start_y, end_y)
            x2, y2 = max(start_x, end_x), max(start_y, end_y)
            
            # 選択範囲を赤枠で表示
            rect_id = canvas.create_rectangle(x1, y1, x2, y2, outline='red', width=3)
    
    def on_escape(event):
        result['cancelled'] = True
        root.quit()
    
    canvas.bind('<Button-1>', on_button_press)
    canvas.bind('<B1-Motion>', on_motion)
    canvas.bind('<ButtonRelease-1>', on_button_release)
    root.bind('<Escape>', on_escape)
    
    # 説明テキスト
    canvas.create_text(root.winfo_screenwidth() // 2, 50,
                      text='マウスでドラッグして範囲を選択してください（ESCでキャンセル）',
                      fill='white', font=('Arial', 16))
    
    root.focus_force()
    root.mainloop()
    root.destroy()
    
    # キャンセルされたか確認
    if result['cancelled'] or (start_x == 0 and start_y == 0 and end_x == 0 and end_y == 0):
        return None
    
    x = min(start_x, end_x)
    y = min(start_y, end_y)
    width = abs(end_x - start_x)
    height = abs(end_y - start_y)
    
    # 最小サイズチェック
    if width < 10 or height < 10:
        return None
    
    return (x, y, width, height)
