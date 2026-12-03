# -*- coding: utf-8 -*-
"""
汉语词汇库 / Chinese Vocabulary Library
Windows desktop MVP. Python 3.10+; uses only the standard library.
Data is stored in vocab.db beside this file.
"""
import csv
import sqlite3
import random
import re
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
DB_PATH = APP_DIR / "vocab.db"

SEED = [
    # HSK starter sample (illustrative level tags; verify against chosen HSK syllabus before production use)
    ("你好","nǐ hǎo","Xin chào","HSK1","Giao tiếp","Cụm từ","你好！很高兴认识你。","Xin chào! Rất vui được gặp bạn."),
    ("谢谢","xièxie","Cảm ơn","HSK1","Giao tiếp","Động từ","谢谢你的帮助。","Cảm ơn sự giúp đỡ của bạn."),
    ("工作","gōngzuò","Công việc; làm việc","HSK1","Công việc","Danh từ/Động từ","我在工厂工作。","Tôi làm việc ở nhà máy."),
    ("学习","xuéxí","Học tập","HSK1","Học tập","Động từ","我每天学习汉语。","Tôi học tiếng Trung mỗi ngày."),
    ("公司","gōngsī","Công ty","HSK2","Công việc","Danh từ","我们公司有三个工厂。","Công ty chúng tôi có ba nhà máy."),
    ("检查","jiǎnchá","Kiểm tra","HSK2","Chất lượng","Động từ","请检查产品外观。","Vui lòng kiểm tra ngoại quan sản phẩm."),
    ("问题","wèntí","Vấn đề; lỗi","HSK2","Chất lượng","Danh từ","发现问题后要及时反馈。","Sau khi phát hiện vấn đề phải phản hồi kịp thời."),
    ("材料","cáiliào","Vật liệu; nguyên vật liệu","HSK3","Vật liệu","Danh từ","请确认材料是否正确。","Vui lòng xác nhận vật liệu có chính xác không."),
    ("生产","shēngchǎn","Sản xuất","HSK3","Sản xuất","Động từ/Danh từ","生产线正在生产新款产品。","Chuyền sản xuất đang sản xuất mẫu mới."),
    ("质量","zhìliàng","Chất lượng","HSK3","Chất lượng","Danh từ","我们需要提高产品质量。","Chúng ta cần nâng cao chất lượng sản phẩm."),
    ("设备","shèbèi","Thiết bị","HSK4","Máy móc","Danh từ","设备需要定期保养。","Thiết bị cần được bảo dưỡng định kỳ."),
    ("原因","yuányīn","Nguyên nhân","HSK4","Chất lượng","Danh từ","请分析不良发生的原因。","Vui lòng phân tích nguyên nhân phát sinh lỗi."),
    ("改善","gǎishàn","Cải thiện; cải tiến","HSK4","Chất lượng","Động từ","我们要持续改善制程。","Chúng ta phải liên tục cải tiến quy trình."),
    ("标准","biāozhǔn","Tiêu chuẩn","HSK4","Chất lượng","Danh từ","所有产品必须符合标准。","Tất cả sản phẩm phải phù hợp tiêu chuẩn."),
    ("异常","yìcháng","Bất thường; bất thường phát sinh","HSK5","Chất lượng","Danh từ/Tính từ","发现异常时立即停机。","Khi phát hiện bất thường, lập tức dừng máy."),
    ("分析","fēnxī","Phân tích","HSK5","Chất lượng","Động từ/Danh từ","请分析这批产品的不良数据。","Vui lòng phân tích dữ liệu lỗi của lô hàng này."),
    # Shared factory terms
    ("工厂","gōngchǎng","Nhà máy; xưởng","Chuyên ngành","Nhà xưởng","Danh từ","这家工厂有五条生产线。","Nhà máy này có năm chuyền sản xuất."),
    ("车间","chējiān","Phân xưởng; xưởng sản xuất","Chuyên ngành","Nhà xưởng","Danh từ","请保持车间整洁。","Vui lòng giữ xưởng sản xuất sạch sẽ."),
    ("生产线","shēngchǎnxiàn","Dây chuyền sản xuất","Chuyên ngành","Sản xuất","Danh từ","生产线今天需要加班。","Hôm nay dây chuyền sản xuất cần tăng ca."),
    ("作业员","zuòyèyuán","Công nhân thao tác","Chuyên ngành","Nhân sự","Danh từ","作业员必须按照SOP操作。","Công nhân phải thao tác theo SOP."),
    ("工序","gōngxù","Công đoạn; quy trình công đoạn","Chuyên ngành","Quy trình","Danh từ","每道工序都要进行确认。","Mỗi công đoạn đều phải được xác nhận."),
    ("首件检查","shǒujiàn jiǎnchá","Kiểm tra sản phẩm đầu tiên","Chuyên ngành","Chất lượng","Danh từ","换线后要进行首件检查。","Sau khi đổi chuyền phải kiểm tra sản phẩm đầu tiên."),
    ("不良品","bùliángpǐn","Hàng lỗi; sản phẩm không đạt","Chuyên ngành","Chất lượng","Danh từ","不良品必须隔离。","Hàng lỗi phải được cách ly."),
    ("良品","liángpǐn","Hàng đạt; sản phẩm tốt","Chuyên ngành","Chất lượng","Danh từ","良品和不良品要分开放置。","Hàng đạt và hàng lỗi phải để riêng."),
    ("返工","fǎngōng","Làm lại; sửa công đoạn","Chuyên ngành","Chất lượng","Động từ/Danh từ","这批产品需要返工。","Lô sản phẩm này cần làm lại."),
    ("返修","fǎnxiū","Sửa chữa; sửa hàng lỗi","Chuyên ngành","Chất lượng","Động từ/Danh từ","返修后必须重新检查。","Sau khi sửa phải kiểm tra lại."),
    ("检验标准","jiǎnyàn biāozhǔn","Tiêu chuẩn kiểm tra","Chuyên ngành","Chất lượng","Danh từ","请按照检验标准执行。","Vui lòng thực hiện theo tiêu chuẩn kiểm tra."),
    ("抽样","chōuyàng","Lấy mẫu","Chuyên ngành","Chất lượng","Động từ/Danh từ","按照AQL要求抽样。","Lấy mẫu theo yêu cầu AQL."),
    ("缝纫","féngrèn","May; công đoạn may","Xưởng may","May","Động từ/Danh từ","缝纫线迹要保持均匀。","Đường may phải đều."),
    ("跳针","tiàozhēn","Bỏ mũi; sảy mũi","Xưởng may","Lỗi may","Danh từ","检查缝口是否有跳针。","Kiểm tra đường may có bị bỏ mũi không."),
    ("断线","duànxiàn","Đứt chỉ","Xưởng may","Lỗi may","Danh từ","缝纫过程中出现断线。","Trong quá trình may xuất hiện tình trạng đứt chỉ."),
    ("浮线","fúxiàn","Chỉ nổi","Xưởng may","Lỗi may","Danh từ","表面不能有明显浮线。","Bề mặt không được có chỉ nổi rõ rệt."),
    ("针距","zhēnjù","Mật độ mũi may; khoảng cách mũi kim","Xưởng may","Thông số may","Danh từ","针距要求为每英寸七到八针。","Yêu cầu mật độ may là 7–8 mũi mỗi inch."),
    ("裁剪","cáijiǎn","Cắt vải; cắt vật liệu","Xưởng may","Cắt","Động từ/Danh từ","裁剪尺寸必须准确。","Kích thước cắt phải chính xác."),
    ("面料","miànliào","Vải; vật liệu mặt","Xưởng may","Vật liệu","Danh từ","面料颜色要一致。","Màu vải phải đồng nhất."),
    ("辅料","fǔliào","Phụ liệu","Xưởng may","Vật liệu","Danh từ","请确认辅料规格。","Vui lòng xác nhận quy cách phụ liệu."),
    ("鞋面","xiémiàn","Thân giày; mũ giày","Xưởng giày","Bộ phận giày","Danh từ","鞋面不能有明显划伤。","Thân giày không được có vết xước rõ rệt."),
    ("鞋底","xiédǐ","Đế giày","Xưởng giày","Bộ phận giày","Danh từ","鞋底需要进行粘合测试。","Đế giày cần được kiểm tra độ bám dính."),
    ("贴合","tiēhé","Ép dính; dán kết hợp","Xưởng giày","Quy trình","Động từ","鞋面与鞋底贴合不牢。","Thân giày và đế giày ép dính không chắc."),
    ("脱胶","tuōjiāo","Bong keo","Xưởng giày","Lỗi giày","Danh từ","检查鞋底边缘是否脱胶。","Kiểm tra mép đế giày có bị bong keo không."),
    ("压合","yāhé","Ép; ép kết dính","Xưởng giày","Quy trình","Động từ","压合时间和温度要受控。","Thời gian và nhiệt độ ép phải được kiểm soát."),
    ("钢材","gāngcái","Thép; vật liệu thép","Xưởng thép","Vật liệu","Danh từ","这批钢材需要复检。","Lô thép này cần được kiểm tra lại."),
    ("钢板","gāngbǎn","Tấm thép","Xưởng thép","Vật liệu","Danh từ","钢板表面不能有锈蚀。","Bề mặt tấm thép không được bị gỉ."),
    ("轧制","zházhì","Cán thép","Xưởng thép","Quy trình","Động từ/Danh từ","轧制温度必须稳定。","Nhiệt độ cán phải ổn định."),
    ("焊接","hànjiē","Hàn","Xưởng thép","Quy trình","Động từ/Danh từ","焊接处需要进行外观检查。","Vị trí hàn cần được kiểm tra ngoại quan."),
    ("氧化","yǎnghuà","Ôxy hóa","Xưởng thép","Lỗi vật liệu","Động từ/Danh từ","表面出现氧化现象。","Bề mặt xuất hiện hiện tượng ôxy hóa."),
    ("裂纹","lièwén","Vết nứt; rạn nứt","Xưởng thép","Lỗi vật liệu","Danh từ","钢材表面发现裂纹。","Phát hiện vết nứt trên bề mặt thép."),
    ("毛刺","máocì","Ba via; bavia","Xưởng thép","Lỗi gia công","Danh từ","切口边缘有毛刺。","Mép vết cắt có ba via."),
    ("尺寸偏差","chǐcùn piānchā","Sai lệch kích thước","Chuyên ngành","Lỗi chất lượng","Danh từ","尺寸偏差不能超过公差范围。","Sai lệch kích thước không được vượt phạm vi dung sai."),
    ("划伤","huáshāng","Vết trầy xước","Chuyên ngành","Lỗi ngoại quan","Danh từ","产品表面有划伤。","Bề mặt sản phẩm có vết trầy xước."),
    ("压痕","yāhén","Vết hằn; vết lõm do ép","Chuyên ngành","Lỗi ngoại quan","Danh từ","检查产品表面是否有压痕。","Kiểm tra bề mặt sản phẩm có vết hằn không."),
    ("气泡","qìpào","Bọt khí","Chuyên ngành","Lỗi vật liệu","Danh từ","材料内部有气泡。","Bên trong vật liệu có bọt khí."),
    ("起皱","qǐzhòu","Bị nhăn; phát sinh nếp nhăn","Chuyên ngành","Lỗi ngoại quan","Động từ","布料表面出现起皱现象。","Bề mặt vải xuất hiện tình trạng nhăn."),
    ("SOP","SOP","Quy trình thao tác chuẩn","Chuyên ngành","Tài liệu","Danh từ/Viết tắt","作业员必须按照SOP操作。","Công nhân phải thao tác theo SOP."),
    ("AQL","AQL","Giới hạn chất lượng chấp nhận","Chuyên ngành","Kiểm hàng","Viết tắt","本次验货按照AQL标准抽样。","Lần kiểm hàng này lấy mẫu theo tiêu chuẩn AQL."),
    ("DPPM","DPPM","Số lỗi trên một triệu sản phẩm","Chuyên ngành","Kiểm hàng","Viết tắt","我们需要降低DPPM。","Chúng ta cần giảm DPPM."),
]

