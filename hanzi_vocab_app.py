# -*- coding: utf-8 -*-
"""
汉语词汇库 / Chinese Vocabulary Library
Windows desktop MVP. Python 3.10+; uses only the standard library.
Data is stored in vocab.db beside this file.
"""
import csv
import json, urllib.request, threading, queue, io, zipfile, time
import sqlite3
import random
import re
import sys
import math
import subprocess
from tkinter import simpledialog, font as tkfont
import unicodedata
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

EXTRA_SEED = [('复判', 'fùpàn', 'Phán định lại', 'QC/QA', 'Kỹ thuật', '', '', ''), ('限度样', 'xiàndùyàng', 'Mẫu giới hạn', 'QC/QA', 'Kỹ thuật', '', '', ''), ('校准', 'jiàozhǔn', 'Hiệu chuẩn', 'QC/QA', 'Kỹ thuật', '', '', ''), ('标准光源箱', 'biāozhǔn guāngyuánxiāng', 'Tủ đèn tiêu chuẩn', 'QC/QA', 'Kỹ thuật', '', '', ''), ('纠正措施', 'jiūzhèng cuòshī', 'Biện pháp khắc phục', 'QC/QA', 'Kỹ thuật', '', '', ''), ('追溯', 'zhuīsù', 'Truy xuất nguồn gốc', 'QC/QA', 'Kỹ thuật', '', '', ''), ('检验报告', 'jiǎnyàn bàogào', 'Báo cáo kiểm nghiệm', 'QC/QA', 'Kỹ thuật', '', '', ''), ('外观检查', 'wàiguān jiǎnchá', 'Kiểm tra ngoại quan', 'QC/QA', 'Kỹ thuật', '', '', ''), ('拉力测试', 'lālì cèshì', 'Thử lực kéo', 'QC/QA', 'Kỹ thuật', '', '', ''), ('公差', 'gōngchā', 'Dung sai', 'QC/QA', 'Kỹ thuật', '', '', ''), ('针车', 'zhēnchē', 'Máy may', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('打枣', 'dǎzǎo', 'May bọ; đính bọ', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('织带', 'zhīdài', 'Dây đai dệt', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('拉链', 'lāliàn', 'Khóa kéo; dây kéo', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('缝份', 'fèngfèn', 'Chừa đường may', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('经纱', 'jīngshā', 'Sợi dọc', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('纬纱', 'wěishā', 'Sợi ngang', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('色差', 'sèchā', 'Lệch màu; chênh lệch màu', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('漏针', 'lòuzhēn', 'Thiếu mũi may', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('包边', 'bāobiān', 'Viền mép; bọc viền', 'Xưởng may', 'Kỹ thuật', '', '', ''), ('鞋楦', 'xiéxuàn', 'Khuôn giày', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('鞋垫', 'xiédiàn', 'Lót giày', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('外底', 'wàidǐ', 'Đế ngoài', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('中底', 'zhōngdǐ', 'Đế giữa', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('刷胶', 'shuājiāo', 'Quét keo', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('溢胶', 'yìjiāo', 'Tràn keo; lem keo', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('定型', 'dìngxíng', 'Định hình', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('鞋带', 'xiédài', 'Dây giày', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('鞋舌', 'xiéshé', 'Lưỡi gà giày', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('开胶', 'kāijiāo', 'Hở keo; bong keo', 'Xưởng giày', 'Kỹ thuật', '', '', ''), ('炼钢', 'liàngāng', 'Luyện thép', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('连铸', 'liánzhù', 'Đúc liên tục', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('钢坯', 'gāngpī', 'Phôi thép', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('热轧', 'rèzhá', 'Cán nóng', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('冷轧', 'lěngzhá', 'Cán nguội', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('退火', 'tuìhuǒ', 'Ủ nhiệt', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('淬火', 'cuìhuǒ', 'Tôi thép', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('回火', 'huíhuǒ', 'Ram thép', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('屈服强度', 'qūfú qiángdù', 'Giới hạn chảy', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('抗拉强度', 'kànglā qiángdù', 'Độ bền kéo', 'Xưởng thép', 'Kỹ thuật', '', '', ''), ('加班', 'jiābān', 'Tăng ca', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('交接班', 'jiāojiēbān', 'Bàn giao ca', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('主管', 'zhǔguǎn', 'Chủ quản; quản lý', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('仓库', 'cāngkù', 'Kho hàng', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('通知', 'tōngzhī', 'Thông báo', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('确认', 'quèrèn', 'Xác nhận', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('协调', 'xiétiáo', 'Điều phối; phối hợp', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('进度', 'jìndù', 'Tiến độ', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('欠料', 'qiànliào', 'Thiếu nguyên liệu', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('停产', 'tíngchǎn', 'Ngừng sản xuất', 'Giao tiếp công xưởng', 'Giao tiếp', '', '', ''), ('高周波', 'gāozhōubō', 'Cao tần; sóng cao tần', 'Chuyên ngành', 'Kỹ thuật', '', '', ''), ('熔接', 'róngjiē', 'Hàn nóng chảy', 'Chuyên ngành', 'Kỹ thuật', '', '', ''), ('假贴', 'jiǎtiē', 'Dán giả; dán không chắc', 'Chuyên ngành', 'Kỹ thuật', '', '', ''), ('模痕', 'móhén', 'Vết khuôn', 'Chuyên ngành', 'Kỹ thuật', '', '', ''), ('褶皱', 'zhězhòu', 'Nếp nhăn', 'Chuyên ngành', 'Kỹ thuật', '', '', '')]

HV_SEED = {'你好': 'Nhĩ hảo', '谢谢': 'Tạ tạ', '工作': 'Công tác', '学习': 'Học tập', '公司': 'Công ty', '检查': 'Kiểm tra', '问题': 'Vấn đề', '材料': 'Tài liệu', '生产': 'Sinh sản', '质量': 'Chất lượng', '设备': 'Thiết bị', '原因': 'Nguyên nhân', '改善': 'Cải thiện', '标准': 'Tiêu chuẩn', '异常': 'Dị thường', '分析': 'Phân tích', '工厂': 'Công xưởng', '车间': 'Xa gian', '生产线': 'Sinh sản tuyến', '作业员': 'Tác nghiệp viên', '工序': 'Công tự', '首件检查': 'Thủ kiện kiểm tra', '不良品': 'Bất lương phẩm', '良品': 'Lương phẩm', '返工': 'Phản công', '返修': 'Phản tu', '检验标准': 'Kiểm nghiệm tiêu chuẩn', '抽样': 'Trừu dạng', '缝纫': 'Phùng nhẫn', '跳针': 'Khiêu châm', '断线': 'Đoạn tuyến', '浮线': 'Phù tuyến', '针距': 'Châm cự', '裁剪': 'Tài tiễn', '面料': 'Diện liệu', '辅料': 'Phụ liệu', '鞋面': 'Hài diện', '鞋底': 'Hài để', '贴合': 'Thiếp hợp', '脱胶': 'Thoát giao', '压合': 'Áp hợp', '钢材': 'Cương tài', '钢板': 'Cương bản', '轧制': 'Yết chế', '焊接': 'Hàn tiếp', '氧化': 'Dưỡng hóa', '裂纹': 'Liệt văn', '毛刺': 'Mao thích', '尺寸偏差': 'Xích thốn thiên sai', '划伤': 'Hoạch thương', '压痕': 'Áp ngân', '气泡': 'Khí bào', '起皱': 'Khởi trứu', '复判': 'Phục phán', '限度样': 'Hạn độ dạng', '校准': 'Hiệu chuẩn', '标准光源箱': 'Tiêu chuẩn quang nguyên tương', '纠正措施': 'Củ chính thố thi', '追溯': 'Truy tố', '检验报告': 'Kiểm nghiệm báo cáo', '外观检查': 'Ngoại quan kiểm tra', '拉力测试': 'Lạp lực trắc thí', '公差': 'Công sai', '针车': 'Châm xa', '打枣': 'Đả táo', '织带': 'Chức đới', '拉链': 'Lạp liên', '缝份': 'Phùng phận', '经纱': 'Kinh sa', '纬纱': 'Vĩ sa', '色差': 'Sắc sai', '漏针': 'Lậu châm', '包边': 'Bao biên', '鞋楦': 'Hài huyên', '鞋垫': 'Hài điếm', '外底': 'Ngoại để', '中底': 'Trung để', '刷胶': 'Xoát giao', '溢胶': 'Dật giao', '定型': 'Định hình', '鞋带': 'Hài đới', '鞋舌': 'Hài thiệt', '开胶': 'Khai giao', '炼钢': 'Luyện cương', '连铸': 'Liên chú', '钢坯': 'Cương phôi', '热轧': 'Nhiệt yết', '冷轧': 'Lãnh yết', '退火': 'Thoái hỏa', '淬火': 'Thối hỏa', '回火': 'Hồi hỏa', '屈服强度': 'Khuất phục cường độ', '抗拉强度': 'Kháng lạp cường độ', '加班': 'Gia ban', '交接班': 'Giao tiếp ban', '主管': 'Chủ quản', '仓库': 'Thương khố', '通知': 'Thông tri', '确认': 'Xác nhận', '协调': 'Hiệp điều', '进度': 'Tiến độ', '欠料': 'Khiếm liệu', '停产': 'Đình sản', '高周波': 'Cao chu ba', '熔接': 'Dung tiếp', '假贴': 'Giả thiếp', '模痕': 'Mô ngân', '褶皱': 'Điệp trứu', '管理': 'Quản lý', '处理': 'Xử lý', '统计': 'Thống kê', '受控文件': 'Thụ khống văn kiện', '版本': 'Bản bản', '盖章': 'Cái chương', '签名': 'Thiêm danh', '复检': 'Phục kiểm', '隔离': 'Cách ly', '判定': 'Phán định', '缺陷': 'Khuyết hãm', '检验员': 'Kiểm nghiệm viên', '合格': 'Hợp cách', '不合格': 'Bất hợp cách', '报废': 'Báo phế', '抽检': 'Trừu kiểm', '全检': 'Toàn kiểm', '样品': 'Dạng phẩm', '批次': 'Phê thứ', '记录': 'Ký lục', '封口': 'Phong khẩu', '内里': 'Nội lý', '布纹': 'Bố văn', '压线': 'Áp tuyến', '线头': 'Tuyến đầu', '针孔': 'Châm khổng', '破洞': 'Phá động', '缩水': 'Súc thủy', '缩水率': 'Súc thủy suất', '裁片': 'Tài phiến', '缝口': 'Phùng khẩu', '鞋跟': 'Hài cân', '鞋头': 'Hài đầu', '鞋帮': 'Hài bang', '胶水': 'Giao thủy', '粘合': 'Niêm hợp', '硬度': 'Ngạnh độ', '厚度': 'Hậu độ', '钢卷': 'Cương quyển', '钢管': 'Cương quản', '切割': 'Thiết cát', '腐蚀': 'Hủ thực', '锈蚀': 'Tú thực', '测量': 'Trắc lượng', '扭力': 'Nữu lực', '标签': 'Tiêu thiêm', '包装': 'Bao trang', '纸箱': 'Chỉ tương', '库存': 'Khố tồn', '交货': 'Giao hóa'}
V6_SEED = [('管理', 'guǎnlǐ', 'Quản lý; quản trị', 'QC/QA', 'Bổ sung V6', '', '', '', 'Quản lý'), ('处理', 'chǔlǐ', 'Xử lý; giải quyết', 'QC/QA', 'Bổ sung V6', '', '', '', 'Xử lý'), ('统计', 'tǒngjì', 'Thống kê', 'QC/QA', 'Bổ sung V6', '', '', '', 'Thống kê'), ('受控文件', 'shòukòng wénjiàn', 'Tài liệu được kiểm soát', 'QC/QA', 'Bổ sung V6', '', '', '', 'Thụ khống văn kiện'), ('版本', 'bǎnběn', 'Phiên bản', 'QC/QA', 'Bổ sung V6', '', '', '', 'Bản bản'), ('盖章', 'gàizhāng', 'Đóng dấu', 'Giao tiếp công xưởng', 'Bổ sung V6', '', '', '', 'Cái chương'), ('签名', 'qiānmíng', 'Ký tên', 'Giao tiếp công xưởng', 'Bổ sung V6', '', '', '', 'Thiêm danh'), ('复检', 'fùjiǎn', 'Kiểm tra lại', 'QC/QA', 'Bổ sung V6', '', '', '', 'Phục kiểm'), ('隔离', 'gélí', 'Cách ly', 'QC/QA', 'Bổ sung V6', '', '', '', 'Cách ly'), ('判定', 'pàndìng', 'Phán định; đánh giá', 'QC/QA', 'Bổ sung V6', '', '', '', 'Phán định'), ('缺陷', 'quēxiàn', 'Khuyết tật; lỗi', 'QC/QA', 'Bổ sung V6', '', '', '', 'Khuyết hãm'), ('检验员', 'jiǎnyànyuán', 'Nhân viên kiểm hàng', 'QC/QA', 'Bổ sung V6', '', '', '', 'Kiểm nghiệm viên'), ('合格', 'hégé', 'Đạt yêu cầu', 'QC/QA', 'Bổ sung V6', '', '', '', 'Hợp cách'), ('不合格', 'bù hégé', 'Không đạt yêu cầu', 'QC/QA', 'Bổ sung V6', '', '', '', 'Bất hợp cách'), ('报废', 'bàofèi', 'Báo phế; loại bỏ', 'QC/QA', 'Bổ sung V6', '', '', '', 'Báo phế'), ('抽检', 'chōujiǎn', 'Kiểm tra lấy mẫu', 'QC/QA', 'Bổ sung V6', '', '', '', 'Trừu kiểm'), ('全检', 'quánjiǎn', 'Kiểm tra toàn bộ', 'QC/QA', 'Bổ sung V6', '', '', '', 'Toàn kiểm'), ('样品', 'yàngpǐn', 'Mẫu sản phẩm', 'QC/QA', 'Bổ sung V6', '', '', '', 'Dạng phẩm'), ('批次', 'pīcì', 'Lô; đợt', 'QC/QA', 'Bổ sung V6', '', '', '', 'Phê thứ'), ('记录', 'jìlù', 'Ghi chép; hồ sơ', 'QC/QA', 'Bổ sung V6', '', '', '', 'Ký lục'), ('封口', 'fēngkǒu', 'Đóng kín miệng; hàn kín miệng', 'Chuyên ngành', 'Bổ sung V6', '', '', '', 'Phong khẩu'), ('内里', 'nèilǐ', 'Lớp lót bên trong', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Nội lý'), ('布纹', 'bùwén', 'Vân vải', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Bố văn'), ('压线', 'yāxiàn', 'May diễu; đè đường chỉ', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Áp tuyến'), ('线头', 'xiàntóu', 'Đầu chỉ thừa', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Tuyến đầu'), ('针孔', 'zhēnkǒng', 'Lỗ kim', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Châm khổng'), ('破洞', 'pòdòng', 'Lỗ thủng', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Phá động'), ('缩水', 'suōshuǐ', 'Co rút', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Súc thủy'), ('缩水率', 'suōshuǐlǜ', 'Tỷ lệ co rút', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Súc thủy suất'), ('裁片', 'cáipiàn', 'Miếng vải đã cắt', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Tài phiến'), ('缝口', 'fèngkǒu', 'Miệng đường may', 'Xưởng may', 'Bổ sung V6', '', '', '', 'Phùng khẩu'), ('鞋跟', 'xiégēn', 'Gót giày', 'Xưởng giày', 'Bổ sung V6', '', '', '', 'Hài cân'), ('鞋头', 'xiétóu', 'Mũi giày', 'Xưởng giày', 'Bổ sung V6', '', '', '', 'Hài đầu'), ('鞋帮', 'xiébāng', 'Thân giày', 'Xưởng giày', 'Bổ sung V6', '', '', '', 'Hài bang'), ('胶水', 'jiāoshuǐ', 'Keo dán', 'Xưởng giày', 'Bổ sung V6', '', '', '', 'Giao thủy'), ('粘合', 'niánhé', 'Kết dính', 'Xưởng giày', 'Bổ sung V6', '', '', '', 'Niêm hợp'), ('硬度', 'yìngdù', 'Độ cứng', 'Xưởng thép', 'Bổ sung V6', '', '', '', 'Ngạnh độ'), ('厚度', 'hòudù', 'Độ dày', 'Xưởng thép', 'Bổ sung V6', '', '', '', 'Hậu độ'), ('钢卷', 'gāngjuǎn', 'Thép cuộn', 'Xưởng thép', 'Bổ sung V6', '', '', '', 'Cương quyển'), ('钢管', 'gāngguǎn', 'Ống thép', 'Xưởng thép', 'Bổ sung V6', '', '', '', 'Cương quản'), ('切割', 'qiēgē', 'Cắt', 'Xưởng thép', 'Bổ sung V6', '', '', '', 'Thiết cát'), ('腐蚀', 'fǔshí', 'Ăn mòn', 'Xưởng thép', 'Bổ sung V6', '', '', '', 'Hủ thực'), ('锈蚀', 'xiùshí', 'Gỉ sét; ăn mòn do gỉ', 'Xưởng thép', 'Bổ sung V6', '', '', '', 'Tú thực'), ('测量', 'cèliáng', 'Đo lường', 'QC/QA', 'Bổ sung V6', '', '', '', 'Trắc lượng'), ('扭力', 'niǔlì', 'Mô men xoắn', 'QC/QA', 'Bổ sung V6', '', '', '', 'Nữu lực'), ('标签', 'biāoqiān', 'Nhãn', 'Chuyên ngành', 'Bổ sung V6', '', '', '', 'Tiêu thiêm'), ('包装', 'bāozhuāng', 'Đóng gói; bao bì', 'Chuyên ngành', 'Bổ sung V6', '', '', '', 'Bao trang'), ('纸箱', 'zhǐxiāng', 'Thùng carton', 'Chuyên ngành', 'Bổ sung V6', '', '', '', 'Chỉ tương'), ('库存', 'kùcún', 'Tồn kho', 'Giao tiếp công xưởng', 'Bổ sung V6', '', '', '', 'Khố tồn'), ('交货', 'jiāohuò', 'Giao hàng', 'Giao tiếp công xưởng', 'Bổ sung V6', '', '', '', 'Giao hóa')]

V7_SEED = [('我', 'wǒ', 'Tôi', 'HSK1', 'Giao tiếp', '', '', '', 'ngã'), ('你', 'nǐ', 'Bạn', 'HSK1', 'Giao tiếp', '', '', '', 'nhĩ'), ('他', 'tā', 'Anh ấy', 'HSK1', 'Giao tiếp', '', '', '', 'tha'), ('她', 'tā', 'Cô ấy', 'HSK1', 'Giao tiếp', '', '', '', 'tha'), ('我们', 'wǒmen', 'Chúng tôi', 'HSK1', 'Giao tiếp', '', '', '', 'ngã môn'), ('什么', 'shénme', 'Cái gì', 'HSK1', 'Giao tiếp', '', '', '', 'thập ma'), ('谁', 'shéi', 'Ai', 'HSK1', 'Giao tiếp', '', '', '', 'thùy'), ('哪里', 'nǎlǐ', 'Ở đâu', 'HSK1', 'Giao tiếp', '', '', '', 'na lý'), ('今天', 'jīntiān', 'Hôm nay', 'HSK1', 'Giao tiếp', '', '', '', 'kim thiên'), ('明天', 'míngtiān', 'Ngày mai', 'HSK1', 'Giao tiếp', '', '', '', 'minh thiên'), ('昨天', 'zuótiān', 'Hôm qua', 'HSK1', 'Giao tiếp', '', '', '', 'tạc thiên'), ('吃', 'chī', 'Ăn', 'HSK1', 'Giao tiếp', '', '', '', 'ngật'), ('喝', 'hē', 'Uống', 'HSK1', 'Giao tiếp', '', '', '', 'hát'), ('水', 'shuǐ', 'Nước', 'HSK1', 'Giao tiếp', '', '', '', 'thủy'), ('茶', 'chá', 'Trà', 'HSK1', 'Giao tiếp', '', '', '', 'trà'), ('书', 'shū', 'Sách', 'HSK1', 'Giao tiếp', '', '', '', 'thư'), ('学校', 'xuéxiào', 'Trường học', 'HSK1', 'Giao tiếp', '', '', '', 'học hiệu'), ('老师', 'lǎoshī', 'Giáo viên', 'HSK1', 'Giao tiếp', '', '', '', 'lão sư'), ('学生', 'xuésheng', 'Học sinh', 'HSK1', 'Giao tiếp', '', '', '', 'học sinh'), ('朋友', 'péngyou', 'Bạn bè', 'HSK1', 'Giao tiếp', '', '', '', 'bằng hữu'), ('时间', 'shíjiān', 'Thời gian', 'HSK2', 'Giao tiếp', '', '', '', 'thời gian'), ('准备', 'zhǔnbèi', 'Chuẩn bị', 'HSK2', 'Giao tiếp', '', '', '', 'chuẩn bị'), ('开始', 'kāishǐ', 'Bắt đầu', 'HSK2', 'Giao tiếp', '', '', '', 'khai thủy'), ('结束', 'jiéshù', 'Kết thúc', 'HSK2', 'Giao tiếp', '', '', '', 'kết thúc'), ('帮助', 'bāngzhù', 'Giúp đỡ', 'HSK2', 'Giao tiếp', '', '', '', 'bang trợ'), ('希望', 'xīwàng', 'Hy vọng', 'HSK2', 'Giao tiếp', '', '', '', 'hy vọng'), ('已经', 'yǐjīng', 'Đã', 'HSK2', 'Giao tiếp', '', '', '', 'dĩ kinh'), ('正在', 'zhèngzài', 'Đang', 'HSK2', 'Giao tiếp', '', '', '', 'chính tại'), ('一起', 'yìqǐ', 'Cùng nhau', 'HSK2', 'Giao tiếp', '', '', '', 'nhất khởi'), ('可能', 'kěnéng', 'Có thể', 'HSK2', 'Giao tiếp', '', '', '', 'khả năng'), ('事情', 'shìqing', 'Sự việc', 'HSK2', 'Giao tiếp', '', '', '', 'sự tình'), ('身体', 'shēntǐ', 'Cơ thể', 'HSK2', 'Giao tiếp', '', '', '', 'thân thể'), ('运动', 'yùndòng', 'Vận động', 'HSK2', 'Giao tiếp', '', '', '', 'vận động'), ('休息', 'xiūxi', 'Nghỉ ngơi', 'HSK2', 'Giao tiếp', '', '', '', 'hưu tức'), ('介绍', 'jièshào', 'Giới thiệu', 'HSK2', 'Giao tiếp', '', '', '', 'giới thiệu'), ('需要', 'xūyào', 'Cần', 'HSK3', 'Giao tiếp', '', '', '', 'nhu yếu'), ('完成', 'wánchéng', 'Hoàn thành', 'HSK3', 'Giao tiếp', '', '', '', 'hoàn thành'), ('决定', 'juédìng', 'Quyết định', 'HSK3', 'Giao tiếp', '', '', '', 'quyết định'), ('选择', 'xuǎnzé', 'Lựa chọn', 'HSK3', 'Giao tiếp', '', '', '', 'tuyển trạch'), ('要求', 'yāoqiú', 'Yêu cầu', 'HSK3', 'Giao tiếp', '', '', '', 'yêu cầu'), ('注意', 'zhùyì', 'Chú ý', 'HSK3', 'Giao tiếp', '', '', '', 'chú ý'), ('解决', 'jiějué', 'Giải quyết', 'HSK3', 'Giao tiếp', '', '', '', 'giải quyết'), ('影响', 'yǐngxiǎng', 'Ảnh hưởng', 'HSK3', 'Giao tiếp', '', '', '', 'ảnh hưởng'), ('提高', 'tígāo', 'Nâng cao', 'HSK3', 'Giao tiếp', '', '', '', 'đề cao'), ('了解', 'liǎojiě', 'Tìm hiểu; hiểu rõ', 'HSK3', 'Giao tiếp', '', '', '', 'liễu giải'), ('机会', 'jīhuì', 'Cơ hội', 'HSK3', 'Giao tiếp', '', '', '', 'cơ hội'), ('环境', 'huánjìng', 'Môi trường', 'HSK3', 'Giao tiếp', '', '', '', 'hoàn cảnh'), ('会议', 'huìyì', 'Cuộc họp', 'HSK3', 'Giao tiếp', '', '', '', 'hội nghị'), ('经验', 'jīngyàn', 'Kinh nghiệm', 'HSK3', 'Giao tiếp', '', '', '', 'kinh nghiệm'), ('认真', 'rènzhēn', 'Nghiêm túc', 'HSK3', 'Giao tiếp', '', '', '', 'nhận chân'), ('负责', 'fùzé', 'Phụ trách', 'HSK4', 'Giao tiếp', '', '', '', 'phụ trách'), ('安排', 'ānpái', 'Sắp xếp', 'HSK4', 'Giao tiếp', '', '', '', 'an bài'), ('保证', 'bǎozhèng', 'Đảm bảo', 'HSK4', 'Giao tiếp', '', '', '', 'bảo chứng'), ('规定', 'guīdìng', 'Quy định', 'HSK4', 'Giao tiếp', '', '', '', 'quy định'), ('判断', 'pànduàn', 'Phán đoán', 'HSK4', 'Giao tiếp', '', '', '', 'phán đoán'), ('讨论', 'tǎolùn', 'Thảo luận', 'HSK4', 'Giao tiếp', '', '', '', 'thảo luận'), ('调查', 'diàochá', 'Điều tra', 'HSK4', 'Giao tiếp', '', '', '', 'điều tra'), ('结果', 'jiéguǒ', 'Kết quả', 'HSK4', 'Giao tiếp', '', '', '', 'kết quả'), ('过程', 'guòchéng', 'Quá trình', 'HSK4', 'Giao tiếp', '', '', '', 'quá trình'), ('数量', 'shùliàng', 'Số lượng', 'HSK4', 'Giao tiếp', '', '', '', 'số lượng'), ('适合', 'shìhé', 'Phù hợp', 'HSK4', 'Giao tiếp', '', '', '', 'thích hợp'), ('及时', 'jíshí', 'Kịp thời', 'HSK4', 'Giao tiếp', '', '', '', 'cập thời'), ('继续', 'jìxù', 'Tiếp tục', 'HSK4', 'Giao tiếp', '', '', '', 'kế tục'), ('措施', 'cuòshī', 'Biện pháp', 'HSK5', 'Giao tiếp', '', '', '', 'thố thi'), ('效率', 'xiàolǜ', 'Hiệu suất', 'HSK5', 'Giao tiếp', '', '', '', 'hiệu suất'), ('制度', 'zhìdù', 'Chế độ', 'HSK5', 'Giao tiếp', '', '', '', 'chế độ'), ('控制', 'kòngzhì', 'Kiểm soát', 'HSK5', 'Giao tiếp', '', '', '', 'khống chế'), ('调整', 'tiáozhěng', 'Điều chỉnh', 'HSK5', 'Giao tiếp', '', '', '', 'điều chỉnh'), ('数据', 'shùjù', 'Dữ liệu', 'HSK5', 'Giao tiếp', '', '', '', 'số cứ'), ('执行', 'zhíxíng', 'Thực hiện', 'HSK5', 'Giao tiếp', '', '', '', 'chấp hành'), ('目标', 'mùbiāo', 'Mục tiêu', 'HSK5', 'Giao tiếp', '', '', '', 'mục tiêu'), ('漏检', 'lòujiǎn', 'Bỏ sót kiểm tra', 'QC/QA', 'Kiểm hàng', '', '', '', 'lậu kiểm'), ('误判', 'wùpàn', 'Phán định sai', 'QC/QA', 'Kiểm hàng', '', '', '', 'ngộ phán'), ('验收', 'yànshōu', 'Nghiệm thu', 'QC/QA', 'Kiểm hàng', '', '', '', 'nghiệm thu'), ('拒收', 'jùshōu', 'Từ chối nhận hàng', 'QC/QA', 'Kiểm hàng', '', '', '', 'cự thu'), ('放行', 'fàngxíng', 'Cho phép xuất hàng', 'QC/QA', 'Kiểm hàng', '', '', '', 'phóng hành'), ('合格率', 'hégélǜ', 'Tỷ lệ đạt', 'QC/QA', 'Kiểm hàng', '', '', '', 'hợp cách suất'), ('不良率', 'bùliánglǜ', 'Tỷ lệ lỗi', 'QC/QA', 'Kiểm hàng', '', '', '', 'bất lương suất'), ('检验记录', 'jiǎnyàn jìlù', 'Hồ sơ kiểm tra', 'QC/QA', 'Kiểm hàng', '', '', '', 'kiểm nghiệm ký lục'), ('作废', 'zuòfèi', 'Hủy hiệu lực', 'QC/QA', 'Kiểm hàng', '', '', '', 'tác phế'), ('平车', 'píngchē', 'Máy may một kim', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'bình xa'), ('包缝机', 'bāoféngjī', 'Máy vắt sổ', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'bao phùng cơ'), ('压脚', 'yājiǎo', 'Chân vịt', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'áp cước'), ('梭芯', 'suōxīn', 'Suốt chỉ', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'thoa tâm'), ('底线', 'dǐxiàn', 'Chỉ dưới', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'để tuyến'), ('面线', 'miànxiàn', 'Chỉ trên', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'diện tuyến'), ('脱线', 'tuōxiàn', 'Tuột chỉ', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'thoát tuyến'), ('歪斜', 'wāixié', 'Xiên lệch', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'oa tà'), ('起球', 'qǐqiú', 'Xù lông vón cục', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'khởi cầu'), ('布边', 'bùbiān', 'Mép vải', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'bố biên'), ('里布', 'lǐbù', 'Vải lót', 'Xưởng may', 'Máy móc và lỗi', '', '', '', 'lý bố'), ('裁断机', 'cáiduànjī', 'Máy chặt', 'Xưởng giày', 'Máy móc và quy trình', '', '', '', 'tài đoạn cơ'), ('冲孔', 'chōngkǒng', 'Đục lỗ', 'Xưởng giày', 'Máy móc và quy trình', '', '', '', 'xung khổng'), ('打磨', 'dǎmó', 'Mài', 'Xưởng giày', 'Máy móc và quy trình', '', '', '', 'đả ma'), ('烘干', 'hōnggān', 'Sấy khô', 'Xưởng giày', 'Máy móc và quy trình', '', '', '', 'hồng can'), ('鞋口', 'xiékǒu', 'Miệng giày', 'Xưởng giày', 'Máy móc và quy trình', '', '', '', 'hài khẩu'), ('粘合剂', 'niánhéjì', 'Chất kết dính', 'Xưởng giày', 'Máy móc và quy trình', '', '', '', 'niêm hợp tễ'), ('剥离强度', 'bōlí qiángdù', 'Độ bền bóc tách', 'Xưởng giày', 'Máy móc và quy trình', '', '', '', 'bác ly cường độ'), ('耐磨性', 'nàimóxìng', 'Khả năng chịu mài mòn', 'Xưởng giày', 'Máy móc và quy trình', '', '', '', 'nại ma tính'), ('高炉', 'gāolú', 'Lò cao', 'Xưởng thép', 'Máy móc và quy trình', '', '', '', 'cao lô'), ('转炉', 'zhuǎnlú', 'Lò chuyển', 'Xưởng thép', 'Máy móc và quy trình', '', '', '', 'chuyển lô'), ('电炉', 'diànlú', 'Lò điện', 'Xưởng thép', 'Máy móc và quy trình', '', '', '', 'điện lô'), ('轧机', 'zhájī', 'Máy cán', 'Xưởng thép', 'Máy móc và quy trình', '', '', '', 'yết cơ'), ('钢丝', 'gāngsī', 'Dây thép', 'Xưởng thép', 'Máy móc và quy trình', '', '', '', 'cương ty'), ('镀锌', 'dùxīn', 'Mạ kẽm', 'Xưởng thép', 'Máy móc và quy trình', '', '', '', 'độ tân'), ('酸洗', 'suānxǐ', 'Tẩy axit', 'Xưởng thép', 'Máy móc và quy trình', '', '', '', 'toan tẩy'), ('矫直', 'jiǎozhí', 'Nắn thẳng', 'Xưởng thép', 'Máy móc và quy trình', '', '', '', 'kiểu trực'), ('夹杂物', 'jiāzáwù', 'Tạp chất lẫn trong vật liệu', 'Xưởng thép', 'Máy móc và quy trình', '', '', '', 'giáp tạp vật'), ('反馈', 'fǎnkuì', 'Phản hồi', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'phản quỹ'), ('跟进', 'gēnjìn', 'Theo dõi tiến độ', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'cân tiến'), ('催促', 'cuīcù', 'Thúc giục', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'thôi xúc'), ('延期', 'yánqī', 'Gia hạn; trì hoãn', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'diên kỳ'), ('出货', 'chūhuò', 'Xuất hàng', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'xuất hóa'), ('入库', 'rùkù', 'Nhập kho', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'nhập khố'), ('盘点', 'pándiǎn', 'Kiểm kê', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'bàn điểm'), ('签字', 'qiānzì', 'Ký tên', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'thiêm tự'), ('请假', 'qǐngjià', 'Xin nghỉ phép', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'thỉnh giả'), ('排班', 'páibān', 'Xếp ca', 'Giao tiếp công xưởng', 'Công việc', '', '', '', 'bài ban')]

FIELDS = ("chinese","pinyin","vietnamese","level","category","part_of_speech","example_zh","example_vi","han_viet")

def cloud_download(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Ruta/8"})
    with urllib.request.urlopen(req,timeout=45) as response:
        return response.read(64*1024*1024+1)

def cloud_load():
    base="https://raw.githubusercontent.com/"
    last=None
    for branch in ("main","master"):
        try:
            raw=cloud_download(base+"ph0ngp/CVDICT/"+branch+"/CVDICT.u8").decode("utf-8-sig")
            break
        except Exception as e: last=e
    else: raise RuntimeError(str(last))
    entries={}
    for line in raw.splitlines():
        m=re.match(r"^(\S+)\s+(\S+)\s+\[([^]]+)\]\s+/(.*)/\s*$",line)
        if not m: continue
        trad,word,py,vi=m.groups()
        meanings="; ".join(x.strip() for x in vi.split("/") if x.strip())
        if meanings: entries.setdefault(word,[]).append((py,meanings,trad))
    if len(entries)<50000: raise ValueError("Nguồn CVDICT không đúng định dạng hoặc thiếu dữ liệu")
    levels={}; pinyins={}
    # Use the level-specific files, not an assumed metadata key.
    for n in range(1,6):
        url=base+f"drkameleon/complete-hsk-vocabulary/main/wordlists/inclusive/old/{n}.json"
        hsk=json.loads(cloud_download(url))
        if not isinstance(hsk,list): raise ValueError(f"HSK{n}: định dạng JSON không hợp lệ")
        for item in hsk:
            word=item.get("simplified")
            if not isinstance(word,str) or not word: continue
            levels.setdefault(word,n)
            forms=item.get("forms") or []
            if forms:
                py=(forms[0].get("transcriptions") or {}).get("pinyin", "")
                if isinstance(py,str) and py: pinyins.setdefault(word,py)
    if len(levels)<2300: raise ValueError(f"Danh sách HSK thiếu dữ liệu: {len(levels)} mục")
    hv={}; warning=""
    try:
        with zipfile.ZipFile(io.BytesIO(cloud_download("https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip"))) as z:
            for line in z.read("Unihan_Readings.txt").decode().splitlines():
                if "\tkVietnamese\t" in line:
                    code,_,reading=line.split("\t"); hv[chr(int(code[2:],16))]=reading
    except Exception: warning="; chưa tải được Hán Việt"
    return entries,levels,pinyins,hv,warning

class VocabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ruta V8.1 | Học tiếng Trung mỗi ngày")
        self.root.geometry("1220x760")
        self.root.minsize(980, 700)
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.conn.create_function("fold",1,lambda v: unicodedata.normalize("NFC",v or "").casefold())
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.init_db()
        self.conn.executescript("""CREATE TABLE IF NOT EXISTS custom_groups(id INTEGER PRIMARY KEY, name TEXT UNIQUE COLLATE NOCASE NOT NULL);
        CREATE TABLE IF NOT EXISTS group_words(group_id INTEGER REFERENCES custom_groups(id) ON DELETE CASCADE, word_id INTEGER REFERENCES vocab(id) ON DELETE CASCADE, PRIMARY KEY(group_id,word_id));
        CREATE INDEX IF NOT EXISTS vocab_chinese_idx ON vocab(chinese);
        """)
        self.conn.execute("CREATE TABLE IF NOT EXISTS learning (word_id INTEGER PRIMARY KEY, correct INTEGER DEFAULT 0, wrong INTEGER DEFAULT 0, streak INTEGER DEFAULT 0)")
        self.conn.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
        if not self.conn.execute("SELECT 1 FROM settings WHERE key='v4_seed'").fetchone():
            self.conn.executemany("INSERT OR IGNORE INTO vocab(chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi) SELECT ?,?,?,?,?,?,?,? WHERE NOT EXISTS (SELECT 1 FROM vocab WHERE chinese=? AND level=?)",[r+(r[0],r[3]) for r in EXTRA_SEED])
            self.conn.execute("INSERT INTO settings VALUES ('v4_seed','1')")
        self.upgrade_v6()
        self.conn.commit()
        saved = self.conn.execute("SELECT value FROM settings WHERE key='group'").fetchone()
        self.reminder_group = tk.StringVar(value=saved[0] if saved else "Tất cả")
        self.theme_name = tk.StringVar(value=self.get_setting("theme", "Cute Pastel"))
        families = set(tkfont.families(root))
        self.ui_font = next((f for f in ("Inter", "Segoe UI", "Noto Sans", "DejaVu Sans") if f in families), "TkDefaultFont")
        self.zh_font = next((f for f in ("Noto Sans SC", "Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans CJK SC", "SimHei") if f in families), self.ui_font)
        self.cloud_data=None
        self.cloud_queue=queue.Queue()
        self.cloud_busy=False
        self.build_ui()
        self.apply_theme()
        self.sync_groups()
        self.refresh()
        self.reminder_window = None
        self.reminder_after_id = None
        self.current_reminder = None
        self.last_reminder_id = None
        self.reminder_after_id = self.root.after(1200, self._initial_reminder)

    def upgrade_v6(self):
        if "han_viet" not in [r[1] for r in self.conn.execute("PRAGMA table_info(vocab)")]:
            self.conn.execute("ALTER TABLE vocab ADD COLUMN han_viet TEXT NOT NULL DEFAULT ''")
        for word, hv in HV_SEED.items():
            self.conn.execute("UPDATE vocab SET han_viet=? WHERE chinese=? AND TRIM(COALESCE(han_viet,''))=''", (hv,word))
        self.conn.executemany("INSERT OR IGNORE INTO vocab(chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi,han_viet) SELECT ?,?,?,?,?,?,?,?,? WHERE NOT EXISTS (SELECT 1 FROM vocab WHERE chinese=? AND level=?)", [r+(r[0],r[3]) for r in V6_SEED])
        if not self.conn.execute("SELECT 1 FROM settings WHERE key='v7_seed'").fetchone():
            self.conn.executemany("INSERT OR IGNORE INTO vocab(chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi,han_viet) SELECT ?,?,?,?,?,?,?,?,? WHERE NOT EXISTS (SELECT 1 FROM vocab WHERE chinese=?)", [r+(r[0],) for r in V7_SEED])
            self.conn.execute("INSERT INTO settings VALUES ('v7_seed','1')")
        self.conn.commit()

    def _initial_reminder(self):
        self.reminder_after_id = None
        self.start_reminder()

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

    PALETTES = {
        "Modern Blue": ("#edf3fa", "#ffffff", "#153657", "#ffffff", "#17324d", "#52677d", "#1768bc", "#dcecff", "#d5e0ec"),
        "Cute Pastel": ("#f8f1e8", "#fffaf4", "#f2e3d3", "#563c32", "#49352d", "#79665b", "#397e6d", "#dceee3", "#e6d9ca"),
        "Midnight Blue": ("#101b2c", "#1c2b40", "#142238", "#e6efff", "#e8effa", "#aabbd2", "#3976cc", "#304d70", "#35465d"),
    }

    def get_setting(self, key, default):
        r=self.conn.execute("SELECT value FROM settings WHERE key=?",(key,)).fetchone()
        return r[0] if r else default

    def apply_theme(self, *_):
        name=self.theme_name.get()
        if name not in self.PALETTES: name="Cute Pastel"; self.theme_name.set(name)
        bg,card,nav,navfg,fg,muted,accent,selected,line=self.PALETTES[name]
        self.colors=(bg,card,nav,navfg,fg,muted,accent,selected,line)
        st=ttk.Style(self.root); st.theme_use("clam")
        self.root.configure(bg=bg)
        self.root.option_add("*Font", (self.ui_font, 11))
        self.root.option_add("*TCombobox*Listbox.background", card)
        self.root.option_add("*TCombobox*Listbox.foreground", fg)
        self.root.option_add("*TCombobox*Listbox.selectBackground", accent)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "white")
        st.configure(".", font=(self.ui_font,11), background=card, foreground=fg, bordercolor=line, lightcolor=line, darkcolor=line, troughcolor=bg)
        st.configure("Page.TFrame",background=bg)
        st.configure("Nav.TFrame",background=nav)
        st.configure("Nav.TLabel",background=nav,foreground=navfg)
        st.configure("Brand.TLabel",background=nav,foreground=navfg,font=(self.ui_font,27,"bold"))
        st.configure("Title.TLabel",background=bg,foreground=fg,font=(self.ui_font,24,"bold"))
        st.configure("Subtitle.TLabel",background=bg,foreground=muted,font=(self.ui_font,11))
        st.configure("Section.TLabel",font=(self.ui_font,13,"bold"))
        st.configure("Muted.TLabel",foreground=muted)
        st.configure("TButton",padding=(10,7),background=card,foreground=fg,relief="flat")
        st.map("TButton",background=[("active",selected)],foreground=[("disabled",muted)])
        st.configure("Accent.TButton",background=accent,foreground="white",padding=(12,8),font=(self.ui_font,11,"bold"))
        st.map("Accent.TButton",background=[("active",accent),("disabled",line)],foreground=[("disabled",muted)])
        st.configure("Nav.TButton",background=nav,foreground=navfg,anchor="w",padding=(12,10),borderwidth=0)
        st.map("Nav.TButton",background=[("active",accent)],foreground=[("active","white")])
        st.configure("TEntry",fieldbackground=card,foreground=fg,insertcolor=fg,padding=7)
        st.configure("TCombobox",fieldbackground=card,foreground=fg,arrowcolor=fg,padding=5)
        st.map("TCombobox",fieldbackground=[("readonly",card)],foreground=[("readonly",fg)],selectbackground=[("readonly",card)],selectforeground=[("readonly",fg)])
        st.configure("Treeview",background=card,fieldbackground=card,foreground=fg,rowheight=36,font=(self.zh_font,11),borderwidth=0)
        st.configure("Treeview.Heading",background=selected,foreground=fg,font=(self.ui_font,10,"bold"),padding=8,relief="flat")
        st.map("Treeview",background=[("selected",accent)],foreground=[("selected","white")])
        st.configure("TLabelframe",background=card); st.configure("TLabelframe.Label",background=card,foreground=fg)
        self.detail_text.configure(bg=card,fg=fg,insertbackground=fg,selectbackground=accent)
        self.tree.tag_configure("even",background=card); self.tree.tag_configure("odd",background=bg)
        for w in self.root.winfo_children():
            if isinstance(w,tk.Toplevel): w.configure(bg=card)
        if getattr(self,"reminder_window",None) and self.reminder_window.winfo_exists():
            self.reminder_feedback.configure(foreground=muted)
        self.conn.execute("INSERT OR REPLACE INTO settings VALUES ('theme',?)",(name,)); self.conn.commit()

    def open_settings(self):
        win=tk.Toplevel(self.root); win.title("Ruta · Cài đặt"); win.transient(self.root)
        panel=ttk.Frame(win,padding=22); panel.pack(fill="both",expand=True)
        ttk.Label(panel,text="Giao diện của bạn",style="Section.TLabel").pack(anchor="w",pady=(0,8))
        ttk.Label(panel,text="Chọn một phong cách. Thay đổi được lưu tự động.",style="Muted.TLabel").pack(anchor="w",pady=(0,12))
        for name,colors in self.PALETTES.items():
            row=ttk.Frame(panel); row.pack(fill="x",pady=5)
            sw=tk.Canvas(row,width=72,height=28,highlightthickness=0,bg=colors[0]); sw.pack(side="left",padx=(0,10))
            for i,c in enumerate((colors[2],colors[1],colors[6])): sw.create_rectangle(i*24,0,(i+1)*24,28,fill=c,outline="")
            ttk.Radiobutton(row,text=name,value=name,variable=self.theme_name,command=self.apply_theme).pack(side="left")
        ttk.Button(panel,text="Xong",style="Accent.TButton",command=win.destroy).pack(anchor="e",pady=(15,0))

    def build_ui(self):
        nav=ttk.Frame(self.root,style="Nav.TFrame",padding=(15,20),width=205); nav.pack(side="left",fill="y"); nav.pack_propagate(False)
        ttk.Label(nav,text="Ruta",style="Brand.TLabel").pack(anchor="w",padx=10)
        ttk.Label(nav,text="Học mỗi ngày",style="Nav.TLabel").pack(anchor="w",padx=10,pady=(0,25))
        def browse(): self.level_var.set("Tất cả"); self.category_var.set("Tất cả"); self.refresh(); search.focus_set()
        for label,cmd in [("Từ điển",browse),("Ruta Cloud",self.open_cloud),("Thêm từ mới",self.add_word),("Tạo nhóm riêng",self.create_group),("Quản lý nhóm",self.manage_groups),("Nhập dữ liệu CSV",self.import_csv),("Xuất dữ liệu CSV",self.export_csv)]:
            ttk.Button(nav,text=label,style="Nav.TButton",command=cmd).pack(fill="x",pady=3)
        ttk.Button(nav,text="Cài đặt giao diện",style="Nav.TButton",command=self.open_settings).pack(side="bottom",fill="x",pady=5)
        ttk.Label(nav,text="RUTA  /  V8",style="Nav.TLabel").pack(side="bottom",anchor="w",padx=10)
        page=ttk.Frame(self.root,style="Page.TFrame",padding=18); page.pack(side="left",fill="both",expand=True)
        ttk.Label(page,text="Thư viện từ vựng",style="Title.TLabel").pack(anchor="w")
        ttk.Label(page,text="Tra cứu, tạo nhóm và ghi nhớ tiếng Trung theo cách của bạn.",style="Subtitle.TLabel").pack(anchor="w",pady=(3,14))
        study=ttk.Frame(page,padding=12); study.pack(fill="x",pady=(0,12))
        ttk.Label(study,text="Ruta Mini",style="Section.TLabel").grid(row=0,column=0,sticky="w")
        self.main_group_box=ttk.Combobox(study,textvariable=self.reminder_group,state="readonly",width=17); self.main_group_box.grid(row=0,column=1,padx=8)
        self.main_group_box.bind("<<ComboboxSelected>>",self.change_group)
        ttk.Button(study,text="Bật nhắc từ",style="Accent.TButton",command=self.start_reminder).grid(row=0,column=2,padx=3)
        ttk.Button(study,text="Tắt",command=self.stop_reminder).grid(row=0,column=3,padx=3)
        self.study_stats=ttk.Label(study,style="Muted.TLabel"); self.study_stats.grid(row=1,column=0,columnspan=4,sticky="w",pady=(9,0)); self.update_stats()
        toolbar=ttk.Frame(page,padding=10); toolbar.pack(fill="x")
        self.search_var=tk.StringVar(); self.level_var=tk.StringVar(value="Tất cả"); self.category_var=tk.StringVar(value="Tất cả")
        ttk.Label(toolbar,text="Tìm từ").grid(row=0,column=0,sticky="w")
        ttk.Label(toolbar,text="Nhóm từ").grid(row=0,column=1,sticky="w",padx=6)
        ttk.Label(toolbar,text="Chuyên mục").grid(row=0,column=2,sticky="w",padx=6)
        search=ttk.Entry(toolbar,textvariable=self.search_var); search.grid(row=1,column=0,sticky="ew",pady=5); search.bind("<KeyRelease>",lambda e:self.refresh())
        self.level_box=ttk.Combobox(toolbar,textvariable=self.level_var,state="readonly",width=16); self.level_box.grid(row=1,column=1,padx=6); self.level_box.bind("<<ComboboxSelected>>",lambda e:self.refresh())
        cats=["Tất cả"]+[r[0] for r in self.conn.execute("SELECT DISTINCT category FROM vocab ORDER BY category")]
        cat=ttk.Combobox(toolbar,textvariable=self.category_var,values=cats,state="readonly",width=15); cat.grid(row=1,column=2,padx=6); cat.bind("<<ComboboxSelected>>",lambda e:self.refresh()); toolbar.columnconfigure(0,weight=1)
        main=ttk.Frame(page,padding=(10,0,10,8)); main.pack(fill="both",expand=True)
        cols=("chinese","pinyin","han_viet","vietnamese","level","category")
        self.tree=ttk.Treeview(main,columns=cols,show="headings",selectmode="browse")
        for col,label,width in zip(cols,("简体中文","Pinyin","Hán Việt","Tiếng Việt","Cấp độ","Chuyên mục"),(100,110,130,210,85,110)):
            self.tree.heading(col,text=label); self.tree.column(col,width=width,minwidth=65,anchor="w")
        ys=ttk.Scrollbar(main,orient="vertical",command=self.tree.yview); xs=ttk.Scrollbar(main,orient="horizontal",command=self.tree.xview)
        self.tree.configure(yscrollcommand=ys.set,xscrollcommand=xs.set); self.tree.grid(row=0,column=0,sticky="nsew"); ys.grid(row=0,column=1,sticky="ns"); xs.grid(row=1,column=0,sticky="ew"); main.rowconfigure(0,weight=1); main.columnconfigure(0,weight=1)
        self.tree.bind("<<TreeviewSelect>>",self.show_detail); self.tree.bind("<Double-1>",lambda e:self.edit_selected())
        detail=ttk.Frame(page,padding=12); detail.pack(fill="x",pady=(10,0))
        ttk.Label(detail,text="Chi tiết từ vựng",style="Section.TLabel").pack(anchor="w")
        self.detail_text=tk.Text(detail,height=7,wrap="word",font=(self.zh_font,11),relief="flat",highlightthickness=0); self.detail_text.pack(fill="x",pady=5); self.detail_text.configure(state="disabled")
        actions=ttk.Frame(detail); actions.pack(fill="x")
        for label,cmd in [("Phát âm",self.speak_selected),("+ Thêm vào nhóm",self.add_to_group),("Bỏ khỏi nhóm",self.remove_from_group),("Sửa",self.edit_selected),("Xóa",self.delete_selected)]:
            ttk.Button(actions,text=label,command=cmd).pack(side="left",padx=(0,4))
        self.status=ttk.Label(page,style="Subtitle.TLabel"); self.status.pack(anchor="w",pady=(7,0))

    def open_cloud(self):
        if getattr(self,"cloud_win",None) and self.cloud_win.winfo_exists():
            self.cloud_win.lift(); return
        win=self.cloud_win=tk.Toplevel(self.root); win.title("Ruta Cloud – Từ điển online"); win.geometry("850x580")
        bar=ttk.Frame(win,padding=10); bar.pack(fill="x")
        self.cloud_query=tk.StringVar(); self.cloud_level=tk.StringVar(value="Tất cả")
        ent=ttk.Entry(bar,textvariable=self.cloud_query); ent.pack(side="left",fill="x",expand=True)
        level_box=ttk.Combobox(bar,textvariable=self.cloud_level,values=["Tất cả"]+[f"HSK{i}" for i in range(1,6)],state="readonly",width=9); level_box.pack(side="left"); level_box.bind("<<ComboboxSelected>>",lambda e:self.cloud_search())
        ttk.Button(bar,text="Tìm",command=self.cloud_search).pack(side="left")
        ttk.Button(bar,text="Cập nhật online",command=self.cloud_sync).pack(side="left")
        ent.bind("<Return>",lambda e:self.cloud_search())
        self.cloud_status=ttk.Label(win,text="Tải nguồn dữ liệu vào RAM, không ghi toàn bộ xuống máy."); self.cloud_status.pack(anchor="w",padx=10)
        frame=ttk.Frame(win); frame.pack(fill="both",expand=True,padx=10,pady=8)
        self.cloud_tree=ttk.Treeview(frame,columns=("zh","py","hv","vi","level"),show="headings")
        for k,label,w in zip(("zh","py","hv","vi","level"),("中文","Pinyin","Hán Việt (gợi ý)","Tiếng Việt","HSK"),(90,120,140,350,60)):
            self.cloud_tree.heading(k,text=label); self.cloud_tree.column(k,width=w)
        sc=ttk.Scrollbar(frame,command=self.cloud_tree.yview); self.cloud_tree.configure(yscrollcommand=sc.set); sc.pack(side="right",fill="y"); self.cloud_tree.pack(fill="both",expand=True)
        self.cloud_detail=ttk.Label(win,wraplength=800,justify="left"); self.cloud_detail.pack(fill="x",padx=10)
        self.cloud_tree.bind("<<TreeviewSelect>>",lambda e:self.cloud_show())
        ttk.Button(win,text="Lưu từ đã chọn vào thư viện / nhóm riêng",command=self.cloud_save).pack(pady=8)
        ttk.Label(win,text="Nguồn: CVDICT (Phong Phan, CC BY-SA 4.0); Complete HSK Vocabulary (MIT); Unicode Unihan.",wraplength=800).pack(pady=4)
        if self.cloud_data is None: self.cloud_sync()
        else: self.cloud_search()

    def cloud_sync(self):
        if self.cloud_busy: return
        self.cloud_busy=True; self.cloud_status.config(text="Đang tải dữ liệu online…")
        def worker():
            try: self.cloud_queue.put((True,cloud_load()))
            except Exception as e: self.cloud_queue.put((False,str(e)))
        threading.Thread(target=worker,daemon=True).start(); self.root.after(150,self.cloud_poll)

    def cloud_poll(self):
        try: ok,result=self.cloud_queue.get_nowait()
        except queue.Empty: self.root.after(150,self.cloud_poll); return
        self.cloud_busy=False
        if ok: self.cloud_data=result
        if not getattr(self,"cloud_win",None) or not self.cloud_win.winfo_exists(): return
        if ok: self.cloud_search()
        else: self.cloud_status.config(text="Không tải được: "+result)

    def cloud_rows(self,word):
        entries,levels,pinyins,hv,_=self.cloud_data
        for py,vi,trad in entries.get(word,[]):
            reading=" ".join(hv.get(c,"?") for c in trad)
            yield (word,pinyins.get(word) or py,reading,vi,"HSK"+str(levels[word]) if word in levels else "Từ điển online")

    def cloud_search(self):
        if not self.cloud_data: return
        entries,levels,_,_,warning=self.cloud_data; q=self.cloud_query.get().strip().casefold(); lv=self.cloud_level.get()
        self.cloud_tree.delete(*self.cloud_tree.get_children()); self.cloud_detail.config(text="")
        count=0
        words=entries if lv=="Tất cả" else (w for w in levels if "HSK"+str(levels[w])==lv)
        for word in words:
            for row in self.cloud_rows(word):
                if q and not any(q in str(x).casefold() for x in row): continue
                self.cloud_tree.insert("","end",values=row); count+=1
                if count>=500 and lv=="Tất cả": break
            if count>=500 and lv=="Tất cả": break
        self.cloud_status.config(text=f"{len(entries):,} chữ/cụm từ trong RAM · {len(levels):,} mục HSK nguồn · {count} kết quả hiển thị"+warning)

    def cloud_show(self):
        sel=self.cloud_tree.selection()
        if sel: self.cloud_detail.config(text=" | ".join(map(str,self.cloud_tree.item(sel[0],"values"))))

    def cloud_save(self):
        sel=self.cloud_tree.selection()
        if not sel: return
        word,py,hv,vi,level=self.cloud_tree.item(sel[0],"values")
        existing=self.conn.execute("SELECT id FROM vocab WHERE chinese=? ORDER BY id LIMIT 1",(word,)).fetchone()
        if existing: ident=existing[0]
        else:
            cur=self.conn.execute("INSERT INTO vocab(chinese,pinyin,vietnamese,level,category,han_viet,notes) VALUES (?,?,?,?,?,?,?)",(word,py,vi,level,"Ruta Cloud",hv,"CVDICT CC BY-SA 4.0; Hán Việt tự ghép từ Unihan")); ident=cur.lastrowid
        self.conn.commit(); self.refresh()
        if self.tree.exists(str(ident)): self.tree.selection_set(str(ident))
        messagebox.showinfo("Ruta Cloud","Đã lưu từ vào thư viện. Có thể thêm vào nhóm riêng trong thư viện.",parent=self.cloud_win)

    def group_options(self):
        return ["Tất cả"]+[f"HSK{i}" for i in range(1,10)]+["HSK7–9","Chuyên ngành","Xưởng giày","Xưởng may","Xưởng thép","QC/QA","Giao tiếp công xưởng"]+["Riêng: "+r[0] for r in self.conn.execute("SELECT name FROM custom_groups ORDER BY name")]

    def sync_groups(self):
        options=self.group_options()
        for box in (self.level_box,self.main_group_box,getattr(self,"popup_group_box",None)):
            if box is not None and box.winfo_exists(): box.configure(values=options)
        for var in (self.level_var,self.reminder_group):
            if var.get() not in options: var.set("Tất cả")

    def create_group(self):
        name=simpledialog.askstring("Nhóm riêng","Tên nhóm từ vựng:",parent=self.root)
        if not name or not name.strip(): return None
        name=name.strip()
        self.conn.execute("INSERT OR IGNORE INTO custom_groups(name) VALUES (?)",(name,)); self.conn.commit(); self.sync_groups()
        return self.conn.execute("SELECT id FROM custom_groups WHERE name=?",(name,)).fetchone()[0]

    def add_to_group(self):
        ident=self.selected_id()
        if ident is None: return
        win=tk.Toplevel(self.root); win.title("Thêm vào nhóm riêng"); win.transient(self.root); win.grab_set()
        names=[r[0] for r in self.conn.execute("SELECT name FROM custom_groups ORDER BY name")]
        var=tk.StringVar(value=names[0] if names else "")
        box=ttk.Combobox(win,textvariable=var,values=names,state="readonly",width=35); box.pack(padx=15,pady=12)
        def new():
            gid=self.create_group()
            if gid:
                name=self.conn.execute("SELECT name FROM custom_groups WHERE id=?",(gid,)).fetchone()[0]; box.configure(values=[r[0] for r in self.conn.execute("SELECT name FROM custom_groups ORDER BY name")]); var.set(name)
        def save():
            r=self.conn.execute("SELECT id FROM custom_groups WHERE name=?",(var.get(),)).fetchone()
            if not r: return
            self.conn.execute("INSERT OR IGNORE INTO group_words VALUES (?,?)",(r[0],ident)); self.conn.commit(); win.destroy(); self.refresh()
        ttk.Button(win,text="Tạo nhóm mới",command=new).pack(pady=4)
        ttk.Button(win,text="Thêm vào nhóm",command=save).pack(pady=8)

    def remove_from_group(self):
        ident=self.selected_id(); group=self.level_var.get()
        if ident is None or not group.startswith("Riêng: "):
            messagebox.showinfo("Nhóm riêng","Chọn nhóm riêng ở ô Cấp độ, rồi chọn từ cần bỏ."); return
        self.conn.execute("DELETE FROM group_words WHERE word_id=? AND group_id=(SELECT id FROM custom_groups WHERE name=?)",(ident,group[7:])); self.conn.commit(); self.refresh()

    def manage_groups(self):
        win=tk.Toplevel(self.root); win.title("Quản lý nhóm riêng")
        var=tk.StringVar(); box=ttk.Combobox(win,textvariable=var,state="readonly",width=35); box.pack(padx=15,pady=10)
        def reload(): box.configure(values=[r[0] for r in self.conn.execute("SELECT name FROM custom_groups ORDER BY name")]); var.set("")
        def rename():
            old=var.get(); name=simpledialog.askstring("Đổi tên","Tên mới:",parent=win)
            if not old or not name or not name.strip(): return
            try:
                self.conn.execute("UPDATE custom_groups SET name=? WHERE name=?",(name.strip(),old)); self.conn.commit()
            except sqlite3.IntegrityError: messagebox.showerror("Trùng tên","Tên đã tồn tại",parent=win); return
            for v in (self.level_var,self.reminder_group):
                if v.get()=="Riêng: "+old: v.set("Riêng: "+name.strip())
            self.sync_groups(); self.change_group(); self.refresh(); reload()
        def delete():
            if var.get() and messagebox.askyesno("Xóa nhóm","Chỉ xóa nhóm, không xóa từ gốc?",parent=win):
                self.conn.execute("DELETE FROM custom_groups WHERE name=?",(var.get(),)); self.conn.commit(); self.sync_groups(); self.change_group(); self.refresh(); reload()
        ttk.Button(win,text="Đổi tên",command=rename).pack(pady=4); ttk.Button(win,text="Xóa nhóm",command=delete).pack(pady=4); reload()

    def speak_selected(self):
        ident=self.selected_id()
        if ident is None: return
        word=self.conn.execute("SELECT chinese FROM vocab WHERE id=?",(ident,)).fetchone()[0]
        if sys.platform != "win32": messagebox.showinfo("Phát âm","Tính năng dùng giọng tiếng Trung của Windows."); return
        import base64
        script="Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $v=$s.GetInstalledVoices() | Where-Object {$_.Enabled -and $_.VoiceInfo.Culture.Name -like 'zh-*'} | Select-Object -First 1; if (!$v) {exit 2}; $s.SelectVoice($v.VoiceInfo.Name); $s.Speak('"+word.replace("'","''")+"')"
        try:
            proc=subprocess.Popen(["powershell.exe","-NoProfile","-EncodedCommand",base64.b64encode(script.encode("utf-16le")).decode()],creationflags=0x08000000)
            def poll():
                code=proc.poll()
                if code is None: self.root.after(200,poll)
                elif code!=0: messagebox.showinfo("Phát âm","Cần cài giọng tiếng Trung hỗ trợ SAPI trong Windows Settings > Time & language > Speech.")
            self.root.after(200,poll)
        except OSError as e: messagebox.showerror("Phát âm",str(e))

    def refresh(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        q = self.search_var.get().strip()
        level = self.level_var.get()
        cat = self.category_var.get()
        sql = "SELECT * FROM vocab WHERE 1=1"
        args = []
        if q:
            sql += " AND (chinese LIKE ? OR pinyin LIKE ? OR vietnamese LIKE ? OR example_zh LIKE ? OR example_vi LIKE ? OR fold(han_viet) LIKE ?)"
            args += [f"%{q}%"]*5+[f"%{q.casefold()}%"]
        if level != "Tất cả":
            if level.startswith("Riêng: "):
                sql += " AND id IN (SELECT word_id FROM group_words JOIN custom_groups ON custom_groups.id=group_id WHERE name=?)"; args.append(level[7:])
            elif level == "HSK7–9":
                sql += " AND level IN ('HSK7','HSK8','HSK9','HSK7–9')"
            elif level == "Chuyên ngành":
                sql += " AND level='Chuyên ngành'"
            elif level.startswith("Xưởng "):
                sql += " AND level=?"; args.append(level)
            else:
                sql += " AND level=?"; args.append(level)
        if cat != "Tất cả":
            sql += " AND category=?"; args.append(cat)
        sql += " ORDER BY CASE WHEN level LIKE 'HSK%' THEN 0 ELSE 1 END, level, chinese"
        total = self.conn.execute("SELECT COUNT(*) FROM ("+sql+")",args).fetchone()[0]
        rows = self.conn.execute(sql+" LIMIT 1000",args).fetchall()
        for idx,r in enumerate(rows):
            self.tree.insert("", "end", iid=str(r["id"]), tags=("odd" if idx%2 else "even",), values=(r["chinese"],r["pinyin"],r["han_viet"],r["vietnamese"],r["level"],r["category"]))
        self.status.config(text=f"{len(rows)}/{total} từ phù hợp  ·  Tổng cộng {self.conn.execute('SELECT COUNT(*) FROM vocab').fetchone()[0]} từ")

    def show_detail(self, _=None):
        sel = self.tree.selection()
        if not sel: return
        r = self.conn.execute("SELECT * FROM vocab WHERE id=?", (sel[0],)).fetchone()
        text = (f"{r['chinese']}  |  {r['pinyin']}\\nHán Việt: {r['han_viet'] or '—'}\nNghĩa: {r['vietnamese']}\\n"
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
            ("chinese","Chữ giản thể *"),("pinyin","Pinyin *"),("vietnamese","Nghĩa tiếng Việt *"),("han_viet","Âm Hán Việt"),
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
            if not data["chinese"] or not data["vietnamese"] or not data["pinyin"]:
                messagebox.showwarning("Thiếu dữ liệu","Cần nhập chữ Trung, pinyin và nghĩa tiếng Việt.",parent=win); return
            try:
                if row:
                    self.conn.execute("""UPDATE vocab SET chinese=?,pinyin=?,vietnamese=?,level=?,category=?,part_of_speech=?,example_zh=?,example_vi=?,han_viet=?,notes=? WHERE id=?""",
                        tuple(data[k] for k in FIELDS)+ (data["notes"],row["id"]))
                else:
                    self.conn.execute("""INSERT INTO vocab (chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi,han_viet,notes) VALUES (?,?,?,?,?,?,?,?,?,?)""",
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
            self.conn.execute("DELETE FROM learning WHERE word_id=?",(ident,)); self.conn.execute("DELETE FROM vocab WHERE id=?",(ident,)); self.conn.commit(); self.refresh()
            self.detail_text.configure(state="normal"); self.detail_text.delete("1.0","end"); self.detail_text.configure(state="disabled")

    def export_csv(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV UTF-8","*.csv")],initialfile="tu_vung_tieng_trung.csv")
        if not path:return
        rows=self.conn.execute("SELECT chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi,han_viet,notes FROM vocab ORDER BY id").fetchall()
        headers=["chinese","pinyin","vietnamese","level","category","part_of_speech","example_zh","example_vi","han_viet","notes"]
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
                    vals=[(item.get(k) or "").strip() for k in FIELDS]
                    if not vals[0] or not vals[2]: skipped+=1; continue
                    if not vals[8]: vals[8]=HV_SEED.get(vals[0], "")
                    vals[3]=vals[3] or "Chuyên ngành"; vals[4]=vals[4] or "Khác"
                    if self.conn.execute("SELECT 1 FROM vocab WHERE chinese=? AND pinyin=? AND vietnamese=?",tuple(vals[:3])).fetchone(): skipped+=1; continue
                    try:
                        self.conn.execute("""INSERT INTO vocab (chinese,pinyin,vietnamese,level,category,part_of_speech,example_zh,example_vi,han_viet,notes) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                            tuple(vals)+((item.get("notes") or "").strip(),))
                        added+=1
                    except sqlite3.IntegrityError: skipped+=1
            self.conn.commit(); self.refresh()
            messagebox.showinfo("Nhập dữ liệu",f"Đã thêm: {added}\\nBỏ qua (trùng/thiếu): {skipped}")
        except Exception as e:
            messagebox.showerror("Lỗi nhập CSV",str(e))

    @staticmethod
    def normalize_answer(value):
        """Normalize answers without removing Vietnamese tone marks."""
        value = unicodedata.normalize("NFC", value or "").strip().casefold()
        value = re.sub(r"[\s\u3000]+", "", value)
        value = re.sub(r"[，。！？、,.!?;；:：'\"“”‘’（）()\[\]{}]", "", value)
        return value

    def update_stats(self):
        r = self.conn.execute("SELECT COALESCE(SUM(correct),0), COALESCE(SUM(wrong),0), COALESCE(SUM(CASE WHEN streak>=3 THEN 1 ELSE 0 END),0) FROM learning JOIN vocab ON vocab.id=learning.word_id").fetchone()
        self.study_stats.config(text=f"Đúng: {r[0]}  |  Sai: {r[1]}  |  Từ đúng 3 lượt liên tiếp: {r[2]}")

    def change_group(self, _=None):
        self.conn.execute("INSERT OR REPLACE INTO settings VALUES ('group',?)", (self.reminder_group.get(),))
        self.conn.commit()
        if self.reminder_window and self.reminder_window.winfo_exists() and self.reminder_after_id is None:
            self.show_random_reminder()

    def start_reminder(self):
        if self.reminder_window and self.reminder_window.winfo_exists():
            return
        if self.reminder_after_id:
            self.root.after_cancel(self.reminder_after_id)
            self.reminder_after_id = None
        win = self.reminder_window = tk.Toplevel(self.root)
        win.title("Ruta Mini")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        win.protocol("WM_DELETE_WINDOW", self.stop_reminder)
        outer = ttk.Frame(win, padding=7)
        outer.pack(fill="both", expand=True)
        top = ttk.Frame(outer); top.pack(fill="x")
        group = self.popup_group_box = ttk.Combobox(top, textvariable=self.reminder_group, values=self.group_options(), state="readonly", width=13)
        group.pack(side="left"); group.bind("<<ComboboxSelected>>", self.change_group)
        ttk.Button(top, text="Tắt", width=5, command=self.stop_reminder).pack(side="right")
        self.reminder_prompt = ttk.Label(outer, font=(self.zh_font, 19, "bold"), wraplength=260, justify="center", anchor="center")
        self.reminder_prompt.pack(fill="x", pady=(4,0))
        self.reminder_hint = ttk.Label(outer, font=(self.ui_font, 10), wraplength=260, justify="center", anchor="center")
        self.reminder_hint.pack(fill="x")
        answer_row = ttk.Frame(outer); answer_row.pack(fill="x", pady=4)
        self.reminder_answer = tk.StringVar()
        self.reminder_entry = ttk.Entry(answer_row, textvariable=self.reminder_answer, width=15)
        self.reminder_entry.pack(side="left", fill="x", expand=True, padx=(0,4))
        self.reminder_entry.bind("<Return>", lambda _e: self.check_reminder_answer())
        self.answer_button = ttk.Button(answer_row, text="OK", width=4, style="Accent.TButton", command=self.check_reminder_answer)
        self.answer_button.pack(side="right")
        self.reminder_feedback = ttk.Label(outer, font=(self.ui_font,10), wraplength=260)
        self.reminder_feedback.pack(fill="x")
        self.fireworks = tk.Canvas(win, bg="#10243b", highlightthickness=0)
        self.show_random_reminder()

    def show_random_reminder(self):
        if not self.reminder_window or not self.reminder_window.winfo_exists(): return
        sql = "SELECT vocab.*, COALESCE(learning.streak,0) AS streak, COALESCE(learning.wrong,0) AS wrong FROM vocab LEFT JOIN learning ON vocab.id=learning.word_id WHERE TRIM(chinese)<>'' AND TRIM(vietnamese)<>''"
        group = self.reminder_group.get()
        args = ()
        if group.startswith("Riêng: "):
            sql += " AND vocab.id IN (SELECT word_id FROM group_words JOIN custom_groups ON custom_groups.id=group_id WHERE name=?)"; args=(group[7:],)
        elif group == "HSK7–9": sql += " AND level IN ('HSK7','HSK8','HSK9','HSK7–9')"
        elif group != "Tất cả": sql += " AND level=?"; args = (group,)
        if self.cloud_data and group in [f"HSK{i}" for i in range(1,6)]:
            entries,levels,_,_,_=self.cloud_data
            pool=[w for w,l in levels.items() if f"HSK{l}"==group and w in entries]
            if pool:
                word=random.choice(pool)
                row=next(self.cloud_rows(word))
                existing=self.conn.execute("SELECT id FROM vocab WHERE chinese=? AND level=?",(word,group)).fetchone()
                if not existing:
                    self.conn.execute("INSERT OR IGNORE INTO vocab(chinese,pinyin,vietnamese,level,category,han_viet,notes) VALUES (?,?,?,?,?,?,?)",(row[0],row[1],row[3],group,"Ruta Cloud",row[2],"CVDICT CC BY-SA 4.0")); self.conn.commit()
        rows = self.conn.execute(sql,args).fetchall()
        self.current_reminder = None
        self.reminder_answer.set("")
        self.reminder_entry.configure(state="normal" if rows else "disabled")
        self.answer_button.configure(state="normal" if rows else "disabled")
        if not rows:
            self.reminder_prompt.config(text="Nhóm chưa có từ")
            self.reminder_hint.config(text="Chọn nhóm khác hoặc thêm từ.")
            self.reminder_feedback.config(text="")
        else:
            choices = [r for r in rows if r["id"] != self.last_reminder_id] or rows
            row = random.choices(choices, weights=[(4 if r["streak"]<3 else 1)+min(r["wrong"],5) for r in choices])[0]
            self.current_reminder = row
            self.last_reminder_id = row["id"]
            self.reminder_direction = random.choice(("zh_to_vi", "vi_to_zh")) if row["pinyin"].strip() else "vi_to_zh"
            if self.reminder_direction == "zh_to_vi":
                self.reminder_prompt.config(text=row["chinese"])
                self.reminder_hint.config(text=row["pinyin"]+" · Nhập tiếng Việt")
            else:
                self.reminder_prompt.config(text=row["vietnamese"])
                self.reminder_hint.config(text="Nhập tiếng Trung giản thể")
            self.reminder_feedback.config(text="Enter để trả lời", foreground=self.colors[5])
        win = self.reminder_window
        win.update_idletasks()
        h = max(145, win.winfo_reqheight())
        win.geometry(f"280x{h}+{max(0,win.winfo_screenwidth()-295)}+{max(0,win.winfo_screenheight()-h-85)}")
        win.deiconify(); win.lift()

    def check_reminder_answer(self):
        if not self.current_reminder or self.reminder_after_id is not None: return
        row = self.current_reminder
        typed = self.normalize_answer(self.reminder_answer.get())
        if not typed: return
        accepted = [self.normalize_answer(x) for x in re.split(r"[;；,|/\n]",row["vietnamese"])] if self.reminder_direction == "zh_to_vi" else [self.normalize_answer(row["chinese"])]
        correct = typed in accepted or (self.reminder_direction == "zh_to_vi" and typed == self.normalize_answer(row["vietnamese"]))
        if self.conn.execute("SELECT 1 FROM vocab WHERE id=?",(row["id"],)).fetchone():
            self.conn.execute("INSERT OR IGNORE INTO learning(word_id) VALUES (?)",(row["id"],))
            self.conn.execute("UPDATE learning SET correct=correct+?, wrong=wrong+?, streak=CASE WHEN ? THEN streak+1 ELSE 0 END WHERE word_id=?",(int(correct),int(not correct),int(correct),row["id"]))
            self.conn.commit(); self.update_stats()
        if correct:
            self.current_reminder = None
            self.reminder_entry.configure(state="disabled")
            self.answer_button.configure(state="disabled")
            self.animate_success(0)
        else:
            self.reminder_feedback.config(text="Chưa đúng, thử lại!", foreground="#b91c1c")
            self.reminder_entry.selection_range(0,"end")

    def animate_success(self, frame):
        c = self.fireworks
        if frame == 0: c.place(relx=0,rely=0,relwidth=1,relheight=1)
        c.delete("all")
        w,h = self.reminder_window.winfo_width(),self.reminder_window.winfo_height()
        colors = ["#ffd166","#ff7096","#64dfdf","#a7f3a0","#ffffff"]
        for j,(cx,cy) in enumerate(((w*.25,h*.32),(w*.75,h*.34),(w*.5,h*.72))):
            for i in range(16):
                a = i*math.tau/16+j*.4; r=4+frame*2.5
                x=cx+math.cos(a)*r; y=cy+math.sin(a)*r+frame*.25
                c.create_oval(x-2,y-2,x+2,y+2,fill=colors[(i+j)%5],outline="")
        c.create_text(w/2,h/2,text="Chính xác!",fill="white",font=("Segoe UI",16,"bold"))
        if frame < 20: self.reminder_after_id = self.root.after(45,lambda: self.animate_success(frame+1))
        else:
            c.place_forget(); self.reminder_window.withdraw()
            self.reminder_after_id = self.root.after(60000,self._resume_reminder)

    def _resume_reminder(self):
        self.reminder_after_id = None
        self.show_random_reminder()

    def stop_reminder(self):
        if self.reminder_after_id:
            self.root.after_cancel(self.reminder_after_id)
            self.reminder_after_id = None
        if self.reminder_window and self.reminder_window.winfo_exists(): self.reminder_window.destroy()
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