FIELDS = ("chinese","pinyin","vietnamese","level","category","part_of_speech","example_zh","example_vi")

class VocabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("汉语词汇库 | Thư viện từ vựng tiếng Trung")
        self.root.geometry("1220x760")
        self.root.minsize(980, 620)
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.init_db()
        self.build_ui()
        self.refresh()
        self.reminder_window = None
        self.reminder_after_id = None
        self.current_reminder = None
        self.last_reminder_id = None
        self.root.after(1200, self.start_reminder)

    def init_db(self):
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS vocab (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chinese TEXT NOT NULL,
            pinyin TEXT NOT NULL DEFAULT '',
            vietnamese TEXT NOT NULL,
            level TEXT NOT NULL DEFAULT 'Chuyên ngành',
            category TEXT NOT NULL DEFAULT 'Khác',
            part_of_speech TEXT DEFAULT '',
            example_zh TEXT DEFAULT '',
            example_vi TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(chinese, category)
        )""")
        count = self.conn.execute("SELECT COUNT(*) FROM vocab").fetchone()[0]
        if count == 0:
            self.conn.executemany(
                """INSERT OR IGNORE INTO vocab
                (chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi)
                VALUES (?,?,?,?,?,?,?,?)""", SEED)
        self.conn.commit()

    def build_ui(self):
        style = ttk.Style()
        try: style.theme_use("vista")
        except tk.TclError: pass
        header = ttk.Frame(self.root, padding=(14,12))
        header.pack(fill="x")
        ttk.Label(header, text="汉语词汇库", font=("Microsoft YaHei UI", 20, "bold")).pack(side="left")
        ttk.Label(header, text="  HSK 1–5  ·  HSK 6–9 mở rộng  ·  Từ vựng chuyên ngành", 
                  font=("Segoe UI", 10)).pack(side="left", padx=12, pady=(8,0))
        toolbar = ttk.Frame(self.root, padding=(14,0,14,10))
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text="Tìm kiếm").pack(side="left")
        self.search_var = tk.StringVar()
        search = ttk.Entry(toolbar, textvariable=self.search_var, width=34)
        search.pack(side="left", padx=(6,12))
        search.bind("<KeyRelease>", lambda e: self.refresh())
        ttk.Label(toolbar, text="Cấp độ").pack(side="left")
        self.level_var = tk.StringVar(value="Tất cả")
        levels = ["Tất cả","HSK1","HSK2","HSK3","HSK4","HSK5","HSK6","HSK7","HSK8","HSK9","Chuyên ngành","Xưởng giày","Xưởng may","Xưởng thép"]
        level_box = ttk.Combobox(toolbar, textvariable=self.level_var, values=levels, state="readonly", width=14)
        level_box.pack(side="left", padx=6)
        level_box.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        ttk.Label(toolbar, text="Nhóm").pack(side="left", padx=(8,0))
        self.category_var = tk.StringVar(value="Tất cả")
        categories = ["Tất cả","Giao tiếp","Công việc","Nhà xưởng","Sản xuất","Quy trình","Máy móc","Vật liệu","May","Lỗi may","Bộ phận giày","Lỗi giày","Lỗi vật liệu","Chất lượng","Kiểm hàng"]
        cat_box = ttk.Combobox(toolbar, textvariable=self.category_var, values=categories, state="readonly", width=16)
        cat_box.pack(side="left", padx=6)
        cat_box.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        ttk.Button(toolbar, text="＋ Thêm từ", command=self.add_word).pack(side="right", padx=4)
        ttk.Button(toolbar, text="Tắt nhắc từ", command=self.stop_reminder).pack(side="right", padx=4)
        ttk.Button(toolbar, text="Bật nhắc từ", command=self.start_reminder).pack(side="right", padx=4)
        ttk.Button(toolbar, text="Xuất CSV", command=self.export_csv).pack(side="right", padx=4)
        ttk.Button(toolbar, text="Nhập CSV", command=self.import_csv).pack(side="right", padx=4)

        main = ttk.Frame(self.root, padding=(14,0,14,10))
        main.pack(fill="both", expand=True)
        columns = ("chinese","pinyin","vietnamese","level","category")
        self.tree = ttk.Treeview(main, columns=columns, show="headings", selectmode="browse")
        headings = {"chinese":"简体中文","pinyin":"Pinyin","vietnamese":"Tiếng Việt","level":"Cấp độ","category":"Chuyên mục"}
        widths = {"chinese":150,"pinyin":150,"vietnamese":330,"level":110,"category":170}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="w")
        yscroll = ttk.Scrollbar(main, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(main, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.tree.grid(row=0,column=0,sticky="nsew")
        yscroll.grid(row=0,column=1,sticky="ns")
        xscroll.grid(row=1,column=0,sticky="ew")
        main.rowconfigure(0,weight=1); main.columnconfigure(0,weight=1)
        self.tree.bind("<<TreeviewSelect>>", self.show_detail)
        self.tree.bind("<Double-1>", lambda e: self.edit_selected())

        detail = ttk.LabelFrame(self.root, text="Chi tiết từ vựng", padding=10)
        detail.pack(fill="x", padx=14, pady=(0,12))
        self.detail_text = tk.Text(detail, height=6, wrap="word", font=("Segoe UI", 10), relief="flat")
        self.detail_text.pack(fill="x")
        self.detail_text.configure(state="disabled")
        actions = ttk.Frame(self.root, padding=(14,0,14,12))
        actions.pack(fill="x")
        self.status = ttk.Label(actions, text="Nhắc từ tự động: bật khi mở ứng dụng · trả lời đúng sẽ nghỉ 1 phút")
        self.status.pack(side="left")
        ttk.Button(actions, text="Sửa từ đang chọn", command=self.edit_selected).pack(side="right", padx=4)
        ttk.Button(actions, text="Xóa từ đang chọn", command=self.delete_selected).pack(side="right", padx=4)

    def refresh(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        q = self.search_var.get().strip()
        level = self.level_var.get()
        cat = self.category_var.get()
        sql = "SELECT * FROM vocab WHERE 1=1"
        args = []
        if q:
            sql += " AND (chinese LIKE ? OR pinyin LIKE ? OR vietnamese LIKE ? OR example_zh LIKE ? OR example_vi LIKE ?)"
            args += [f"%{q}%"]*5
        if level != "Tất cả":
            if level == "Chuyên ngành":
                sql += " AND level='Chuyên ngành'"
            elif level.startswith("Xưởng "):
                sql += " AND level=?"; args.append(level)
            else:
                sql += " AND level=?"; args.append(level)
        if cat != "Tất cả":
            sql += " AND category=?"; args.append(cat)
        sql += " ORDER BY CASE WHEN level LIKE 'HSK%' THEN 0 ELSE 1 END, level, chinese"
        rows = self.conn.execute(sql,args).fetchall()
        for r in rows:
            self.tree.insert("", "end", iid=str(r["id"]), values=(r["chinese"],r["pinyin"],r["vietnamese"],r["level"],r["category"]))
        self.status.config(text=f"{len(rows)} từ vựng đang hiển thị  ·  Tổng cộng {self.conn.execute('SELECT COUNT(*) FROM vocab').fetchone()[0]} từ")

    def show_detail(self, _=None):
        sel = self.tree.selection()
        if not sel: return
        r = self.conn.execute("SELECT * FROM vocab WHERE id=?", (sel[0],)).fetchone()
        text = (f"{r['chinese']}  |  {r['pinyin']}\\nNghĩa: {r['vietnamese']}\\n"
                f"Cấp độ: {r['level']}  |  Nhóm: {r['category']}  |  Từ loại: {r['part_of_speech']}\\n"
                f"Ví dụ: {r['example_zh']}\\nDịch: {r['example_vi']}\\n"
                f"Ghi chú: {r['notes'] or '—'}")
        self.detail_text.configure(state="normal")
        self.detail_text.delete("1.0","end"); self.detail_text.insert("1.0",text)
        self.detail_text.configure(state="disabled")

    def selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Thông báo","Hãy chọn một từ trong danh sách.")
            return None
        return int(sel[0])

    def word_dialog(self, row=None):
        win = tk.Toplevel(self.root); win.title("Sửa từ vựng" if row else "Thêm từ vựng")
        win.transient(self.root); win.grab_set(); win.resizable(True, False)
        frame = ttk.Frame(win,padding=14); frame.pack(fill="both",expand=True)
        labels = [
            ("chinese","Chữ giản thể *"),("pinyin","Pinyin *"),("vietnamese","Nghĩa tiếng Việt *"),
            ("level","Cấp độ"),("category","Chuyên mục"),("part_of_speech","Từ loại"),
            ("example_zh","Ví dụ tiếng Trung"),("example_vi","Dịch ví dụ"),("notes","Ghi chú")
        ]
        vars = {}
        for i,(key,label) in enumerate(labels):
            ttk.Label(frame,text=label).grid(row=i,column=0,sticky="w",pady=4)
            var=tk.StringVar(value=(row[key] or "") if row else "")
            vars[key]=var
            if key=="level":
                widget=ttk.Combobox(frame,textvariable=var,values=["HSK1","HSK2","HSK3","HSK4","HSK5","HSK6","HSK7","HSK8","HSK9","Chuyên ngành","Xưởng giày","Xưởng may","Xưởng thép"],width=48)
                if not row: var.set("Chuyên ngành")
            elif key=="category":
                widget=ttk.Combobox(frame,textvariable=var,values=["Giao tiếp","Công việc","Nhà xưởng","Sản xuất","Quy trình","Máy móc","Vật liệu","May","Lỗi may","Bộ phận giày","Lỗi giày","Lỗi vật liệu","Chất lượng","Kiểm hàng","Khác"],width=48)
                if not row: var.set("Khác")
            else:
                widget=ttk.Entry(frame,textvariable=var,width=52)
            widget.grid(row=i,column=1,sticky="ew",pady=4)
        frame.columnconfigure(1,weight=1)
        def save():
            data={k:v.get().strip() for k,v in vars.items()}
            if not data["chinese"] or not data["vietnamese"]:
                messagebox.showwarning("Thiếu dữ liệu","Cần nhập chữ Trung và nghĩa tiếng Việt.",parent=win); return
            try:
                if row:
                    self.conn.execute("""UPDATE vocab SET chinese=?,pinyin=?,vietnamese=?,level=?,category=?,part_of_speech=?,example_zh=?,example_vi=?,notes=? WHERE id=?""",
                        tuple(data[k] for k in FIELDS)+ (data["notes"],row["id"]))
                else:
                    self.conn.execute("""INSERT INTO vocab (chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi,notes) VALUES (?,?,?,?,?,?,?,?,?)""",
                        tuple(data[k] for k in FIELDS)+(data["notes"],))
                self.conn.commit(); win.destroy(); self.refresh()
            except sqlite3.IntegrityError:
                messagebox.showerror("Trùng từ","Từ này đã tồn tại trong cùng chuyên mục.",parent=win)
        buttons=ttk.Frame(frame); buttons.grid(row=len(labels),column=0,columnspan=2,sticky="e",pady=(10,0))
        ttk.Button(buttons,text="Lưu",command=save).pack(side="right",padx=4)
        ttk.Button(buttons,text="Hủy",command=win.destroy).pack(side="right",padx=4)

    def add_word(self): self.word_dialog()

    def edit_selected(self):
        ident=self.selected_id()
        if ident is None:return
        row=self.conn.execute("SELECT * FROM vocab WHERE id=?",(ident,)).fetchone()
        self.word_dialog(row)

    def delete_selected(self):
        ident=self.selected_id()
        if ident is None:return
        if messagebox.askyesno("Xác nhận","Bạn chắc chắn muốn xóa từ này?"):
            self.conn.execute("DELETE FROM vocab WHERE id=?",(ident,)); self.conn.commit(); self.refresh()
            self.detail_text.configure(state="normal"); self.detail_text.delete("1.0","end"); self.detail_text.configure(state="disabled")

    def export_csv(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV UTF-8","*.csv")],initialfile="tu_vung_tieng_trung.csv")
        if not path:return
        rows=self.conn.execute("SELECT chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi,notes FROM vocab ORDER BY id").fetchall()
        headers=["chinese","pinyin","vietnamese","level","category","part_of_speech","example_zh","example_vi","notes"]
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f); w.writerow(headers)
            for r in rows:w.writerow([r[h] for h in headers])
        messagebox.showinfo("Hoàn tất",f"Đã xuất {len(rows)} từ.")

    def import_csv(self):
        path=filedialog.askopenfilename(filetypes=[("CSV","*.csv")])
        if not path:return
        added=0; skipped=0
        try:
            with open(path,"r",encoding="utf-8-sig",newline="") as f:
                reader=csv.DictReader(f)
                required={"chinese","vietnamese"}
                if not required.issubset(set(reader.fieldnames or [])):
                    raise ValueError("CSV cần ít nhất hai cột: chinese và vietnamese.")
                for item in reader:
                    vals=[item.get(k,"").strip() for k in FIELDS]
                    if not vals[0] or not vals[2]: skipped+=1; continue
                    try:
                        self.conn.execute("""INSERT INTO vocab (chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi,notes) VALUES (?,?,?,?,?,?,?,?,?)""",
                            tuple(vals)+(item.get("notes","").strip(),))
                        added+=1
                    except sqlite3.IntegrityError: skipped+=1
            self.conn.commit(); self.refresh()
            messagebox.showinfo("Nhập dữ liệu",f"Đã thêm: {added}\\nBỏ qua (trùng/thiếu): {skipped}")
        except Exception as e:
            messagebox.showerror("Lỗi nhập CSV",str(e))

    @staticmethod
    def normalize_answer(value):
        """Normalize answers without removing Vietnamese tone marks."""
        value = (value or "").strip().casefold()
        value = re.sub(r"[\s\u3000]+", "", value)
        value = re.sub(r"[，。！？、,.!?;；:：'\"“”‘’（）()\[\]{}]", "", value)
        return value

    def start_reminder(self):
        if self.reminder_window and self.reminder_window.winfo_exists():
            if self.reminder_after_id:
                self.root.after_cancel(self.reminder_after_id)
                self.reminder_after_id = None
            self.reminder_entry.configure(state="normal")
            self.show_random_reminder()
            return
        self.reminder_window = tk.Toplevel(self.root)
        win = self.reminder_window
        win.title("Nhắc từ vựng tiếng Trung")
        win.geometry("390x220")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        win.geometry(f"390x220+{max(0, sw-410)}+{max(0, sh-290)}")
        win.protocol("WM_DELETE_WINDOW", self.stop_reminder)

        outer = ttk.Frame(win, padding=12)
        outer.pack(fill="both", expand=True)
        top = ttk.Frame(outer)
        top.pack(fill="x")
        ttk.Label(top, text="NHẮC NHỚ TỪ VỰNG", font=("Segoe UI", 9, "bold")).pack(side="left")
        ttk.Button(top, text="Tạm tắt", command=self.stop_reminder).pack(side="right")
        self.reminder_prompt = ttk.Label(outer, text="Đang tải từ vựng...", font=("Microsoft YaHei UI", 17, "bold"),
                                         wraplength=350, justify="center", anchor="center")
        self.reminder_prompt.pack(fill="both", expand=True, pady=(8, 2))
        self.reminder_hint = ttk.Label(outer, text="", font=("Segoe UI", 9), foreground="#555555")
        self.reminder_hint.pack(fill="x")
        answer_row = ttk.Frame(outer)
        answer_row.pack(fill="x", pady=(8, 4))
        self.reminder_answer = tk.StringVar()
        self.reminder_entry = ttk.Entry(answer_row, textvariable=self.reminder_answer, font=("Segoe UI", 11))
        self.reminder_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.reminder_entry.bind("<Return>", lambda _e: self.check_reminder_answer())
        ttk.Button(answer_row, text="Trả lời", command=self.check_reminder_answer).pack(side="right")
        self.reminder_feedback = ttk.Label(outer, text="Nhập đáp án rồi nhấn Enter.", font=("Segoe UI", 9))
        self.reminder_feedback.pack(fill="x")
        self.show_random_reminder()

    def show_random_reminder(self):
        if not self.reminder_window or not self.reminder_window.winfo_exists():
            return
        rows = self.conn.execute("SELECT id,chinese,pinyin,vietnamese FROM vocab WHERE TRIM(chinese)<>'' AND TRIM(vietnamese)<>''").fetchall()
        if not rows:
            self.reminder_prompt.config(text="Chưa có từ vựng")
            self.reminder_hint.config(text="Hãy thêm từ hoặc nhập dữ liệu CSV.")
            return
        choices = [r for r in rows if r["id"] != self.last_reminder_id] or rows
        row = random.choice(choices)
        self.current_reminder = row
        self.last_reminder_id = row["id"]
        # Randomly test both directions: Chinese -> Vietnamese, or Vietnamese -> Chinese.
        self.reminder_direction = random.choice(("zh_to_vi", "vi_to_zh"))
        if self.reminder_direction == "zh_to_vi":
            self.reminder_prompt.config(text=row["chinese"])
            self.reminder_hint.config(text=f"Pinyin: {row['pinyin']}   |   Hãy nhập nghĩa tiếng Việt")
        else:
            self.reminder_prompt.config(text=row["vietnamese"])
            self.reminder_hint.config(text="Hãy nhập từ tiếng Trung giản thể")
        self.reminder_answer.set("")
        self.reminder_feedback.config(text="Nhập đáp án rồi nhấn Enter.", foreground="#555555")
        self.reminder_window.deiconify()
        self.reminder_window.lift()
        self.reminder_window.attributes("-topmost", True)
        self.reminder_entry.focus_set()

    def check_reminder_answer(self):
        if not self.current_reminder:
            return
        row = self.current_reminder
        typed = self.normalize_answer(self.reminder_answer.get())
        if not typed:
            self.reminder_feedback.config(text="Bạn chưa nhập đáp án.", foreground="#b45309")
            return
        if self.reminder_direction == "zh_to_vi":
            # Vietnamese meanings may contain multiple accepted equivalents separated by semicolons.
            accepted = [self.normalize_answer(x) for x in re.split(r"[;；]", row["vietnamese"] or "")]
        else:
            accepted = [self.normalize_answer(row["chinese"])]
        if typed in accepted:
            self.reminder_feedback.config(text="✓ Chính xác! Nghỉ 1 phút nhé.", foreground="#16803c")
            self.reminder_entry.configure(state="disabled")
            self.reminder_window.withdraw()
            if self.reminder_after_id:
                self.root.after_cancel(self.reminder_after_id)
            self.reminder_after_id = self.root.after(60_000, self._resume_reminder)
        else:
            self.reminder_feedback.config(text="Chưa đúng, thử lại nhé.", foreground="#b91c1c")
            self.reminder_entry.selection_range(0, "end")
            self.reminder_entry.focus_set()

    def _resume_reminder(self):
        self.reminder_after_id = None
        if self.reminder_window and self.reminder_window.winfo_exists():
            self.reminder_entry.configure(state="normal")
            self.show_random_reminder()

    def stop_reminder(self):
        if self.reminder_after_id:
            self.root.after_cancel(self.reminder_after_id)
            self.reminder_after_id = None
        if self.reminder_window and self.reminder_window.winfo_exists():
            self.reminder_window.destroy()
        self.reminder_window = None
        self.current_reminder = None

    def close(self):
        self.stop_reminder()
        self.conn.close(); self.root.destroy()

def main():
    root=tk.Tk()
    app=VocabApp(root)
    root.protocol("WM_DELETE_WINDOW",app.close)
    root.mainloop()

if __name__=="__main__":
    main()
